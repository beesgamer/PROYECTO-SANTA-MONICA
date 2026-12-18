"""Sedán compacto: carrocería, cristales, techo, molduras, interior, puertas de patrulla y lentes.

    Blender -b --python tools/build_sedan.py            → assets/models/vehicles/sedan.glb
    godot --headless --path . --import
    godot --headless --path . -s res://tools/importar_sedan.gd   → sedan_*.res (los que usan las escenas)

Coordenadas como en Godot: x derecha, y arriba, z atrás (frente = -Z), origen en el suelo. Las mallas se
guardan con el origen a 0.55 m (nodo BodyMesh). Las juntas de puertas, cofre y cajuela las dibuja pintura_auto.gdshader.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiculos_kit import Malla, curva

ZR, YR, ARCO = 1.35, 0.36, 0.415
L = 2.15
bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------------------------------------------------------------- perfil de la carrocería
def alto(z):
    return curva(z, [-2.15, -2.0, -1.5, -0.9, -0.6, 0.6, 1.3, 1.6, 2.0, 2.15], [0.755, 0.795, 0.85, 0.895, 0.905, 0.915, 0.93, 0.94, 0.925, 0.895])


def ancho(z):
    return 0.940 - 0.060 * abs(z / L) ** 3.2


def perfil(z):
    w, h = ancho(z), alto(z)
    p = [(0, h), (.40 * w, h - .003), (.74 * w, h - .014), (.885 * w, h - .034), (.945 * w, h - .066), (.972 * w, h - .115),
         (.995 * w, .66), (1.0 * w, .56), (.995 * w, .44), (.972 * w, .31), (.94 * w, .225), (.88 * w, .195), (0, .195)]
    t = np.concatenate([[0], np.cumsum([math.dist(p[i], p[i + 1]) ** 0.5 for i in range(len(p) - 1)])])
    s = np.concatenate([np.linspace(t[i], t[i + 1], n, endpoint=False) for i, n in enumerate([3, 3, 3, 3, 4, 8, 5, 5, 5, 4, 2, 3])] + [[t[-1]]])
    return [(curva(u, t, [q[0] for q in p]), curva(u, t, [q[1] for q in p])) for u in s]


def comba(x, z):
    """La trompa y la cola se curvan en planta."""
    e = np.clip((abs(z) - 1.62) / (L - 1.62), 0, 1)
    return z - math.copysign(0.055 * (abs(x) / 0.86) ** 3 * e * e, z)


def costado(z, y):
    """x del costado a la altura y."""
    p = perfil(z)[12:40]
    return float(np.interp(-y, [-q[1] for q in p], [q[0] for q in p]))


def arco(x, y, z):
    """Lleva al borde del arco los puntos del costado que caen dentro."""
    if x < 0.62:
        return x, y, z
    for zr in (-ZR, ZR):
        dz, dy = z - zr, y - YR
        d = math.hypot(dz, dy)
        x += 0.016 * math.exp(-((d - ARCO) / 0.045) ** 2)
        if d < ARCO:
            if dy >= 0 and d > 1e-6:
                return x, YR + dy / d * ARCO, zr + dz / d * ARCO
            return x, y, zr + math.copysign(math.sqrt(max(ARCO ** 2 - dy * dy, 0)), dz or 1)
    return x, y, z


zs = np.unique(np.concatenate([np.linspace(-L, -L + .07, 6), np.linspace(-L + .07, -1.85, 5), np.linspace(-1.85, -.85, 46), np.linspace(-.85, .85, 14),
                               np.linspace(.85, 1.85, 46), np.linspace(1.85, L - .07, 5), np.linspace(L - .07, L, 6)]).round(4))


def anillo(z):
    t = np.clip((abs(z) - (L - .07)) / .07, 0, 1)
    k = 0.035 * (1 - math.sqrt(max(0, 1 - t * t)))   # canto redondeado de los extremos
    r = []
    for x, y in perfil(z):
        c = 0.55
        r.append((x * (1 - k), c + (y - c) * (1 - 2.2 * k)))
    return r


shell = Malla("sedan_shell")
doors = Malla("sedan_doors")
for lado in (1, -1):
    g = []
    for z in zs:
        f = []
        for x, y in anillo(z):
            x2, y2, z2 = arco(x, y, z)
            f.append((x2 * lado, y2, comba(x, z2)))
        g.append(f)

    def hueco(c, q):
        if abs(c[0]) < .62:
            return False
        if max(p[2] for p in q) - min(p[2] for p in q) > 0.12 and any(abs(abs(p[2]) - ZR) < ARCO for p in q) and c[1] < .8:
            return True
        return any(math.hypot(c[2] - zr, c[1] - YR) < ARCO * .975 for zr in (-ZR, ZR))
    shell.rejilla(g, lambda c: (c[0], (c[1] - .55) * 1.4, 0), "pintura", salta=hueco)
    for z0, z1 in ((-.80, .325), (.355, .93)):
        pz = np.linspace(z0, z1, 9)
        doors.rejilla([[((costado(z, y) + .0035) * lado, y, z) for y in np.linspace(.30, .845, 12)] for z in pz], (lado, 0, 0), "puerta")
# tapas de los extremos
for s in (-1, 1):
    r = anillo(s * L)
    arr = [(x, y) for x, y in r]
    medio = len(arr) // 2
    top, bot = arr[:34], arr[26:]
    xs = np.array([p[0] for p in arr])
    xm = xs.max()
    im = int(xs.argmax())
    cols = []
    for x in np.linspace(-1, 1, 41) * xm:
        ax = abs(x)
        yt = np.interp(ax, xs[:im + 1], [p[1] for p in arr[:im + 1]])
        yb = np.interp(ax, xs[im:][::-1], [p[1] for p in arr[im:]][::-1])
        cols.append([(x, y, comba(x, s * L)) for y in np.linspace(yb, yt, 9)])
    shell.rejilla(cols, (0, 0, s), "pintura")

trim = Malla("sedan_trim")
N = "negro"
# labio y tolva de cada rueda
for lado in (1, -1):
    for zr in (-ZR, ZR):
        aa = np.linspace(math.radians(-24), math.radians(204), 40)
        borde = [(zr + math.cos(a) * ARCO, YR + math.sin(a) * ARCO) for a in aa]
        ext = [costado(z, y) + .014 for z, y in borde]
        g = [[(x * lado, y, z), ((x - .045) * lado, y, z)] for (z, y), x in zip(borde, ext)]
        shell.rejilla(g, lambda c, zr=zr: (0, YR - c[1], zr - c[2]), "pintura")
        g = [[((x - .044) * lado, y, z), (.50 * lado, y, z)] for (z, y), x in zip(borde, ext)]
        trim.rejilla(g, lambda c, zr=zr: (0, YR - c[1], zr - c[2]), "tolva")
        trim.cara([(.50 * lado, y, z) for z, y in borde], (lado, 0, 0), "tolva")


# ---------------------------------------------------------------- cabina
YB, YT = 0.895, 1.375


def X(y):
    t = (y - YB) / (YT - YB)
    return .825 - .205 * t + .022 * math.sin(math.pi * min(1, max(0, t)))


def zF(y):
    return -.90 + .66 * (y - YB) / (YT - YB)


def zA(y):
    return 1.46 - .50 * (y - YB) / (YT - YB)


def zC(y):
    return 1.08 - .24 * (y - YB) / (YT - YB)


def techo(x, z):
    u, t = x / .62, (z - .36) / .62
    return YT + .012 + .040 * (1 - u * u) + .016 * (1 - t * t)


roof = Malla("sedan_roof")
g = []
for k in np.linspace(0, 1, 15):
    f = []
    for u in np.linspace(-1, 1, 25):
        x = u * .628
        a, b = zF(YT) - .065 * (1 - u * u), zA(YT) + .045 * (1 - u * u)
        z = a + (b - a) * k
        y = techo(min(.62, abs(x)), z)
        f.append((x, y if abs(u) < .999 else YT - .016, z))
    g.append(f)
roof.rejilla(g, (0, 1, 0), "pintura")
glass = Malla("sedan_greenhouse")
YS = np.linspace(YB - .01, YT + .004, 11)
for s in (1, -1):
    def tira(z0, z1, n=1, dx=.0):
        roof.rejilla([[((X(y) + dx) * s, y, z0(y) + (z1(y) - z0(y)) * k) for y in YS] for k in np.linspace(0, 1, n + 1)], (s, .25, 0), "pintura")
    tira(zF, lambda y: zF(y) + .062)
    tira(lambda y: .300, lambda y: .372)
    tira(zC, zA, 3)
    # cantos de los pilares hacia las ventanas y medallones
    for zf, hacia in ((lambda y: zF(y) + .062, 1), (lambda y: .300, -1), (lambda y: .372, 1), (zC, -1)):
        roof.rejilla([[(X(y) * s, y, zf(y)) for y in YS], [((X(y) - .03) * s, y, zf(y)) for y in YS]], (0, 0, hacia), "pintura")
    roof.rejilla([[((X(y)) * s, y, z) for y in (YT - .034, YT - .016, YT + .004)] for z in np.linspace(zF(YT), zA(YT), 8)], (s, .3, 0), "pintura")
    for a, b in ((lambda y: zF(y) + .055, lambda y: .31), (lambda y: .36, lambda y: zC(y) + .01)):
        glass.rejilla([[((X(y) - .014) * s, y, a(y) + (b(y) - a(y)) * k) for y in YS] for k in np.linspace(0, 1, 5)], (s, .25, 0), "vidrio")
    # hules: cinturón y marco
    trim.barra((X(YB) * s, YB + .004, zF(YB) + .03), (X(YB) * s, YB + .012, zC(YB) + .02), .022, .010, (s, .2, 0), N)
    for zf in (lambda y: zF(y) + .066, lambda y: .296, lambda y: .376, lambda y: zC(y) - .004):
        trim.barra((X(YB) * s - .004 * s, YB, zf(YB)), (X(YT - .03) * s - .004 * s, YT - .03, zf(YT - .03)), .012, .006, (s, .25, 0), N)
    trim.barra((X(YT - .03) * s, YT - .032, zF(YT) + .05), (X(YT - .03) * s, YT - .032, zC(YT) + .005), .016, .008, (s, .3, 0), N)
for zf, b, sg in ((zF, .068, -1), (zA, .048, 1)):
    g = []
    for u in np.linspace(-1, 1, 17):
        f = []
        for k in np.linspace(0, 1, 9):
            y = YB + (YT - YB) * k
            f.append((u * (X(y) - .006), y + k * (techo(min(.62, abs(u * .62)), zf(YT)) - YT - .004), zf(y) + sg * b * (1 - u * u)))
        g.append(f)
    glass.rejilla(g, (0, .4, sg), "vidrio")
    # hule perimetral
    per = [g[i][0] for i in range(17)] + [g[-1][k] for k in range(1, 9)] + [g[i][-1] for i in range(15, -1, -1)] + [g[0][k] for k in range(7, -1, -1)]
    for p, q in zip(per, per[1:]):
        trim.barra(p, q, .030, .007, (0, .6, sg), N)

# ---------------------------------------------------------------- molduras
def camino(s, sep=0.0, hasta=1.83):
    """Contorno en planta del extremo s, de un costado al otro."""
    r = []
    lat = [(ancho(z) , z) for z in np.linspace(hasta, 2.02, 4)]
    fr = [(x, comba(x, L)) for x in np.linspace(.80, 0, 12)]
    pts = lat + fr
    pts = pts + [(-x, z) for x, z in pts[-2::-1]]
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, tz)
        nx, nz = -tz / n, tx / n
        if nx * x + nz * (z - 1.0) < 0:
            nx, nz = -nx, -nz
        r.append((x, z * s, nx, nz * s))
    return r


DEF = [(-.03, .345), (.045, .350), (.072, .375), (.078, .43), (.074, .500), (.055, .528), (-.03, .535)]
for s in (-1, 1):
    trim.barrido(camino(s), DEF, "defensa")
    trim.barrido(camino(s, hasta=1.88), [(.074, .455), (.084, .458), (.084, .474), (.074, .477)], N)
    for lado in (-1, 1):
        # direccionales en la defensa
        x0 = .62 * lado
        trim.caja((x0, .43, s * (abs(comba(x0, L)) + .074)), (.17, .05, .02), "ambar" if s < 0 else "blanco", radio=.006)
for lado in (1, -1):
    for z0, z1 in ((-.885, .335), (.345, .885)):
        n = 6
        for k in range(n):
            a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
            trim.barra((costado(a, .565) * lado, .565, a), (costado(b, .565) * lado, .565, b), .052, .014, (lado, 0, 0), N)
    n = 8
    for k in range(n):   # estribo
        a, b = -.90 + 1.80 * k / n, -.90 + 1.80 * (k + 1) / n
        trim.barra((costado(a, .235) * lado, .235, a), (costado(b, .235) * lado, .235, b), .07, .012, (lado, -.3, 0), N)
    for z in (.20, .90):   # manijas
        trim.caja(((costado(z, .765) + .008) * lado, .765, z), (.022, .028, .13), N, radio=.007)
    # espejo: carcasa, brazo y luna
    trim.caja((.975 * lado, .985, -.66), (.18, .115, .085), N, radio=.028)
    trim.barra((.83 * lado, .93, -.66), (.92 * lado, .965, -.66), .05, .03, (0, 1, 0), N)
    trim.caja((.975 * lado, .985, -.614), (.15, .088, .006), "cromo")
# parrilla entre faros
zp = -(L + .004)
trim.caja((0, .635, zp), (.74, .135, .03), N, radio=.008)
for k in range(5):
    trim.caja((0, .587 + k * .024, zp - .019), (.70, .007, .014), "cromo_mate", radio=.002)
trim.caja((0, .635, zp - .026), (.075, .052, .010), "cromo", radio=.004)
for lado in (-1, 1):   # marcos de faros y calaveras
    trim.caja((.6 * lado, .62, -(L - .030)), (.455, .180, .05), N, radio=.01)
    trim.caja((.6 * lado, .75, L - .030), (.455, .165, .05), N, radio=.01)
trim.caja((0, .75, L + .002), (.72, .165, .012), N, radio=.004)
trim.caja((0, .858, L - .004), (.20, .014, .012), "cromo", radio=.004)
# placas (UV completas)
for s, y, z in ((-1, .435, L + .088), (1, .75, L + .012)):
    trim.cara([(-.15 * -s, y - .075, s * z), (.15 * -s, y - .075, s * z), (.15 * -s, y + .075, s * z), (-.15 * -s, y + .075, s * z)], (0, 0, s), "placa",
              [(1, 0), (0, 0), (0, 1), (1, 1)])
    trim.caja((0, y, s * (z - .006)), (.315, .165, .010), N)
# limpiadores, antena, escape y piso
for x0 in (-.42, .10):
    trim.barra((x0, .912, -.955), (x0 + .46, .955, -.905), .014, .012, (0, .8, -.5), N)
trim.barra((.70, .88, -.98), (.80, 1.50, -.70), .006, .006, (1, 0, 0), N)
for k in range(10):
    a, b = k / 10 * 2 * math.pi, (k + 1) / 10 * 2 * math.pi
    for r, f in ((.026, 1), (.021, -1)):
        pa, pb = [(-.52 + r * math.cos(t), .225 + r * math.sin(t)) for t in (a, b)]
        trim.cara([(pa[0], pa[1], 1.9), (pb[0], pb[1], 1.9), (pb[0], pb[1], L + .05), (pa[0], pa[1], L + .05)], (f * math.cos(a + .3), f * math.sin(a + .3), 0), "cromo_mate")
trim.cara([(-.60, .205, -2.0), (.60, .205, -2.0), (.60, .205, 2.0), (-.60, .205, 2.0)], (0, -1, 0), "tolva")
# interior: repisa, tablero, volante, asientos
I, T = "interior", "tela"
trim.rejilla([[(x, alto(z) + .006 - .05 * (abs(x) / .8) ** 4, z) for z in np.linspace(-.84, 1.38, 6)] for x in np.linspace(-.79, .79, 9)], (0, 1, 0), I)
trim.caja((0, .935, -.62), (1.40, .10, .34), I, radio=.04)
trim.caja((-.36, .985, -.56), (.36, .07, .20), I, radio=.03)
for k in range(18):
    a, b = k / 18 * 2 * math.pi, (k + 1) / 18 * 2 * math.pi

    def vol(t, r=.175):
        return (-.36 + r * math.cos(t), 1.0 + r * math.sin(t) * .86, -.40 + r * math.sin(t) * -.42)
    trim.barra(vol(a), vol(b), .026, .020, (0, .4, .9), N)
    trim.barra(vol(b), vol(a), .026, .010, (0, -.4, -.9), N)
trim.barra(vol(math.pi, .16), vol(0, .16), .04, .02, (0, .4, .9), N)
for x in (-.36, .36):
    trim.caja((x, 1.00, .13), (.47, .36, .12), T, giro=.20, radio=.045)
    trim.caja((x, 1.235, .185), (.25, .145, .085), T, giro=.15, radio=.035)
    trim.caja((x, 1.145, .17), (.03, .08, .03), "cromo_mate")
trim.caja((0, .99, 1.02), (1.22, .28, .14), T, giro=.30, radio=.05)
for x in (-.36, .36):
    trim.caja((x, 1.145, 1.06), (.24, .10, .09), T, giro=.2, radio=.03)

# ---------------------------------------------------------------- lentes (origen en su centro)
for nombre, t, m, alt, s in (("sedan_headlight", (.43, .155), "faro", .62, -1), ("sedan_taillight", (.43, .142), "calavera", .75, 1)):
    o = Malla(nombre, 0)
    g = []
    for u in np.linspace(-1, 1, 9):
        g.append([(u * t[0] / 2 * -s, v * t[1] / 2, s * (.014 + .012 * (1 - abs(u) ** 4) * (1 - abs(v) ** 4))) for v in np.linspace(-1, 1, 5)])
    o.rejilla([c[::1] for c in g], (0, 0, s), m, uv=True)
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        p, q = [(c[0] * t[0] / 2, c[1] * t[1] / 2) for c in (a, b)]
        o.cara([(p[0], p[1], s * .014), (q[0], q[1], s * .014), (q[0], q[1], s * -.03), (p[0], p[1], s * -.03)], (p[0] + q[0], p[1] + q[1], 0), m)
    o.exporta(60)

shell.exporta(38)
roof.exporta(38)
glass.exporta(50)
trim.exporta(34)
doors.exporta()
bpy.ops.export_scene.gltf(filepath=os.path.abspath("assets/models/vehicles/sedan.glb"), export_format="GLB", export_yup=True, export_apply=True, export_tangents=True)
