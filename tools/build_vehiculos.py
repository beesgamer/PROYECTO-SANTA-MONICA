"""Compacto (y su versión taxi), camioneta SUV y pickup: carrocería, cristales, molduras e interior completo.

    Blender -b --python tools/build_vehiculos.py            → assets/models/vehicles/{compacto,suv,pickup}.glb
                                                              y tools/vehiculos.json (medidas para Godot)
    godot --headless --path . --import
    godot --headless --path . -s res://tools/importar_vehiculos.gd   → <nombre>_*.res y <nombre>.tres (VehicleModel)

Diseños propios, sin marca. Coordenadas como en Godot (frente = -Z, origen en el suelo). Todos llevan las
ruedas donde el sedán (x ±0.85, z ±1.35, radio 0.36): la física de SedanBase no cambia.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vehiculos_kit
from vehiculos_kit import Malla, curva

ZR, YR = 1.35, 0.36
N, I, T = "negro", "interior", "tela"
DIR = os.path.abspath("assets/models/vehicles")

# alto: perfil del cofre, cintura y cola. f/a: (z en la base, z arriba) del parabrisas y del medallón; c: fin del vidrio
# lateral. pilares: centros de los postes. faro/cal: centro x, y y tamaño de las lentes. piso: cuánto sube el faldón.
FICHAS = {
    "compacto": dict(
        L=1.98, W=.935, arco=.415, piso=.0, yb=.935, yt=1.475, xb=.822, cae=.165,
        alto=([-1.98, -1.85, -1.45, -1.05, -.7, .5, 1.3, 1.8, 1.98], [.74, .80, .885, .93, .945, .95, .96, .955, .93]),
        f=(-1.06, -.30), a=(1.87, 1.50), c=(1.36, 1.20), pilares=[.26], faro=(.63, .655, .40, .15), cal=(.735, .80, .20, .25),
        defensa=(.325, .56, "defensa"), parrilla=(.0, .50, .86, .10, 3), placa_t=(.69,), asientos=[.10, .98], puertas=(-.86, .30, 1.00),
        cofre=(-1.90, -1.12), cajuela=None, porton=(.64, .60), tapa=(1.46, .84), techo_z=(.60, .95)),
    "suv": dict(
        L=2.32, W=.965, arco=.435, piso=.06, yb=1.065, yt=1.715, xb=.862, cae=.135,
        alto=([-2.32, -2.2, -1.8, -1.1, -.8, .5, 1.4, 2.1, 2.32], [.95, .99, 1.03, 1.06, 1.07, 1.075, 1.08, 1.08, 1.06]),
        f=(-1.04, -.46), a=(2.22, 1.98), c=(1.98, 1.88), pilares=[.24, 1.10], faro=(.68, .83, .36, .20), cal=(.80, .92, .17, .36),
        defensa=(.40, .66, "defensa"), parrilla=(.0, .82, .92, .20, 4), placa_t=(.78,), asientos=[.08, .96], puertas=(-.86, .28, 1.06),
        cofre=(-2.22, -1.10), cajuela=None, porton=(.70, .68), tapa=(1.62, .96), techo_z=(.75, 1.25)),
    "pickup": dict(
        L=2.42, W=.955, arco=.425, piso=.05, yb=.985, yt=1.565, xb=.835, cae=.135,
        alto=([-2.42, -2.3, -1.9, -1.1, -.8, .5, 1.4, 2.2, 2.42], [.87, .91, .95, .98, .99, .99, .99, .99, .985]),
        f=(-.98, -.46), a=(.60, .52), c=(.42, .39), pilares=[], faro=(.70, .755, .34, .19), cal=(.845, .80, .125, .28),
        defensa=(.39, .61, "cromo_mate"), parrilla=(.0, .755, .98, .19, 3), placa_t=(.50,), asientos=[.16], puertas=(-.82, .44, None),
        cofre=(-2.32, -1.04), cajuela=None, porton=(.76, .66), tapa=(.98, .80), techo_z=(.03, .50), caja=(.70, 2.345)),
}


def construir(nombre, F):
    L, W, ARCO, YB, YT, dl = F["L"], F["W"], F["arco"], F["yb"], F["yt"], F["piso"]
    caja_ = F.get("caja")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vehiculos_kit.MATS.clear()

    def alto(z):
        return curva(z, *F["alto"])

    def ancho(z):
        return W - .055 * abs(z / L) ** 3.4

    def perfil(z):
        w, h = ancho(z), alto(z)
        p = [(0, h), (.40 * w, h - .003), (.76 * w, h - .012), (.885 * w, h - .030), (.945 * w, h - .062), (.972 * w, h - .112),
             (.996 * w, .70 + dl), (1.0 * w, .58 + dl), (.995 * w, .45 + dl), (.972 * w, .32 + dl), (.94 * w, .235 + dl), (.88 * w, .205 + dl), (0, .205 + dl)]
        t = np.concatenate([[0], np.cumsum([math.dist(p[i], p[i + 1]) ** 0.5 for i in range(len(p) - 1)])])
        s = np.concatenate([np.linspace(t[i], t[i + 1], n, endpoint=False) for i, n in enumerate([3, 3, 3, 3, 4, 8, 5, 5, 5, 4, 2, 3])] + [[t[-1]]])
        r = [[curva(u, t, [q[0] for q in p]), curva(u, t, [q[1] for q in p])] for u in s]
        r[6] = list(p[2])   # borde exacto de los huecos de cabina y caja
        r[9] = list(p[3])
        return r

    def comba(x, z):
        e = np.clip((abs(z) - (L - .50)) / .50, 0, 1)
        return z - math.copysign(.060 * (abs(x) / .86) ** 3 * e * e, z)

    def costado(z, y):
        p = perfil(z)[12:40]
        return float(np.interp(-y, [-q[1] for q in p], [q[0] for q in p]))

    def arco(x, y, z):
        if x < .62:
            return x, y, z
        for zr in (-ZR, ZR):
            dz, dy = z - zr, y - YR
            d = math.hypot(dz, dy)
            x += .036 * math.exp(-((d - ARCO) / .060) ** 2)
            if d < ARCO:
                if dy >= 0 and d > 1e-6:
                    return x, YR + dy / d * ARCO, zr + dz / d * ARCO
                return x, y, zr + math.copysign(math.sqrt(max(ARCO ** 2 - dy * dy, 0)), dz or 1)
        return x, y, z

    def anillo(z):
        t = np.clip((abs(z) - (L - .07)) / .07, 0, 1)
        k = .035 * (1 - math.sqrt(max(0, 1 - t * t)))
        return [(x * (1 - k), .55 + (y - .55) * (1 - 2.2 * k)) for x, y in perfil(z)]

    hab = (F["f"][0] + .10, F["a"][0] - .10)            # hueco de la cabina
    a0, a1 = ZR - .50, ZR + .50
    zs = [np.linspace(-L, -L + .07, 6), np.linspace(-L + .07, -a1, 8), np.linspace(-a1, -a0, 46), np.linspace(-a0, a0, 14),
          np.linspace(a0, a1, 46), np.linspace(a1, L - .07, 8), np.linspace(L - .07, L, 6), hab]
    if caja_:
        zs.append(caja_)
    zs = np.unique(np.concatenate(zs).round(4))
    zs = np.array([z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > .003 or z in (hab + (caja_ or ()))])

    shell, trim, roof, glass = Malla(nombre + "_shell"), Malla(nombre + "_trim"), Malla(nombre + "_roof"), Malla(nombre + "_greenhouse")
    for lado in (1, -1):
        g = []
        for z in zs:
            f = []
            for x, y in anillo(z):
                x2, y2, z2 = arco(x, y, z)
                f.append((x2 * lado, y2, comba(x, z2)))
            g.append(f)

        def hueco(c, q):
            if c[1] > .72:
                zc = c[2]
                if hab[0] < zc < hab[1] and abs(c[0]) < .76 * ancho(zc) - .001 and abs(max(p[1] for p in q) - alto(zc)) < .03:
                    return True
                if caja_ and caja_[0] < zc < caja_[1] and abs(c[0]) < .885 * ancho(zc) - .001 and abs(max(p[1] for p in q) - alto(zc)) < .06:
                    return True
            if abs(c[0]) < .62:
                return False
            if max(p[2] for p in q) - min(p[2] for p in q) > .12 and any(abs(abs(p[2]) - ZR) < ARCO for p in q) and c[1] < .8:
                return True
            return any(math.hypot(c[2] - zr, c[1] - YR) < ARCO * .975 for zr in (-ZR, ZR))
        shell.rejilla(g, lambda c: (c[0], (c[1] - .55) * 1.4, 0), "pintura", salta=hueco)
    for s in (-1, 1):
        arr = anillo(s * L)
        xs = np.array([p[0] for p in arr])
        im = int(xs.argmax())
        cols = []
        for x in np.linspace(-1, 1, 41) * xs.max():
            ax = abs(x)
            yt = np.interp(ax, xs[:im + 1], [p[1] for p in arr[:im + 1]])
            yb = np.interp(ax, xs[im:][::-1], [p[1] for p in arr[im:]][::-1])
            cols.append([(x, y, comba(x, s * L)) for y in np.linspace(yb, yt, 9)])
        shell.rejilla(cols, (0, 0, s), "pintura")
    # arcos de rueda
    for lado in (1, -1):
        for zr in (-ZR, ZR):
            aa = np.linspace(math.radians(-22), math.radians(202), 40)
            borde = [(zr + math.cos(a) * ARCO, YR + math.sin(a) * ARCO) for a in aa]
            ext = [costado(z, y) + .034 for z, y in borde]
            fuera = lambda c, zr=zr: (0, YR - c[1], zr - c[2])
            shell.rejilla([[(x * lado, y, z), ((x - .050) * lado, y, z)] for (z, y), x in zip(borde, ext)], fuera, "pintura")
            trim.rejilla([[((x - .048) * lado, y, z), (.50 * lado, y, z)] for (z, y), x in zip(borde, ext)], fuera, "tolva")
            trim.cara([(.50 * lado, y, z) for z, y in borde], (lado, 0, 0), "tolva")
            if nombre != "compacto":   # ceja de plástico
                trim.rejilla([[((x + .004) * lado, YR + (y - YR) * k, zr + (z - zr) * k) for k in (.995, 1.075)] for (z, y), x in zip(borde, ext)], (lado, 0, 0), N)

    # ------------------------------------------------------------ cabina
    def X(y):
        t = (y - YB) / (YT - YB)
        return F["xb"] - F["cae"] * t + .022 * math.sin(math.pi * min(1, max(0, t)))

    def linea(par):
        return lambda y: par[0] + (par[1] - par[0]) * (y - YB) / (YT - YB)
    zF, zA, zC = linea(F["f"]), linea(F["a"]), linea(F["c"])
    xt = X(YT)
    zm, zl = (F["f"][1] + F["a"][1]) / 2, (F["a"][1] - F["f"][1]) / 2 + .06

    def techo(x, z):
        u, t = x / xt, (z - zm) / zl
        return YT + .010 + .042 * (1 - u * u) + .022 * (1 - t * t)
    g = []
    for k in np.linspace(0, 1, 17):
        f = []
        for u in np.linspace(-1, 1, 25):
            a, b = F["f"][1] - .065 * (1 - u * u), F["a"][1] + .045 * (1 - u * u)
            z = a + (b - a) * k
            f.append((u * (xt + .008), techo(min(xt, abs(u * (xt + .008))), z) if abs(u) < .999 else YT - .016, z))
        g.append(f)
    roof.rejilla(g, (0, 1, 0), "pintura")
    trim.rejilla([[(p[0] * .97, p[1] - .030, p[2]) for p in f] for f in g], (0, -1, 0), I)     # cielo raso
    YS = np.linspace(YB - .02, YT + .004, 11)
    for s in (1, -1):
        def tira(z0, z1, n=1):
            roof.rejilla([[(X(y) * s, y, z0(y) + (z1(y) - z0(y)) * k) for y in YS] for k in np.linspace(0, 1, n + 1)], (s, .25, 0), "pintura")
            trim.rejilla([[((X(y) - .034) * s, y, z0(y) + (z1(y) - z0(y)) * k) for y in YS] for k in (0, 1)], (-s, 0, 0), I)
        cortes = [(zF, lambda y: zF(y) + .062)]
        for p in F["pilares"]:
            cortes.append(((lambda y, p=p: p - .036), (lambda y, p=p: p + .036)))
        cortes.append((zC, zA))
        for i, (a, b) in enumerate(cortes):
            tira(a, b, 3 if i == len(cortes) - 1 else 1)
            for z_, hacia in ((a, -1), (b, 1)):
                if (i, hacia) in ((0, -1), (len(cortes) - 1, 1)):
                    continue
                roof.rejilla([[(X(y) * s, y, z_(y)) for y in YS], [((X(y) - .034) * s, y, z_(y)) for y in YS]], (0, 0, hacia), "pintura")
                trim.barra((X(YB) * s + .003 * s, YB, z_(YB)), (X(YT - .03) * s + .003 * s, YT - .03, z_(YT - .03)), .014, .006, (s, .25, 0), N)
        roof.rejilla([[(X(y) * s, y, z) for y in (YT - .036, YT - .016, YT + .004)] for z in np.linspace(F["f"][1], F["a"][1], 9)], (s, .3, 0), "pintura")
        for (_, a), (b, _) in zip(cortes, cortes[1:]):
            glass.rejilla([[((X(y) - .014) * s, y, a(y) - .006 + (b(y) - a(y) + .012) * k) for y in YS] for k in np.linspace(0, 1, 5)], (s, .25, 0), "vidrio")
        trim.barra((X(YB) * s, YB + .004, zF(YB) + .03), (X(YB) * s, YB + .010, zC(YB) + .02), .026, .012, (s, .2, 0), N)
        trim.barra((X(YT - .03) * s, YT - .032, F["f"][1] + .05), (X(YT - .03) * s, YT - .032, zC(YT) + .005), .016, .008, (s, .3, 0), N)
    for z_, b, sg in ((zF, .068, -1), (zA, .048 if not caja_ else .02, 1)):
        g = []
        for u in np.linspace(-1, 1, 17):
            g.append([(u * (X(y) - .006), y + k * (techo(min(xt, abs(u * xt)), z_(YT)) - YT - .004), z_(y) + sg * b * (1 - u * u))
                      for k in np.linspace(0, 1, 9) for y in [YB - .012 + (YT - YB + .012) * k]])
        glass.rejilla(g, (0, .4, sg), "vidrio")
        per = [g[i][0] for i in range(17)] + [g[-1][k] for k in range(1, 9)] + [g[i][-1] for i in range(15, -1, -1)] + [g[0][k] for k in range(7, -1, -1)]
        for p, q in zip(per, per[1:]):
            trim.barra(p, q, .032, .007, (0, .6, sg), N)
    if caja_:     # pared trasera de la cabina bajo el medallón
        roof.rejilla([[(u * .80, y, F["a"][0] + .02 * (1 - u * u)) for y in (.62, YB + .004)] for u in np.linspace(-1, 1, 9)], (0, 0, 1), "pintura")

    # ------------------------------------------------------------ interior
    piso = .36 + dl
    zi = [z for z in zs if hab[0] - 1e-6 <= z <= hab[1] + 1e-6]
    borde = [(.76 * ancho(z), alto(z) - .012, z) for z in zi]
    for s in (1, -1):
        trim.rejilla([[(x * s, y, z), ((x + .012) * s, y - .10, z), ((x + .012) * s, piso + .22, z), ((x - .04) * s, piso, z)] for x, y, z in borde], (-s, 0, 0), I)
        for z0, z1 in zip((F["puertas"][0],) + F["puertas"][1:], F["puertas"][1:]):   # coderas
            if z1:
                trim.caja((.70 * s, YB - .20, (z0 + z1) / 2 + .06), (.07, .055, (z1 - z0) * .62), T, radio=.018)
    trim.cara([(-.70, piso, hab[0]), (.70, piso, hab[0]), (.70, piso, hab[1]), (-.70, piso, hab[1])], (0, 1, 0), N)
    for z, n in ((hab[0], 1), (hab[1], -1)):
        w = .76 * ancho(z)
        trim.cara([(-w, piso, z), (w, piso, z), (w, alto(z) - .012, z), (0, alto(z), z), (-w, alto(z) - .012, z)], (0, 0, n), I)
    z0 = F["f"][0]
    trim.caja((0, YB + .005, z0 + .27), (1.42, .12, .40), I, radio=.045)
    trim.caja((0, YB - .16, z0 + .30), (1.38, .24, .26), I, radio=.04)
    trim.caja((-.36, YB + .075, z0 + .33), (.36, .075, .18), I, radio=.03)
    trim.caja((0, YB - .03, z0 + .478), (.26, .15, .02), N, radio=.006)
    for k in (-1, 1):
        trim.caja((.52 * k, YB + .01, z0 + .474), (.14, .05, .012), "cromo_mate", radio=.004)
    trim.caja((0, piso + .11, z0 + .80), (.20, .22, .80), I, radio=.03)
    trim.barra((0, piso + .20, z0 + .66), (0, piso + .36, z0 + .70), .030, .015, (0, 0, 1), N)
    vz = z0 + .56

    def vol(t, r=.178):
        return (-.36 + r * math.cos(t), YB + .045 + r * math.sin(t) * .88, vz - r * math.sin(t) * .42)
    for k in range(20):
        a, b = k / 20 * 2 * math.pi, (k + 1) / 20 * 2 * math.pi
        trim.barra(vol(a), vol(b), .026, .020, (0, .4, .9), N)
        trim.barra(vol(b), vol(a), .026, .010, (0, -.4, -.9), N)
    for a, b in ((math.pi, 0), (-math.pi / 2, math.pi / 2)):
        trim.barra(vol(a, .165), vol(b, .02 if b else .165), .038, .018, (0, .4, .9), N)
    trim.caja(vol(0, 0), (.10, .085, .035), N, giro=-.42, radio=.015)
    for i, z in enumerate(F["asientos"]):
        alto_r = YB + .12
        if i == 0 and not caja_:
            anchos = [(-.36, .48), (.36, .48)]
        elif i == 0:
            anchos = [(-.34, .58), (.34, .58)]
        else:
            anchos = [(0, 1.24 if z + .3 < ZR - ARCO + .2 else 1.0)]
        for x, w in anchos:
            trim.caja((x, piso + .19, z - .18), (w, .17, .50), T, giro=-.06, radio=.05)
            trim.caja((x, (piso + .24 + alto_r) / 2, z + .10), (w, alto_r - piso - .22, .13), T, giro=.20, radio=.05)
        for x in ((-.36, .36) if i == 0 else (-.36, 0, .36)):
            trim.caja((x, alto_r + .10, z + .185), (.25, .15, .085), T, giro=.15, radio=.035)
            trim.caja((x, alto_r + .01, z + .17), (.05, .08, .02), "cromo_mate")
    if not caja_:     # tolvas traseras vistas desde dentro y piso de la cajuela
        for s in (1, -1):
            trim.caja((.60 * s, (piso + .80) / 2, ZR), (.24, .80 - piso + .02, 2 * ARCO + .06), I, radio=.04)
        trim.caja((0, YB - .16, (F["asientos"][-1] + .22 + hab[1]) / 2 + .02), (1.36, .03, hab[1] - F["asientos"][-1] - .22), I)
    trim.caja((0, YT - .10, F["f"][1] + .02), (.22, .065, .03), N, radio=.012)   # retrovisor

    # ------------------------------------------------------------ caja de la pickup
    if caja_:
        yp = .66
        zc = [z for z in zs if caja_[0] - 1e-6 <= z <= caja_[1] + 1e-6]
        for s in (1, -1):
            shell.rejilla([[(.885 * ancho(z) * s, alto(z) - .030, z), ((.885 * ancho(z) - .012) * s, alto(z) - .055, z), ((.885 * ancho(z) - .012) * s, yp, z)] for z in zc], (-s, .05, 0), "pintura")
            trim.caja((.66 * s, (yp + .83) / 2, ZR), (.34, .83 - yp + .02, 2 * ARCO + .05), "defensa", radio=.05)
            trim.barra((.915 * ancho(1) * s, alto(1) - .032, caja_[0] + .02), (.905 * ancho(2.2) * s, alto(2) - .032, caja_[1] - .02), .07, .012, (0, 1, 0), N)   # protector del borde
            for z in (1.0, 1.75):
                trim.caja((.865 * s * ancho(z) / W, .90, z), (.03, .05, .05), "cromo_mate", radio=.008)
        for z, n in ((caja_[0], 1), (caja_[1], -1)):
            w = .885 * ancho(z) - .012
            shell.cara([(-w, yp, z), (w, yp, z), (w, alto(z) - .030, z), (-w, alto(z) - .030, z)], (0, 0, n), "pintura")
        trim.cara([(-.83, yp, caja_[0]), (.83, yp, caja_[0]), (.83, yp, caja_[1]), (-.83, yp, caja_[1])], (0, 1, 0), "defensa")
        for k in range(9):
            trim.caja((-.44 + k * .11, yp + .008, sum(caja_) / 2), (.045, .016, caja_[1] - caja_[0] - .06), "defensa", radio=.005)
        for s in (1, -1):     # arco protector tras la cabina
            trim.caja((.70 * s, 1.20, caja_[0] + .07), (.055, .62, .055), N, radio=.02)
            trim.barra((.70 * s, 1.48, caja_[0] + .07), (.74 * s, .97, caja_[0] + .52), .05, .05, (s, .4, 0), N)
            trim.barra((.74 * s, .97, caja_[0] + .52), (.70 * s, 1.48, caja_[0] + .07), .05, .02, (-s, -.4, 0), N)
        trim.caja((0, 1.50, caja_[0] + .07), (1.455, .055, .055), N, radio=.02)

    # ------------------------------------------------------------ molduras
    def camino(s, hasta):
        pts = [(ancho(z), z) for z in np.linspace(hasta, L - .10, 4)] + [(x, comba(x, L)) for x in np.linspace(.82, 0, 12)]
        pts = pts + [(-x, z) for x, z in pts[-2::-1]]
        r = []
        for i, (x, z) in enumerate(pts):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, nz = -(b[1] - a[1]) / n, (b[0] - a[0]) / n
            if nx * x + nz * (z - 1.0) < 0:
                nx, nz = -nx, -nz
            r.append((x, z * s, nx, nz * s))
        return r
    y0, y1, md = F["defensa"]
    h = y1 - y0
    hasta = ZR + ARCO + .035
    for s in (-1, 1):
        trim.barrido(camino(s, hasta), [(-.03, y0), (.045, y0 + .005), (.070, y0 + .035), (.076, y0 + h * .45), (.072, y1 - .035), (.050, y1 - .006), (-.03, y1)], md)
        if md == "defensa":
            trim.barrido(camino(s, hasta + .02), [(.072, y0 + h * .55), (.083, y0 + h * .56), (.083, y0 + h * .66), (.072, y0 + h * .67)], N)
        for lado in (-1, 1):
            x0 = .64 * lado
            trim.caja((x0, y0 + h * .36, s * (abs(comba(x0, L)) + .072)), (.16, .05, .022), "ambar" if s < 0 else "blanco", radio=.006)
    for lado in (1, -1):
        pz = [p for p in F["puertas"] if p is not None]
        for z0_, z1_ in zip(pz, pz[1:]):
            for k in range(6):
                a, b = z0_ + .02 + (z1_ - z0_ - .04) * k / 6, z0_ + .02 + (z1_ - z0_ - .04) * (k + 1) / 6
                if b < ZR - ARCO - .02:
                    trim.barra((costado(a, .58 + dl) * lado, .58 + dl, a), (costado(b, .58 + dl) * lado, .58 + dl, b), .058, .014, (lado, 0, 0), N)
            trim.caja(((costado(z1_ - .13, YB - .13) + .010) * lado, YB - .13, z1_ - .13), (.026, .030, .14), N if nombre == "pickup" else "cromo_mate", radio=.008)
        for k in range(8):
            a, b = -.88 + 1.76 * k / 8, -.88 + 1.76 * (k + 1) / 8
            trim.barra((costado(a, .25 + dl) * lado, .25 + dl, a), (costado(b, .25 + dl) * lado, .25 + dl, b), .085, .014, (lado, -.3, 0), N)
        if nombre != "compacto":    # estribo tubular
            trim.caja((.955 * lado, .285, 0), (.10, .045, 1.62), "cromo_mate" if nombre == "pickup" else N, radio=.018)
        ze = F["f"][0] + .25
        trim.caja(((F["xb"] + .155) * lado, YB + .095, ze), (.19, .135 if nombre == "compacto" else .18, .09), N, radio=.032)
        trim.barra((F["xb"] * lado, YB + .035, ze), ((F["xb"] + .10) * lado, YB + .070, ze), .05, .03, (0, 1, 0), N)
        trim.caja(((F["xb"] + .155) * lado, YB + .095, ze + .0455), (.16, .105 if nombre == "compacto" else .15, .006), "cromo")
        if nombre == "suv":     # rieles del techo
            x = xt - .035
            trim.caja((x * lado, techo(x, zm) + .060, zm + .05), (.028, .024, 1.80), "cromo_mate", radio=.009)
            for z in (zm - .80, zm + .05, zm + .90):
                trim.caja((x * lado, techo(x, z) + .025, z), (.030, .060, .07), N, radio=.008)
    _, py, pw, ph, barras = F["parrilla"]
    zp = -(L + .004)
    trim.caja((0, py, zp + .004), (pw if nombre != "compacto" else pw, ph, .035), N, radio=.010)
    for k in range(barras):
        trim.caja((0, py - ph / 2 + ph * (k + 1) / (barras + 1), zp - .018), (pw - .06, .012 if nombre != "pickup" else .022, .016), "cromo_mate" if nombre != "compacto" else N, radio=.003)
    trim.caja((0, py if nombre != "compacto" else .655, zp - .024), (.085, .060, .014), "cromo", radio=.006)
    if nombre == "compacto":
        trim.caja((0, .655, zp + .006), (.80, .07, .022), N, radio=.008)
    lentes = {}
    for tipo, (x, y, w, h_), s in (("faro", F["faro"], -1), ("cal", F["cal"], 1)):
        zl_ = abs(comba(x + w * .30, L))
        lentes[tipo] = [x, y, s * (zl_ + .012)]
        for lado in (-1, 1):
            trim.caja((x * lado, y, s * (zl_ - .022)), (w + .022, h_ + .022, .060), N, radio=.012)
        o = Malla("%s_%s" % (nombre, "headlight" if tipo == "faro" else "taillight"), 0)
        e = 2.6 if nombre == "compacto" else 5
        g = []
        for u in np.linspace(-1, 1, 11):
            g.append([(u * w / 2 * -s, v * h_ / 2, s * (.010 + .018 * (1 - abs(u) ** e) * (1 - abs(v) ** e))) for v in np.linspace(-1, 1, 7)])
        o.rejilla(g, (0, 0, s), "faro" if tipo == "faro" else "calavera", uv=True)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            p, q = [(c[0] * w / 2, c[1] * h_ / 2) for c in (a, b)]
            o.cara([(p[0], p[1], s * .010), (q[0], q[1], s * .010), (q[0], q[1], s * -.03), (p[0], p[1], s * -.03)], (p[0] + q[0], p[1] + q[1], 0), "faro" if tipo == "faro" else "calavera")
        o.exporta(60)
    for s, y, z in ((-1, (y0 + y1) / 2 + .01, L + .092), (1, F["placa_t"][0], L + (.012 if nombre != "pickup" else .092))):
        trim.cara([(-.15 * -s, y - .075, s * z), (.15 * -s, y - .075, s * z), (.15 * -s, y + .075, s * z), (-.15 * -s, y + .075, s * z)], (0, 0, s), "placa", [(1, 0), (0, 0), (0, 1), (1, 1)])
        trim.caja((0, y, s * (z - .009)), (.315, .165, .016), N)
    if not caja_:
        trim.caja((0, F["placa_t"][0] + .105, L + .004), (.42, .026, .03), "cromo", radio=.006)
        trim.barra((-.02, YB + .03, F["a"][0] + .052), (.40, YB + .075, F["a"][0] + .030), .016, .014, (0, .3, 1), N)   # limpiador trasero
        trim.caja((0, YT - .075, F["a"][1] + .085), (.30, .022, .02), "calavera", radio=.004)   # tercera luz
    else:
        trim.caja((0, .865, L + .004), (.22, .050, .022), N, radio=.008)
        trim.caja((0, YT + .005, F["a"][1] + .060), (.26, .026, .02), "calavera", radio=.004)
    for x0 in (-.44, .10):
        z_ = F["f"][0]
        trim.barra((x0, YB + .012, z_ - .060), (x0 + .48, YB + .058, z_ - .010), .015, .013, (0, .8, -.5), N)
    trim.barra((.66, alto(F["f"][0] - .1), F["f"][0] - .06), (.74, YT + .14, F["f"][0] + .25), .007, .007, (1, 0, 0), N)
    for k in range(10):
        a, b = k / 10 * 2 * math.pi, (k + 1) / 10 * 2 * math.pi
        for r, f in ((.028, 1), (.023, -1)):
            pa, pb = [(-.54 + r * math.cos(t), .235 + dl + r * math.sin(t)) for t in (a, b)]
            trim.cara([(pa[0], pa[1], L - .25), (pb[0], pb[1], L - .25), (pb[0], pb[1], L + .05), (pa[0], pa[1], L + .05)], (f * math.cos(a + .3), f * math.sin(a + .3), 0), "cromo_mate")
    trim.cara([(-.60, .215 + dl, -L + .15), (.60, .215 + dl, -L + .15), (.60, .215 + dl, L - .15), (-.60, .215 + dl, L - .15)], (0, -1, 0), "tolva")

    # ------------------------------------------------------------ letrero y número del taxi
    if nombre == "compacto":
        taxi = Malla("compacto_taxi")
        yt_ = techo(0, .15)
        taxi.caja((0, yt_ + .012, .15), (.46, .03, .17), N, radio=.010)
        taxi.caja((0, yt_ + .095, .15), (.42, .145, .12), "letrero", radio=.030)
        taxi.exporta(40)
        textos = []
        for txt, tam, pos, rot in (("TAXI", .125, (0, yt_ + .055, .086), 0), ("TAXI", .125, (0, yt_ + .055, .214), math.pi),
                                   ("TAXI 214", .115, (1, .665, .02), -math.pi / 2), ("TAXI 214", .115, (-1, .665, .02), math.pi / 2)):
            cu = bpy.data.curves.new("t", "FONT")
            cu.body, cu.size, cu.align_x, cu.extrude, cu.resolution_u = txt, tam, "CENTER", 0.0, 3
            cu.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf") if os.path.exists("/System/Library/Fonts/Supplemental/Arial Bold.ttf") else cu.font
            o = bpy.data.objects.new("t", cu)
            bpy.context.scene.collection.objects.link(o)
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(o)
            m = Malla("x")
            for p in me.polygons:
                q = []
                for i in p.vertices:
                    u, v = me.vertices[i].co.x, me.vertices[i].co.y
                    if rot in (0, math.pi):
                        sg = -1 if rot == 0 else 1
                        q.append((-u if rot == 0 else u, pos[1] + v, pos[2] + (.002 * sg)))
                    else:
                        z = pos[2] + (-u if pos[0] > 0 else u)
                        q.append(((costado(z, pos[1] + v) + .006) * pos[0], pos[1] + v, z))
                textos.append((q, (0, 0, -1) if rot == 0 else (0, 0, 1) if rot == math.pi else (pos[0], 0, 0)))
        letras = Malla("compacto_taxi_texto")
        for q, f in textos:
            letras.cara(q, f, "letras")
        letras.exporta(80)

    shell.exporta(38)
    roof.exporta(38)
    glass.exporta(50)
    trim.exporta(34)
    bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (DIR, nombre), export_format="GLB", export_yup=True, export_apply=True, export_tangents=True)
    P = F["puertas"]
    return dict(largo=L, ancho=W, techo=YT + .07, cintura=YB, faro=lentes["faro"], calavera=lentes["cal"], cofre=F["cofre"], puertas=[P[0], P[1], P[2] if P[2] else 99.0],
                faldon=.285 + dl, porton=F["porton"], tapa=F["tapa"], caja=list(caja_) if caja_ else None, arco=ARCO)


medidas = {n: construir(n, f) for n, f in FICHAS.items()}
json.dump(medidas, open("tools/vehiculos.json", "w"), indent=1)
