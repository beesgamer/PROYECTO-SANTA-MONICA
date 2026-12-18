"""Teatro del Pueblo (foro de la plaza) y el costado poniente del Santuario: escuela, terraza arbolada, asta y monumento.

Uso: /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_teatro.py [-- foro escuela mobiliario]

Lee tools/la_piedad/datos/calle_teatro.json (lo escribe preparar_mapa.py) y deja en assets/models/streets/teatro/:
  foro.glb        escenario, columnas, entablamento labrado, águila, mampara, escaleras y bodega
  escuela.glb     muro de piedra braza, portada de cantera, aulas y azotea
  mobiliario.glb  asta con bandera, monumento, árboles de la terraza, palma y laureles en cubo
La terraza y su escalinata van con el atrio en santuario_la_piedad.glb. Referencias: refs/teatro. Sin luces: los reflectores son solo malla.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calles_kit as C
import build_calle_plaza_1 as Q
import bpy
import numpy as np
from calles_kit import BLANCO, CORNISA, Frente, K, Malla, P, caja, derrame, lamina, lejos, letras, muro, perfil, portada, ventana

CALLE = "teatro"
D = json.load(open(os.path.join(K.RAIZ, "tools", "la_piedad", "datos", "calle_teatro.json")))
CANTERA = "estuco"  # la cantera del foro es más clara y gris que la del Santuario: sale de la región clara del atlas
PIEDRA = (0.46, 0.36, 0.265)  # los tintes multiplican en espacio lineal
PIEDRA_CLARA = (0.55, 0.44, 0.33)
ROSA, ROSA_CLARA = (0.9, 1.0, 1.0), (1.0, 1.0, 1.0)  # cantera del atlas
AMARILLO = (1.0, 0.77, 0.38)
MOSTAZA = (0.9, 0.52, 0.1)
VERDE_HERRERIA = (0.03, 0.13, 0.075)


def tinte(c, k):
    return tuple(k * x for x in c)


# ==================================================================== foro
S, T = 5.35, 3.4  # medio ancho y medio fondo del escenario
PISO = {tuple(float(v) for v in k.split(",")): y for k, y in D["foro"]["piso"].items()}
COLUMNA_U, COLUMNA_D, R = S - 0.42, T - 0.42, 0.3
VIGA, CORONA = 3.15, 4.5  # bajo de la viga y alto de la cornisa
ANCHO_ESCALERA, DESCANSO = 1.35, 2.1
ALTO_PELDANO, HUELLA = 0.165, 0.3


def suelo(a, b):
    """Cota del piso de la plaza en (a, b) del foro."""
    tabla = [[PISO[x, y] for y in (-4.0, 0.0, 4.0)] for x in (-7.0, 0.0, 7.0)]
    por_b = [np.interp(b, (-4, 0, 4), f) for f in tabla]
    return float(np.interp(a, (-7, 0, 7), por_b))


def cuatro(s, t):
    """Los cuatro frentes de un rectángulo centrado: el de la plaza, derecha, fondo e izquierda."""
    e = [(-s, -t), (s, -t), (s, t), (-s, t)]
    return [Frente(e[i], e[(i + 1) % 4]) for i in range(4)]


def anillo(s, t):
    return [[-s, -t], [s, -t], [s, t], [-s, t]]


def escalera(lado):
    """(peldaños, pie en d) de la escalera de un costado; lado = -1 izquierda, 1 derecha."""
    u = lado * (S + ANCHO_ESCALERA / 2)
    ini = T - DESCANSO
    n = 5
    while -n * ALTO_PELDANO > suelo(u, ini - n * HUELLA) + 0.02:
        n += 1
    return n, ini - n * HUELLA


def ao_foro(p):
    x, y, z = p
    k = 0.72 + 0.28 * float(C.suave(suelo(-x, z) - 0.05, suelo(-x, z) + 0.7, y))
    if abs(x) < S - 0.2 and abs(z) < T - 0.2 and y > 2.9:
        k *= 0.88
    return k


def columna_foro(m, u, d):
    caja(m, Frente((u - 1, d), (u + 1, d)), 1 - 0.42, 1 + 0.42, 0.06, 0.2, -0.42, 0.42, reg=CANTERA, color=PIEDRA_CLARA, caras="uUYdD")
    h = VIGA
    per = [(R * 1.32, 0.2), (R * 1.38, 0.25), (R * 1.32, 0.31), (R * 1.14, 0.33), (R * 1.18, 0.38), (R * 1.04, 0.42), (R, 0.46), (R * 0.99, 1.2), (R * 0.95, 2.1), (R * 0.88, h - 0.5),
           (R * 1.0, h - 0.48), (R * 1.0, h - 0.43), (R * 0.88, h - 0.41), (R * 0.88, h - 0.3), (R * 1.1, h - 0.22), (R * 1.3, h - 0.12)]
    if lejos():
        per = [(R * 1.35, 0.2), (R * 1.1, 0.4), (R * 0.88, h - 0.4), (R * 1.3, h - 0.12)]
    P.torno(m, per, 20, CANTERA, PIEDRA_CLARA, c=(-u, 0, d), min_n=9)
    caja(m, Frente((u - 1, d), (u + 1, d)), 1 - 0.43, 1 + 0.43, h - 0.12, h, -0.43, 0.43, reg=CANTERA, color=PIEDRA_CLARA, caras="uUydD")
    if not lejos():
        for y in (1.05, 1.9):  # juntas de los tambores
            P.torno(m, [(R * 0.995, y - 0.008), (R * 0.95, y), (R * 0.985, y + 0.008)], 20, CANTERA, tinte(PIEDRA, 0.55), c=(-u, 0, d))


def zocalo(m):
    """Basamento: rodapié moldurado, tableros de cantera, cordón superior y dados de rombos en las esquinas."""
    for i, f in enumerate(cuatro(S, T)):
        L = f.largo
        ext = lambda u: f.a + f.t * u  # (u, d) del foro
        pie = lambda u: suelo(*ext(u)) - 0.25
        # Muro inclinado por abajo: sigue el piso de la plaza.
        trozos = [0, 0.95] + [0.95 + (L - 1.9) * k / max(1, round((L - 1.9) / 0.56)) for k in range(1, max(1, round((L - 1.9) / 0.56)))] + [L - 0.95, L]
        if lejos():
            trozos = [0, 0.95, L - 0.95, L]
        for a, b in zip(trozos, trozos[1:]):
            esquina = b - a > 0.9 and (a == 0 or b == L)
            base = min(suelo(*ext(a)), suelo(*ext(b)))
            alto = max(suelo(*ext(a)), suelo(*ext(b)))
            if esquina:
                caja(m, f, a - 0.05 * (a == 0), b + 0.05 * (b == L), pie(a) - 0.1, -0.16, -0.1, 0.05, reg=CANTERA, color=PIEDRA, caras="uUD")
                y0, y1 = alto + 0.36, -0.3
                g = 0.12
                # La celosía se repite sin deformarse en paños de 40 cm.
                nu, nv = 2, max(1, round((y1 - y0) / 0.36))
                for p in range(nu):
                    for q in range(nv):
                        ua, ub = a + g + (b - a - 2 * g) * p / nu, a + g + (b - a - 2 * g) * (p + 1) / nu
                        ya, yb = y0 + (y1 - y0) * q / nv, y0 + (y1 - y0) * (q + 1) / nv
                        m.cara([f(ua, ya, 0.062), f(ub, ya, 0.062), f(ub, yb, 0.062), f(ua, yb, 0.062)], f.dir(0, 0, 1), "celosia", PIEDRA_CLARA, [(0, 0), (1, 0), (1, 1), (0, 1)])
                if not lejos():
                    for q in ((a + g - 0.05, a + g, y0 - 0.05, y1 + 0.05), (b - g, b - g + 0.05, y0 - 0.05, y1 + 0.05), (a + g, b - g, y0 - 0.05, y0), (a + g, b - g, y1, y1 + 0.05)):
                        caja(m, f, *q, 0.04, 0.085, reg=CANTERA, color=PIEDRA_CLARA)
                z = 0.05
            else:
                tono = random.Random(int(a * 977) + i).uniform(0.9, 1.06)
                h = 0.012 if not lejos() else 0.0
                m.cara([f(a, pie(a), -h), f(b, pie(b), -h), f(b, -0.16, -h), f(a, -0.16, -h)], f.dir(0, 0, 1), CANTERA, tinte(PIEDRA, 0.6 if h else 1))
                if h:
                    # Tablero con junta de 2 cm a cada lado.
                    m.cara([f(a + 0.011, pie(a), 0), f(b - 0.011, pie(b), 0), f(b - 0.011, -0.16, 0), f(a + 0.011, -0.16, 0)], f.dir(0, 0, 1), CANTERA, tinte(PIEDRA, tono))
                z = 0.0
            # Rodapié con toro y escocia; escalonado con la cuesta.
            ya, yb = suelo(*ext(a)), suelo(*ext(b))
            per = [(0.17, -0.3), (0.17, 0.14), (0.15, 0.17), (0.11, 0.18), (0.1, 0.22), (0.12, 0.25), (0.1, 0.29), (0.05, 0.3), (0.04, 0.33), (0.0, 0.36)]
            if lejos():
                per = [per[0], per[1], per[-1]]
            ea, eb = (-1 if a == 0 else 0), (1 if b == L else 0)
            for (d0, h0), (d1, h1) in zip(per, per[1:]):
                p0, p1 = d0 + z, d1 + z
                m.cara([f(a + ea * p0, ya + h0, p0), f(b + eb * p0, yb + h0, p0), f(b + eb * p1, yb + h1, p1), f(a + ea * p1, ya + h1, p1)], f.dir(0, d0 - d1 + 0.001, h1 - h0 + 0.001), CANTERA, PIEDRA_CLARA)
            if z and not lejos():  # costados del rodapié del dado
                for u, s, yy in ((a, -1, ya), (b, 1, yb)):
                    if 0 < u < L:
                        m.cara([f(u, yy - 0.3, 0.0), f(u, yy - 0.3, 0.22)] + [f(u, yy + h, d + z) for d, h in per[1:]] + [f(u, yy + 0.36, 0)], f.dir(s, 0, 0), CANTERA, PIEDRA)
    # Cordón superior: bocel volado sobre el que se apoyan las columnas.
    cordon = [(0.0, -0.18), (0.05, -0.17), (0.07, -0.12), (0.15, -0.1), (0.19, -0.05), (0.19, 0.0), (0.16, 0.05), (0.1, 0.06)]
    P.moldura(m, anillo(S, T), 0, cordon[::2] + cordon[-1:] if lejos() else cordon, CANTERA, PIEDRA_CLARA)
    for a, b in (((-S, -T), (S, -T)), ((S, T), (-S, T)), ((S, -T), (S, T)), ((-S, T), (-S, -T))):
        f = Frente(a, b)
        m.plano(lambda u, d: f(u, 0.06, d), 0, f.largo, -0.42, 0.1, f.dir(0, 1, 0), CANTERA, PIEDRA_CLARA)


def escaleras(m):
    for lado in (-1, 1):
        n, ini = escalera(lado)
        u0, u1 = sorted((lado * S, lado * (S + ANCHO_ESCALERA)))
        fondo = Frente((u0, T), (u1, T))  # u hacia la derecha; d hacia el fondo se mide con -n
        f = Frente((u0, 0), (u1, 0))  # d = hacia la plaza
        baja = min(suelo(u0, T), suelo(u1, T), suelo(u0, ini), suelo(u1, ini)) - 0.3
        w = u1 - u0
        d_desc = -(T - DESCANSO)
        # Descanso sobre la bodega.
        caja(m, f, 0, w, -0.12, 0.0, -T, d_desc, reg=CANTERA, color=PIEDRA_CLARA, caras="uUdD")
        m.plano(lambda u, d: f(u, 0.0, d), 0, w, -T, d_desc, f.dir(0, 1, 0), CANTERA, PIEDRA_CLARA)
        caja(m, f, 0, w, baja, -0.12, -T + 0.03, d_desc, reg=CANTERA, color=PIEDRA, caras="uUd")
        for k in range(1, n + 2):
            y = -ALTO_PELDANO * k
            a, b = d_desc + HUELLA * (k - 1), d_desc + HUELLA * k
            m.plano(lambda u, yy: f(u, yy, a), 0, w, y, y + ALTO_PELDANO, f.dir(0, 0, 1), CANTERA, tinte(PIEDRA, 0.8))
            m.plano(lambda u, d: f(u, y, d), 0, w, a, b, f.dir(0, 1, 0), CANTERA, PIEDRA_CLARA)
            if not lejos():  # nariz del peldaño
                caja(m, f, 0, w, y + ALTO_PELDANO - 0.045, y + ALTO_PELDANO, a, a + 0.025, reg=CANTERA, color=PIEDRA_CLARA, caras="yDuU")
        # Costado de la escalera, en alfarda escalonada, con el tablero de la bodega.
        g = Frente((lado * (S + ANCHO_ESCALERA), -T), (lado * (S + ANCHO_ESCALERA), T)) if lado > 0 else Frente((lado * (S + ANCHO_ESCALERA), T), (lado * (S + ANCHO_ESCALERA), -T))
        pos = lambda d: d + T if lado > 0 else T - d  # d del foro -> u del costado
        for k in range(1, n + 1):
            z0, z1 = T - DESCANSO - HUELLA * k, T - DESCANSO - HUELLA * (k - 1)
            a, b = sorted((pos(z0), pos(z1)))
            m.plano(lambda u, y: g(u, y, 0), a, b, baja, -ALTO_PELDANO * k, g.dir(0, 0, 1), CANTERA, PIEDRA)
        c = pos(T - DESCANSO / 2)
        y0 = suelo(lado * (S + ANCHO_ESCALERA), T - DESCANSO / 2)
        # Bodega: reja verde de rombos sobre fondo oscuro, enmarcada en cantera.
        alto = -0.28
        caja(m, g, c - 0.62, c + 0.62, y0 - 0.1, alto, 0, 0.05, reg=CANTERA, color=PIEDRA_CLARA, caras="uUYD")
        m.plano(lambda u, y: g(u, y, 0.055), c - 0.48, c + 0.48, y0, alto - 0.12, g.dir(0, 0, 1), "hierro", (0.5, 0.5, 0.5))
        if not lejos():
            for u in np.linspace(c - 0.46, c + 0.46, 9):
                caja(m, g, u - 0.011, u + 0.011, y0 + 0.02, alto - 0.12, 0.06, 0.085, "liso", VERDE_HERRERIA, "uUD")
            for y in np.linspace(y0 + 0.06, alto - 0.15, 5):
                caja(m, g, c - 0.48, c + 0.48, y - 0.013, y + 0.013, 0.06, 0.095, "liso", VERDE_HERRERIA, "yYD")
            caja(m, g, c + 0.36, c + 0.44, (y0 + alto) / 2 - 0.1, (y0 + alto) / 2 + 0.02, 0.06, 0.13, "aluminio")
        # Barandal: tramo inclinado, descanso y remate contra la columna del fondo.
        x = -lado * (S + ANCHO_ESCALERA - 0.07)
        pie_y, pie_z = -ALTO_PELDANO * n, T - DESCANSO - HUELLA * (n - 0.5)
        pts = [(x, pie_y, pie_z), (x, 0, T - DESCANSO + 0.1), (x, 0, T - 0.08), (-lado * (S + 0.1), 0, T - 0.08)]
        barandal(m, pts)
    barandal(m, [(-(COLUMNA_U - 0.35), 0.06, T - 0.14), (COLUMNA_U - 0.35, 0.06, T - 0.14)])


def barandal(m, pts, alto=0.95, paso=0.16):
    """Herrería negra: pasamanos, larguero inferior, postes en los quiebres y barrotes."""
    sube = lambda p, h: (p[0], p[1] + h, p[2])
    P.tubo(m, [sube(p, alto) for p in pts], 0.026, 4 if lejos() else 6, "hierro", tapas=True)
    P.tubo(m, [sube(p, 0.12) for p in pts], 0.014, 4, "hierro")
    for p in pts:
        P.tubo(m, [sube(p, -0.06), sube(p, alto)], 0.024, 4, "hierro")
    if lejos():
        return
    P.tubo(m, [sube(p, alto - 0.13) for p in pts], 0.012, 4, "hierro")
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / paso))
        for k in range(1, n):
            q = tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))
            P.tubo(m, [sube(q, 0.12), sube(q, alto - 0.13)], 0.0085, 3, "hierro")


def voluta(m, f, u, y, d):
    """Ménsula en S bajo la cornisa, en las esquinas del friso."""
    n = 5 if lejos() else 12
    linea = []
    for k in range(n + 1):
        a = k / n
        linea.append((y - 0.02 - 0.68 * a, d + 0.3 - 0.15 * float(C.suave(0.2, 0.85, a)) - 0.12 * max(0.0, 1 - a / 0.12) ** 2 - 0.1 * max(0.0, (a - 0.9) / 0.1) ** 2))
    for (y0, d0), (y1, d1) in zip(linea, linea[1:]):
        m.cara([f(u - 0.15, y1, d1), f(u + 0.15, y1, d1), f(u + 0.15, y0, d0), f(u - 0.15, y0, d0)], f.dir(0, d1 - d0, y0 - y1), CANTERA, PIEDRA_CLARA)
        for s in (-1, 1):
            m.cara([f(u + s * 0.15, y1, d - 0.02), f(u + s * 0.15, y1, d1), f(u + s * 0.15, y0, d0), f(u + s * 0.15, y0, d - 0.02)], f.dir(s, 0, 0), CANTERA, tinte(PIEDRA, 0.85))
    if lejos():
        return
    for yy, dd, r in ((y - 0.15, d + 0.19, 0.1), (y - 0.6, d + 0.075, 0.07)):  # ojos de la voluta
        for s in (-1, 1):
            for r1, h in ((r, 0.03), (r * 0.5, 0.06)):
                aro = [(r1 * math.cos(2 * math.pi * k / 12), r1 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
                m.cara([f(u + s * (0.15 + h), yy + b, dd + a) for a, b in aro], f.dir(s, 0, 0), CANTERA, PIEDRA_CLARA)
                for p, q in zip(aro, aro[1:] + aro[:1]):
                    m.cara([f(u + s * 0.15, yy + p[1], dd + p[0]), f(u + s * 0.15, yy + q[1], dd + q[0]), f(u + s * (0.15 + h), yy + q[1], dd + q[0]), f(u + s * (0.15 + h), yy + p[1], dd + p[0])],
                           f.dir(0, p[1] + q[1], p[0] + q[0]), CANTERA, PIEDRA)


def entablamento(m):
    s, t = S - 0.1, T - 0.1
    g = 0.62  # grueso de la viga
    y1, y2, y3 = VIGA + 0.5, VIGA + 1.0, CORONA
    interior = cuatro(s - g, t - g)
    for i, f in enumerate(cuatro(s, t)):
        L = f.largo
        # Arquitrabe liso y friso labrado, cuyo dibujo corre por la v de la región.
        m.plano(lambda u, y: f(u, y, 0), 0, L, VIGA, y2, f.dir(0, 0, 1), CANTERA, PIEDRA)
        n = round((L - 0.5) / 2.0 * 1.06) * 2
        for k in range(n):
            a, b = 0.25 + (L - 0.5) * k / n, 0.25 + (L - 0.5) * (k + 1) / n
            v = 0.5 * (k % 2)
            m.cara([f(a, y1, 0.02), f(b, y1, 0.02), f(b, y2, 0.02), f(a, y2, 0.02)], f.dir(0, 0, 1), "friso", BLANCO, [(1, v), (1, v + 0.5), (0, v + 0.5), (0, v)])
        for a, b in ((0, 0.25), (L - 0.25, L)):
            caja(m, f, a, b, y1, y2, 0, 0.03, reg=CANTERA, color=PIEDRA, caras="uUD")
        h = interior[i]
        m.plano(lambda u, y: h(u, y, 0), 0, h.largo, VIGA, y1 + 0.2, h.dir(0, 0, -1), CANTERA, tinte(PIEDRA, 0.8))
        m.plano(lambda u, d: f(u, VIGA, d), 0, L, -g, 0, f.dir(0, -1, 0), CANTERA, tinte(PIEDRA, 0.8))
        for u in (0.17, L - 0.17):
            voluta(m, f, u, y2 + 0.03, 0.02)
        # Cartelas curvas donde la viga recibe a la columna.
        r, c = 0.5, COLUMNA_U if i % 2 == 0 else COLUMNA_D
        for lado in (-1, 1):
            x = L / 2 + lado * (c - 0.36)
            k = 4 if lejos() else 8
            arco = [(x - lado * r * (1 - math.sin(math.pi / 2 * q / k)), VIGA - r * (1 - math.cos(math.pi / 2 * q / k))) for q in range(k + 1)]
            for (ua, ya), (ub, yb) in zip(arco, arco[1:]):
                m.cara([f(ua, ya, -0.08), f(ub, yb, -0.08), f(ub, yb, -g + 0.1), f(ua, ya, -g + 0.1)], f.dir(-lado * (ya - yb + 0.01), -abs(ub - ua) - 0.001, 0), CANTERA, tinte(PIEDRA, 0.85))
                for d, e in ((-0.08, 1), (-g + 0.1, -1)):
                    m.cara([f(ua, ya, d), f(ub, yb, d), f(ub, VIGA, d), f(ua, VIGA, d)], f.dir(0, 0, e), CANTERA, PIEDRA)
    cornisa = [(0.0, -0.06), (0.05, -0.04), (0.05, 0.03), (0.12, 0.07), (0.15, 0.13), (0.15, 0.17), (0.3, 0.24), (0.36, 0.3), (0.36, 0.36), (0.42, 0.42), (0.42, 0.47), (0.3, 0.5)]
    P.moldura(m, anillo(s, t), y2, cornisa[::3] + cornisa[-1:] if lejos() else cornisa, CANTERA, PIEDRA_CLARA)
    m.plano(lambda x, z: (x, CORONA, z), -s - 0.3, s + 0.3, -t - 0.3, t + 0.3, (0, 1, 0), "azotea")
    # Plafón blanco, un poco más bajo hacia el fondo.
    a, b = s - g, t - g
    y = lambda z: VIGA + 0.42 - 0.16 * (z + b) / (2 * b)
    for i in range(3):
        for j in range(2):
            x0, x1, z0, z1 = -a + 2 * a * i / 3, -a + 2 * a * (i + 1) / 3, -b + b * j, -b + b * (j + 1)
            m.cara([(x0, y(z0), z0), (x1, y(z0), z0), (x1, y(z1), z1), (x0, y(z1), z1)], (0, -1, 0), "estuco", (0.97, 0.95, 0.9))


def reflectores(m):
    if lejos():
        return
    for i, f in enumerate(cuatro(S - 0.85, T - 0.85)):
        for u in ((0.25, 0.5, 0.75) if i == 0 else (0.5,) if i == 2 else (0.35, 0.72)):
            x = f.largo * u
            caja(m, f, x - 0.012, x + 0.012, VIGA + 0.06, VIGA + 0.4, -0.02, 0.0, "hierro")
            caja(m, f, x - 0.14, x + 0.14, VIGA - 0.08, VIGA + 0.1, -0.2, 0.0, "hierro", (3, 3, 2.8), "uUyYdD")
            m.cara([f(x - 0.12, VIGA - 0.06, -0.205), f(x + 0.12, VIGA - 0.06, -0.205), f(x + 0.12, VIGA + 0.08, -0.205), f(x - 0.12, VIGA + 0.08, -0.205)], f.dir(0, -0.2, -1), "vidrio", (3, 3, 3))
    f = Frente((-S, -T + 0.95), (S, -T + 0.95))
    for u in (1.9, 2 * S - 1.9):  # lámparas de tubo apagadas
        caja(m, f, u - 0.6, u + 0.6, VIGA + 0.24, VIGA + 0.32, -0.1, 0.1, "liso", (0.75, 0.72, 0.62), "uUydD")


def mampara(m):
    """Telón rígido de lámina pintada entre las columnas del fondo, en bastidor de tubo."""
    f = Frente((-COLUMNA_U, T - 0.62), (COLUMNA_U, T - 0.62))
    L = f.largo
    a, b, y0, y1 = 0.55, L - 0.55, 0.36, 2.72
    paso = 0.26 if not lejos() else 5
    n = max(1, round((y1 - y0) / paso))
    for d, s in ((0.02, 1), (-0.02, -1)):
        m.plano(lambda u, y: f(u, y, d), a, b, y0, y1, f.dir(0, 0, s), "estuco", (0.6, 0.6, 0.58))
    for k in range(n):  # lámina acanalada: cada tabla asoma un poco
        p, q = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        for d, s in ((0.03, 1), (-0.03, -1)):
            m.plano(lambda u, y: f(u, y, d + s * 0.012 * (1 - (y - p) / (q - p))), a, b, p, q, f.dir(0, 0, s), "estuco", (0.97, 0.97, 0.95) if s > 0 else (0.7, 0.7, 0.68))
    for p, q, color in ((y0 - 0.05, y0, None), (y1, y1 + 0.05, None)):
        for k, c in enumerate(((0.05, 0.3, 0.14), (0.9, 0.9, 0.88), (0.55, 0.05, 0.06))):
            caja(m, f, a + (b - a) * k / 3, a + (b - a) * (k + 1) / 3, p, q, -0.04, 0.05, "liso", c, "uUyYdD")
    for u in np.linspace(a + 0.02, b - 0.02, 2 if lejos() else 8):
        caja(m, f, u - 0.025, u + 0.025, 0.06, VIGA + 0.3, -0.1, -0.045, "liso", (0.8, 0.8, 0.78), "uUdD")
    letras(m, f, "H. AYUNTAMIENTO DE SANTA MÓNICA", L / 2 + 0.2, y1 - 0.32, 0.24, 0.05, (0.13, 0.13, 0.15), "Georgia.ttf", ancho=5.6, siempre=True)
    letras(m, f, "TEATRO DEL PUEBLO", L / 2 + 0.2, y1 - 0.7, 0.16, 0.05, (0.35, 0.1, 0.1), "Georgia.ttf", ancho=2.9)
    if not lejos():  # escudo inventado
        u, y = a + 0.55, y1 - 0.36
        for r, c, d in ((1.0, (0.35, 0.12, 0.12), 0.048), (0.84, (0.85, 0.72, 0.35), 0.051), (0.6, (0.16, 0.3, 0.45), 0.054)):
            e = [(-0.2, 0.22), (0.2, 0.22), (0.2, -0.05), (0.12, -0.2), (0, -0.28), (-0.12, -0.2), (-0.2, -0.05)]
            m.cara([f(u + p * r, y + q * r, d) for p, q in e], f.dir(0, 0, 1), "liso", c, [(0.4, 0.4)] * len(e))


def elipsoide(m, c, r, n=10, color=BLANCO, reg="cantera", giro=None, hasta=1.0):
    """Bulto redondeado; `giro` = matriz 3x3."""
    if lejos():
        n = 6
    c, r = np.array(c, float), np.array(r, float)
    R_ = np.eye(3) if giro is None else giro
    k2 = max(3, n // 2)
    p = lambda i, j: (math.sin(math.pi * i / k2) * math.cos(2 * math.pi * j / n), -math.cos(math.pi * i / k2), math.sin(math.pi * i / k2) * math.sin(2 * math.pi * j / n))
    for i in range(k2):
        for j in range(n):
            q = [np.array(p(*x)) for x in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            if i == 0:
                q = [q[0], q[2], q[3]]
            elif i == k2 - 1:
                q = q[:3]
            m.cara([c + R_ @ (v * r) for v in q], R_ @ (np.mean(q, 0) / r), reg, color)


def rot(eje, a):
    x, y, z = np.array(eje, float) / np.linalg.norm(eje)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def aguila(m):
    """Águila de cantera rosa con las alas abiertas, sobre su peana con rótulo."""
    f = Frente((-1.2, -T - 0.1), (1.2, -T - 0.1))
    rosa = (1.0, 0.86, 0.78)
    y = CORONA - 0.02
    caja(m, f, 0.35, 2.05, y, y + 0.12, -0.75, 0.12, reg=CANTERA, color=PIEDRA_CLARA, caras="uUYdD")
    caja(m, f, 0.47, 1.93, y + 0.12, y + 0.36, -0.68, 0.04, reg=CANTERA, color=PIEDRA, caras="uUYdD")
    letras(m, f, "H. AYUNTAMIENTO", 1.2, y + 0.24, 0.13, 0.045, (0.3, 0.25, 0.22), "Georgia.ttf", ancho=1.2)
    o = np.array((0, y + 0.36, -T + 0.22))
    al = random.Random(9)
    for k in range(4 if lejos() else 9):  # nopal y peñas
        a = al.uniform(-0.6, 0.6)
        elipsoide(m, o + (a, 0.06, al.uniform(-0.22, 0.2)), (al.uniform(0.12, 0.2), al.uniform(0.1, 0.2), al.uniform(0.1, 0.18)), 7, tinte(rosa, 0.85))
    inc = rot((1, 0, 0), -0.22)  # el cuerpo se echa hacia delante
    elipsoide(m, o + (0, 0.55, 0.02), (0.24, 0.42, 0.22), 10, rosa, giro=inc)
    elipsoide(m, o + (0, 0.95, -0.1), (0.15, 0.2, 0.15), 8, rosa, giro=inc)
    for s in (-1, 1):  # muslos
        elipsoide(m, o + (s * 0.15, 0.27, -0.06), (0.11, 0.22, 0.12), 7, tinte(rosa, 0.95))
    # Cabeza de perfil y pico curvo.
    elipsoide(m, o + (0.03, 1.17, -0.16), (0.125, 0.12, 0.12), 8, rosa)
    P.tubo(m, [o + (0.1, 1.18, -0.18), o + (0.22, 1.16, -0.2), o + (0.27, 1.07, -0.21)], [0.06, 0.04, 0.008], 5, "cantera", tinte(rosa, 0.9))
    # Cola en abanico.
    for k in range(-2, 3):
        b = o + (0.0, 0.3, 0.12)
        p = b + (0.11 * k, -0.28, 0.12)
        P.tubo(m, [b, p], [0.05, 0.06], 4, "cantera", tinte(rosa, 0.85))
    # Alas: brazo y tres filas de plumas que se abren hacia arriba y afuera.
    for s in (-1, 1):
        hombro, codo, mano = o + (s * 0.17, 0.82, 0.02), o + (s * 0.42, 1.12, 0.06), o + (s * 0.6, 1.36, 0.04)
        P.tubo(m, [hombro, codo, mano], [0.1, 0.085, 0.04], 6, "cantera", rosa, tapas=True)
        filas = ((11, 0.62, 0.0), (9, 0.4, -0.035), (7, 0.22, -0.065)) if not lejos() else ((6, 0.6, 0.0),)
        for n, largo, z in filas:
            for k in range(n):
                t = k / (n - 1)
                b = hombro + (codo - hombro) * min(1, t * 2) + (mano - codo) * max(0, t * 2 - 1)
                a = -1.35 + 1.15 * t ** 1.3  # de casi vertical hacia abajo a casi horizontal
                d = np.array((s * math.cos(a), math.sin(a), 0.1))
                L = largo * (0.7 + 0.45 * t)
                ancho = np.array((s * math.sin(-a), math.cos(a), 0)) * (0.058 if n > 8 else 0.075) * (1.8 if lejos() else 1)
                p = b + (0, 0, z)
                pts = [p - ancho * 0.7, p + d * L * 0.75 - ancho, p + d * L, p + d * L * 0.75 + ancho, p + ancho * 0.7]
                filo = p + d * L * 0.55 + (0, 0, -0.03)
                for q0, q1 in zip(pts, pts[1:]):
                    m.doble([filo, q0, q1], (0, 0, -1), "cantera", tinte(rosa, 0.8 + 0.06 * (k % 3)))


def foro():
    m = Malla(ao_foro)
    zocalo(m)
    for lado in (-1, 1):
        for d in (-1, 1):
            columna_foro(m, lado * COLUMNA_U, d * COLUMNA_D)
    # Tarima pulida.
    f = Frente((-S, 0), (S, 0))
    m.plano(lambda u, d: f(u, 0.062, d), 0.42, 2 * S - 0.42, -T + 0.42, T - 0.42, f.dir(0, 1, 0), "mosaico", (0.66, 0.64, 0.56))
    entablamento(m)
    escaleras(m)
    reflectores(m)
    mampara(m)
    aguila(m)
    return m


def colision_foro():
    m = Malla()
    P.prisma(m, anillo(S + 0.12, T + 0.12), -2.6, 0.06)
    for a in (-1, 1):
        for b in (-1, 1):
            x, z, g = a * COLUMNA_U, b * COLUMNA_D, 0.33
            P.prisma(m, [[x - g, z - g], [x + g, z - g], [x + g, z + g], [x - g, z + g]], 0, VIGA)
    f = Frente((-S, 0), (S, 0))
    caja(m, f, 0, 2 * S, VIGA, CORONA, -T, T, "hierro", caras="uUyYdD")
    g = Frente((-COLUMNA_U, T - 0.62), (COLUMNA_U, T - 0.62))
    caja(m, g, 0.55, g.largo - 0.55, 0, 2.77, -0.1, 0.05, "hierro", caras="uUYdD")
    caja(m, g, 0, g.largo, 0, 1.0, -0.52, -0.44, "hierro", caras="uUYdD")
    for lado in (-1, 1):
        n, ini = escalera(lado)
        u0, u1 = sorted((lado * S, lado * (S + ANCHO_ESCALERA)))
        z = T - DESCANSO
        X = lambda u, y, d: (-u, y, d)
        caja(m, f, u0 + S, u1 + S, -2.6, 0.0, -T, -z, "hierro", caras="uUYdD")
        k = n + 2
        pie = (-ALTO_PELDANO * k, z - HUELLA * k)
        m.cara([X(u0, pie[0], pie[1]), X(u1, pie[0], pie[1]), X(u1, 0, z), X(u0, 0, z)], (0, 1, 0), "hierro")
        for u, s in ((u0, 1), (u1, -1)):
            m.cara([X(u, pie[0], pie[1]), X(u, 0, z), X(u, -2.6, z), X(u, -2.6, pie[1])], (s, 0, 0), "hierro")
        # Barandales: muro delgado por fuera de la escalera y al fondo del descanso.
        b0, b1 = lado * (S + ANCHO_ESCALERA - 0.1), lado * (S + ANCHO_ESCALERA - 0.02)
        y_pie, z_pie = -ALTO_PELDANO * n, z - HUELLA * (n - 0.5)
        for u, s in ((b0, lado), (b1, -lado)):
            m.cara([X(u, y_pie - 0.3, z_pie), X(u, -0.3, z), X(u, 1.0, z), X(u, y_pie + 1.0, z_pie)], (s, 0, 0), "hierro")
            m.cara([X(u, -0.3, z), X(u, -0.3, T), X(u, 1.0, T), X(u, 1.0, z)], (s, 0, 0), "hierro")
        m.cara([X(b0, y_pie + 1, z_pie), X(b1, y_pie + 1, z_pie), X(b1, 1, z), X(b0, 1, z)], (0, 1, 0), "hierro")
        m.cara([X(b0, 1, z), X(b1, 1, z), X(b1, 1, T), X(b0, 1, T)], (0, 1, 0), "hierro")
        m.cara([X(b0, y_pie - 0.3, z_pie), X(b1, y_pie - 0.3, z_pie), X(b1, y_pie + 1, z_pie), X(b0, y_pie + 1, z_pie)], (0, 0, -1), "hierro")
        caja(m, f, min(u0, u1) + S, max(u0, u1) + S, 0, 1.0, -T, -T + 0.12, "hierro", caras="uUYdD")
    return m


# ==================================================================== escuela
E = D["escuela"]
ANCHO = E["ancho"]
PLANTA = [tuple(q) for q in E["planta"]]
FR = Frente((0, 0), (ANCHO, 0))
LADO = Frente(*[tuple(q) for q in E["lado"]])
PORTADA_U, AULAS_U = 6.3, 15.4  # donde acaba el cuerpo de cantera y donde acaban las aulas amarillas
MURO_PIEDRA, TECHO = 3.9, 6.9
ZOCALO_LADO = 0.75


def piso_lado(s):
    y = E["piso_lado"]
    return float(np.interp(s, np.linspace(0, LADO.largo, len(y)), y))


def ao_escuela(p):
    return 0.74 + 0.26 * float(C.suave(-0.1, 0.7, p[1])) if p[2] < 1 else 0.9 + 0.1 * float(C.suave(-1.5, 0.3, p[1]))


def piedra_braza():
    """Muro de mampostería del frente y zócalo del costado: 5 cm delante del paño, con su albardilla en escuela()."""
    m = C.MallaRepetida("mamposteria", ao_escuela)
    m.plano(lambda u, y: FR(u, y, 0.3), PORTADA_U, ANCHO + 0.3, -0.3, MURO_PIEDRA, FR.dir(0, 0, 1), "")
    m.plano(lambda d, y: FR(PORTADA_U, y, d), 0, 0.3, -0.3, MURO_PIEDRA, FR.dir(-1, 0, 0), "")
    m.plano(lambda d, y: LADO(d, y, 0.3), -0.3, 3.2, -2.4, MURO_PIEDRA, LADO.dir(0, 0, 1), "")
    m.plano(lambda d, y: LADO(3.2, y, d), 0, 0.3, -2.4, MURO_PIEDRA, LADO.dir(1, 0, 0), "")
    for a, b in ((3.2, PUERTA[0]), (PUERTA[1], LADO.largo)):
        m.plano(lambda s, y: LADO(s, y, 0.12), a, b, -2.4, ZOCALO_LADO, LADO.dir(0, 0, 1), "")
        for u, s in ((a, -1), (b, 1)):
            if u in PUERTA:
                m.plano(lambda d, y: LADO(u, y, d), 0, 0.12, -2.4, ZOCALO_LADO, LADO.dir(s, 0, 0), "")
    return m


PUERTA = (8.2, 10.6)  # zaguán de la escuela en el costado poniente


def salon(m, f, u0, u1, y0, y1, d=0.0, color=AMARILLO):
    """Ventana de aula: hundida, con persianas detrás de cuatro hojas de aluminio."""
    h = (u0, u1, y0, y1)
    fondo = 0.16
    derrame(m, f, h, fondo, "estuco", color, "cantera", ROSA_CLARA, d)
    n = max(1, round((u1 - u0) / 0.95))
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        m.cara([f(a, y0, d - fondo), f(b, y0, d - fondo), f(b, y1, d - fondo), f(a, y1, d - fondo)], f.dir(0, 0, 1), "persiana", (1, 1, 0.97), [(0, 0), (1, 0), (1, (y1 - y0) / 2), (0, (y1 - y0) / 2)])
    if lejos():
        return
    for k in range(n + 1):
        x = min(max(u0 + (u1 - u0) * k / n, u0 + 0.03), u1 - 0.03)
        caja(m, f, x - 0.03, x + 0.03, y0, y1, d - fondo, d - fondo + 0.06, "liso", (0.2, 0.21, 0.22), "uUD")
    for y in (y0 + 0.025, y1 - 0.025, y0 + (y1 - y0) * 0.68):
        caja(m, f, u0, u1, y - 0.025, y + 0.025, d - fondo, d - fondo + 0.06, "liso", (0.2, 0.21, 0.22), "yYD")
    caja(m, f, u0 - 0.06, u1 + 0.06, y0 - 0.09, y0, d - 0.02, d + 0.07, color=ROSA_CLARA)


def escuela():
    m = Malla(ao_escuela)
    # ---- cuerpo de cantera junto al Santuario: puerta, reja enrollable y balaustrada
    f = FR
    ALTO = 4.45
    puerta, reja = (1.15, 2.75, 0.0, 2.95), (3.75, 5.45, 0.0, 2.8)
    d = 0.35
    muro(m, f, 0, PORTADA_U, -0.3, ALTO, [puerta, reja], color=ROSA_CLARA, reg="cantera", d=d)
    caja(m, f, PORTADA_U, PORTADA_U, -0.3, ALTO, 0, d, color=ROSA, caras="U")
    for x in (0.0, 3.1, PORTADA_U - 0.42):  # pilastras
        caja(m, f, x, x + 0.42, -0.3, ALTO - 0.4, d, d + 0.1, color=ROSA, caras="uUD")
        if not lejos():
            caja(m, f, x - 0.04, x + 0.46, -0.3, 0.35, d, d + 0.15, color=ROSA, caras="uUYD")
            caja(m, f, x - 0.04, x + 0.46, ALTO - 0.55, ALTO - 0.4, d, d + 0.15, color=ROSA_CLARA, caras="uUyYD")
    g = Frente(f.a + f.n * d, f.b + f.n * d)
    portada(m, g, puerta, jamba=0.26, sale=0.09, dintel=0.4, color=ROSA)
    derrame(m, g, puerta, 0.3, "cantera", ROSA)
    m.cara([g(puerta[0], 0, -0.3), g(puerta[1], 0, -0.3), g(puerta[1], puerta[3], -0.3), g(puerta[0], puerta[3], -0.3)], g.dir(0, 0, 1), "tablas", (0.3, 0.17, 0.11), [(0, 0), (1, 0), (1, 1), (0, 1)])
    if not lejos():
        c = (puerta[0] + puerta[1]) / 2
        caja(m, g, c - 0.02, c + 0.02, 0, puerta[3], -0.3, -0.265, "tablas", (0.22, 0.12, 0.08), "uUD")
        for s in (-0.12, 0.12):
            P.torno(m, [(0.05, -0.02), (0.06, 0.02), (0.02, 0.05)], 8, "hierro", (2, 2, 1.6), c=g(c + s, 1.15, -0.27))
    derrame(m, g, reja, 0.22, "cantera", ROSA)
    C.cortina(m, g, *reja, -0.22, (0.95, 0.88, 0.72))
    perfil(m, g, -0.0, PORTADA_U + 0.1, [(0.02 + a, ALTO - 0.36 + b) for a, b in CORNISA], color=ROSA_CLARA)
    linea = [(-x, z) for x, z in ((0.15, -0.12), (PORTADA_U - 0.12, -0.12), (PORTADA_U - 0.12, 3.6))]
    P.balaustrada(m, linea, ALTO, alto=0.9, paso=0.36, cada=3.0, con_urnas=False, color=ROSA_CLARA)
    for tri in (((0, 0), (PORTADA_U, 0), (PORTADA_U, 3.8)), ((0, 0), (PORTADA_U, 3.8), (0, 3.8))):
        P.partir(m, [(-u, ALTO, z - 0.35 * (z == 0)) for u, z in tri], "azotea", 3.4, 8)
    b = Frente((0, 3.8), (PORTADA_U, 3.8))  # el segundo piso queda remetido
    h = (2.0, 4.4, ALTO + 0.9, ALTO + 2.0)
    muro(m, b, 0, PORTADA_U, ALTO, TECHO, [h], color=(0.97, 0.96, 0.93))
    salon(m, b, *h, color=(0.97, 0.96, 0.93))

    # ---- aulas sobre el muro de piedra
    caja(m, f, PORTADA_U - 0.02, ANCHO + 0.34, MURO_PIEDRA, MURO_PIEDRA + 0.1, -0.1, 0.36, color=ROSA_CLARA)
    y0, y1 = MURO_PIEDRA + 0.55, MURO_PIEDRA + 2.05
    ventanas = [(PORTADA_U + 0.55 + 2.95 * k, PORTADA_U + 0.55 + 2.95 * k + 2.45, y0, y1) for k in range(3)]
    muro(m, f, PORTADA_U, AULAS_U, MURO_PIEDRA + 0.1, TECHO, ventanas, color=AMARILLO)
    m.plano(lambda d_, y: f(PORTADA_U, y, -d_), 0, 3.8, ALTO, TECHO, f.dir(-1, 0, 0), "estuco", AMARILLO)
    for h in ventanas:
        salon(m, f, *h)
    for k in range(4):  # pilastras entre aulas
        x = PORTADA_U + 0.05 + 2.95 * k
        caja(m, f, x, x + 0.22, MURO_PIEDRA + 0.1, TECHO - 0.2, 0, 0.07, "estuco", tinte(AMARILLO, 0.94), "uUD")
    # Volumen ciego de cantera aparejada, con el tono algo más rosado.
    n = 1 if lejos() else 5
    if n > 1:  # fondo de las juntas, de una pieza
        for g_, a, c in ((f, AULAS_U, ANCHO + 0.128), (LADO, -0.128, 3.2)):
            m.plano(lambda u, y: g_(u, y, 0.128), a, c, MURO_PIEDRA + 0.1, TECHO + 0.35, g_.dir(0, 0, 1), "cantera", (0.55, 0.52, 0.5))
    for k in range(n):
        a, c = MURO_PIEDRA + 0.1 + (TECHO + 0.35 - MURO_PIEDRA - 0.1) * k / n, MURO_PIEDRA + 0.1 + (TECHO + 0.35 - MURO_PIEDRA - 0.1) * (k + 1) / n
        m.plano(lambda u, y: f(u, y, 0.14), AULAS_U, ANCHO + 0.14, a, c - 0.012, f.dir(0, 0, 1), "cantera", tinte((0.92, 0.9, 0.9), 1 - 0.05 * (k % 2)), (0.7 * k, 0))
        m.plano(lambda u, y: LADO(u, y, 0.14), -0.14, 3.2, a, c - 0.012, LADO.dir(0, 0, 1), "cantera", tinte((0.92, 0.9, 0.9), 1 - 0.05 * (k % 2)))
    caja(m, f, AULAS_U, AULAS_U, MURO_PIEDRA + 0.1, TECHO + 0.35, 0, 0.14, color=ROSA, caras="u")
    caja(m, f, AULAS_U - 0.05, ANCHO + 0.2, TECHO + 0.35, TECHO + 0.45, -0.3, 0.22, color=ROSA_CLARA)
    caja(m, f, PORTADA_U - 0.3, AULAS_U, TECHO - 0.18, TECHO + 0.02, -0.2, 0.5, "concreto", (1, 0.95, 0.86))  # alero
    if not lejos():
        lamina(m, f, PORTADA_U + 0.75, PORTADA_U + 1.55, 2.0, 2.5, 0.33, "liso", (0.75, 0.8, 0.84))
        for k, t in enumerate(("ESCUELA", "PRIMARIA")):
            letras(m, f, t, PORTADA_U + 1.15, 2.36 - 0.2 * k, 0.1, 0.336, (0.06, 0.15, 0.35), ancho=0.58)
        for u in (AULAS_U + 1.8, AULAS_U + 5.6):  # gárgolas de la azotea
            caja(m, f, u - 0.09, u + 0.09, TECHO - 0.1, TECHO + 0.06, 0.1, 0.5, color=ROSA)

    # ---- costado poniente
    g, L = LADO, LADO.largo
    caja(m, g, -0.3, 3.24, MURO_PIEDRA, MURO_PIEDRA + 0.1, -0.1, 0.36, color=ROSA_CLARA)
    caja(m, g, 3.2, PUERTA[0] - 0.3, ZOCALO_LADO, ZOCALO_LADO + 0.08, -0.05, 0.16, color=ROSA_CLARA, caras="uUYD")
    caja(m, g, PUERTA[1] + 0.3, L, ZOCALO_LADO, ZOCALO_LADO + 0.08, -0.05, 0.16, color=ROSA_CLARA, caras="uUYD")
    yp = piso_lado(sum(PUERTA) / 2) + 0.02
    z = (*PUERTA, yp, yp + 2.9)
    huecos, aulas = [z], []
    paso = 3.9
    s = 3.75
    while s + 2.9 < L:
        for a, b_ in ((1.55, 2.75), (4.35, 5.75)):
            if not (b_ < 3 and s < PUERTA[1] + 0.5 and s + 2.9 > PUERTA[0] - 0.5):
                aulas.append((s, s + 2.9, a, b_))
        s += paso
    muro(m, g, 3.2, L, ZOCALO_LADO, 3.45, [h for h in huecos + aulas if h[2] < 3.4], color=AMARILLO)
    muro(m, g, 3.2, L, 3.45, TECHO, [h for h in aulas if h[2] > 3.4], color=AMARILLO)
    for h in aulas:
        salon(m, g, *h)
    s = 3.3
    while s < L:
        if not PUERTA[0] - 0.4 < s < PUERTA[1]:
            caja(m, g, s, s + 0.24, ZOCALO_LADO + 0.08, TECHO - 0.2, 0, 0.09, "estuco", tinte(AMARILLO, 0.94), "uUD")
        s += paso
    caja(m, g, 3.2, L, 3.4, 3.62, 0, 0.12, "concreto", (1, 0.95, 0.86), "uUyYD")
    caja(m, g, 3.2, L, TECHO - 0.18, TECHO + 0.02, -0.2, 0.5, "concreto", (1, 0.95, 0.86), "uUyYD")
    portada(m, g, z, jamba=0.3, sale=0.16, dintel=0.5, color=ROSA)
    derrame(m, g, z, 0.3, "cantera", ROSA)
    m.cara([g(z[0], z[2], -0.3), g(z[1], z[2], -0.3), g(z[1], z[3], -0.3), g(z[0], z[3], -0.3)], g.dir(0, 0, 1), "puerta_metal", (0.35, 0.75, 0.6), [(0, 0), (1, 0), (1, 1), (0, 1)])
    letras(m, g, "ESCUELA PRIMARIA", (z[0] + z[1]) / 2, z[3] + 0.25, 0.16, 0.2, (0.3, 0.2, 0.16), "Georgia.ttf", ancho=1.9)

    # ---- azotea: pretil y tinacos
    q = [(-u, d) for u, d in PLANTA]
    techo = [list(p) for p in q]
    P.tapa(Azotea(m), techo, TECHO, "azotea")
    n = len(q)
    for i in range(n):
        a, c = q[i], q[(i + 1) % n]
        k = P.fuera_de(q, a, c)
        if math.dist(a, c) > 1 and abs(k[1]) < 0.99 and k[0] > 0.9 or (k[1] > 0.5):  # lados que dan al Santuario
            continue
        for e, s in ((0.0, 1), (-0.2, -1)):
            m.pared([(a[0] + k[0] * e, TECHO, a[1] + k[1] * e), (c[0] + k[0] * e, TECHO, c[1] + k[1] * e), (c[0] + k[0] * e, TECHO + 0.4, c[1] + k[1] * e), (a[0] + k[0] * e, TECHO + 0.4, a[1] + k[1] * e)], (s * k[0], 0, s * k[1]), "estuco", AMARILLO)
        m.pared([(a[0], TECHO + 0.4, a[1]), (c[0], TECHO + 0.4, c[1]), (c[0] - k[0] * 0.2, TECHO + 0.4, c[1] - k[1] * 0.2), (a[0] - k[0] * 0.2, TECHO + 0.4, a[1] - k[1] * 0.2)], (0, 1, 0), "cantera", ROSA_CLARA)
    for u, d in ((19.5, 9.0), (21.2, 9.3)):
        caja(m, f, u - 0.6, u + 0.6, TECHO, TECHO + 0.5, -d - 0.6, -d + 0.6, "concreto", caras="uUdD")
        P.torno(m, [(0.55, 0.5), (0.58, 0.6), (0.58, 1.5), (0.45, 1.72), (0.2, 1.8), (0.2, 1.9), (0, 1.92)], 12, "liso", (0.05, 0.05, 0.055), c=(-u, TECHO, d))
    return m


class Azotea:
    """Reparte los triángulos grandes de una tapa en paños del tamaño de la textura."""

    def __init__(self, m):
        self.m = m

    def cara(self, pts, hacia, reg, color=BLANCO, uv=None):
        P.partir(self.m, pts, reg, 4.5, 14, color)


def colision_escuela():
    m = Malla()
    q = [(-u, d) for u, d in PLANTA]
    P.prisma(m, [list(p) for p in q], -2.6, TECHO)
    caja(m, FR, 0, PORTADA_U, -2.0, 4.45, -0.5, 0.36, "hierro")
    caja(m, FR, PORTADA_U, ANCHO + 0.3, -2.6, MURO_PIEDRA + 0.1, -0.5, 0.31, "hierro")
    caja(m, LADO, -0.3, 3.2, -2.6, MURO_PIEDRA + 0.1, -0.5, 0.31, "hierro")
    caja(m, LADO, 3.2, LADO.largo, -2.6, 0.8, -0.3, 0.13, "hierro")
    return m


# ==================================================================== asta, monumento y arbolado
ORIGEN = D["asta"]["p"]


def ir(m, p, yaw=0.0, esc=1.0):
    return m.en(p[0] - ORIGEN[0], p[1] - ORIGEN[1], p[2] - ORIGEN[2], yaw, esc)


def cuadro(m, x, z, a, b, y0, y1, reg, color, perfil_=None):
    q = [[x - a, z - b], [x + a, z - b], [x + a, z + b], [x - a, z + b]]
    P.muros(m, q, y0, y1, reg, color)
    if perfil_:
        P.moldura(m, q, y1, perfil_, "cantera", ROSA_CLARA)
    P.tapa(m, q, y1, "cantera", ROSA_CLARA)


MAST = 15.5
VUELO = [(0.0, -0.1), (0.05, -0.1), (0.07, -0.05), (0.07, 0.02), (0.0, 0.03)]


def asta(m):
    """Base escalonada amarilla con molduras de cantera, mástil blanco, bandera y bolardos con cadena."""
    ir(m, ORIGEN, D["asta"]["yaw"])
    baja = D["asta"]["baja"] - 0.3
    cuadro(m, 0, 0, 2.15, 2.15, baja, 0.06, "cantera", ROSA, None)
    cuadro(m, 0, 0, 1.75, 1.75, 0.0, 0.22, "cantera", ROSA_CLARA, VUELO)
    for a in (-1, 1):
        for b in (-1, 1):
            cuadro(m, a * 1.25, b * 1.25, 0.42, 0.42, 0.22, 1.3, "estuco", MOSTAZA, VUELO)
    cuadro(m, 0, 0, 1.35, 1.35, 0.22, 0.98, "estuco", MOSTAZA, VUELO)
    cuadro(m, 0, 0, 0.62, 0.62, 0.98, 1.5, "estuco", MOSTAZA, VUELO)
    f = Frente((-1, -1.35), (1, -1.35))
    aro = lambda r, n=16: [(1 + r * math.cos(2 * math.pi * k / n), 0.62 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    if not lejos():
        m.cara([f(u, y, 0.03) for u, y in aro(0.26)], f.dir(0, 0, 1), "liso", (0.36, 0.27, 0.13), uv=[(0.4, 0.4)] * 16)
        m.cara([f(u, y, 0.036) for u, y in aro(0.2)], f.dir(0, 0, 1), "liso", (0.2, 0.15, 0.08), uv=[(0.4, 0.4)] * 16)
    blanco = (1.0, 1.0, 0.98)
    P.torno(m, [(0.2, 1.5), (0.2, 1.56), (0.12, 1.62), (0.095, 1.7), (0.085, 6.0), (0.065, 11.0), (0.045, MAST), (0.07, MAST + 0.02), (0.11, MAST + 0.12), (0.07, MAST + 0.22), (0.0, MAST + 0.25)], 10, "liso", blanco, min_n=6)
    if not lejos():
        P.tubo(m, [(0.11, 2.6, 0), (0.06, MAST - 0.1, 0)], 0.006, 3, "liso", (0.6, 0.6, 0.58))
    # La tela la pone Godot (entities/world/flag_cloth.gd, tools/colocar_bandera.gd): ondea con un shader.
    # Bolardos y cadenas.
    r, pts = 2.95, []
    for x, z in ((-r, -r), (0, -r), (r, -r), (r, 0), (r, r), (0, r), (-r, r), (-r, 0)):
        pts.append((x, z))
        P.torno(m, [(0.085, -0.5), (0.085, 0.72), (0.1, 0.74), (0.1, 0.8), (0.06, 0.84), (0, 0.85)], 8, "hierro", c=(x, 0, z), min_n=5)
    if not lejos():
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
            if i == 0:
                continue  # entrada
            P.tubo(m, [(a[0] + (b[0] - a[0]) * t, 0.68 - 0.3 * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 9)], 0.016, 4, "hierro")


def bandera(m):
    """Tela casi en calma: cae en pliegues desde el asta."""
    largo, alto = 3.1, 1.8
    nu, nv = (6, 3) if lejos() else (24, 10)
    y1 = MAST - 0.25

    def punto(s, t):
        # s = a lo largo de la bandera, t = de arriba abajo
        caida = 0.95 * s ** 1.25
        x = 0.08 + largo * (0.52 * s + 0.1 * t * s)
        y = y1 - alto * t * (1 - 0.1 * s) - caida * 1.25
        z = 0.26 * math.sin(s * 9 + t * 2.2) * s ** 0.6 + 0.08 * math.sin(s * 17 + t * 4) * s
        return np.array((x, y, z))
    tonos = ((0.0, 0.3, 0.16), (0.95, 0.95, 0.93), (0.68, 0.03, 0.07))
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
            q = [punto(a, d), punto(b, d), punto(b, c), punto(a, c)]
            n = np.cross(q[1] - q[0], q[3] - q[0])
            m.doble(q, n, "lona", tonos[min(2, int((a + b) / 2 * 3))], [(a, 1 - d), (b, 1 - d), (b, 1 - c), (a, 1 - c)])
    if lejos():
        return
    for r0, r1, c in ((0.0, 0.155, (0.28, 0.17, 0.08)), (0.155, 0.22, (0.16, 0.3, 0.12))):  # escudo
        for k in range(16):
            g0, g1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            e = [(r0, g0), (r1, g0), (r1, g1), (r0, g1)]
            for lado in (1, -1):
                q = []
                for r, g in e:
                    s, t = 0.5 + r * math.cos(g) * 0.56, 0.5 + r * math.sin(g)
                    p, h = punto(s, t), 1e-3
                    n = np.cross(punto(s + h, t) - p, punto(s, t - h) - p)
                    q.append(p + n / np.linalg.norm(n) * 0.012 * lado)
                m.cara(q, n * lado, "lona", c, [(0.5, 0.5)] * 4)


def monumento(m):
    """Columna conmemorativa de cantera verdosa sobre pedestal, con rodete de piedra y verja."""
    ir(m, D["monumento"]["p"], D["monumento"]["yaw"])
    verde = (0.62, 0.86, 0.82)
    P.torno(m, [(1.75, -0.5), (1.75, 0.5), (1.85, 0.52), (1.85, 0.62), (1.45, 0.62), (1.45, 0.45), (0, 0.45)], 20, "cantera", (0.8, 0.8, 0.78), min_n=10)
    y = 0.45
    for a, h, per in ((1.0, 0.28, VUELO), (0.82, 0.22, VUELO), (0.66, 0.2, None)):
        cuadro(m, 0, 0, a, a, y, y + h, "cantera", verde, per)
        y += h
    cuadro(m, 0, 0, 0.52, 0.52, y, y + 1.25, "cantera", verde, [(0, -0.22), (0.06, -0.18), (0.06, -0.1), (0.16, -0.02), (0.16, 0.06), (0, 0.1)])
    if not lejos():
        for f in (Frente((-0.52, -0.52), (0.52, -0.52)), Frente((0.52, 0.52), (-0.52, 0.52))):
            caja(m, f, 0.14, 0.9, y + 0.16, y + 0.94, 0, 0.02, color=tinte(verde, 1.25))
            for k in range(6):
                w = (0.52, 0.6, 0.44, 0.58, 0.5, 0.3)[k]
                caja(m, f, 0.52 - w / 2, 0.52 + w / 2, y + 0.8 - 0.11 * k, y + 0.83 - 0.11 * k, 0.02, 0.026, "cantera", (0.28, 0.33, 0.32), "D")
    y += 1.33
    cuadro(m, 0, 0, 0.42, 0.42, y, y + 0.22, "cantera", verde, VUELO)
    y += 0.22
    # Fuste cuadrado que se adelgaza, con anillos.
    h, a0, a1 = 3.1, 0.34, 0.25
    cortes = [0, 0.32, 0.36, 0.7, 0.74, 1.0]
    for t0, t1 in zip(cortes, cortes[1:]):
        anillo_ = t1 - t0 < 0.1
        w0, w1 = (a0 + (a1 - a0) * t + (0.05 if anillo_ else 0) for t in (t0, t1))
        for i in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            p, q = c[i], c[(i + 1) % 4]
            n = P.fuera_de([list(k) for k in c], p, q)
            m.pared([(p[0] * w0, y + h * t0, p[1] * w0), (q[0] * w0, y + h * t0, q[1] * w0), (q[0] * w1, y + h * t1, q[1] * w1), (p[0] * w1, y + h * t1, p[1] * w1)], (n[0], 0.05, n[1]), "cantera", verde)
        if anillo_:
            P.tapa(m, anillo(w1, w1), y + h * t1, "cantera", verde)
            P.tapa(m, anillo(w0, w0), y + h * t0, "cantera", verde, False)
    y += h
    cuadro(m, 0, 0, 0.3, 0.3, y, y + 0.12, "cantera", verde, [(0, -0.1), (0.1, 0.0), (0.1, 0.1), (0, 0.14)])
    P.urna(m, 0, y + 0.2, 0, 1.0, verde, 10)
    if not lejos():  # verja
        R0 = 2.15
        for k in range(48):
            a = 2 * math.pi * k / 48
            x, z = R0 * math.cos(a), R0 * math.sin(a)
            gordo = k % 8 == 0
            P.tubo(m, [(x, -0.3, z), (x, 0.82 if gordo else 0.72, z)], 0.022 if gordo else 0.009, 4 if gordo else 3, "hierro", tapas=gordo)
        for h in (0.15, 0.66):
            P.tubo(m, [(R0 * math.cos(2 * math.pi * k / 24), h, R0 * math.sin(2 * math.pi * k / 24)) for k in range(25)], 0.014, 4, "hierro")


def palma(m):
    """Palma de abanico joven en su arriate redondo, al final de la escalinata."""
    ir(m, D["palma"]["p"], D["palma"]["yaw"])
    P.torno(m, [(1.35, -2.5), (1.35, 0.32), (1.42, 0.34), (1.42, 0.44), (1.1, 0.44), (1.1, 0.3), (0, 0.34)], 18, "cantera", (0.95, 0.85, 0.82), min_n=9)
    al = random.Random(4)
    P.tubo(m, [(0, 0.2, 0), (0.0, 0.6, 0), (0.03, 1.3, 0), (0.06, 2.1, 0.02), (0.06, 2.5, 0.02)], [0.5, 0.42, 0.36, 0.34, 0.2], 6 if lejos() else 12, "corteza", (0.9, 0.72, 0.5))
    if not lejos():  # bases de las hojas viejas
        for k in range(46):
            a, y = 2.39996 * k, 0.7 + 1.6 * k / 46
            d = np.array((math.cos(a), 0, math.sin(a)))
            r = 0.36
            P.tubo(m, [d * r + (0.03, y, 0), d * (r + 0.1) + (0.03, y + 0.17, 0)], [0.05, 0.02], 4, "corteza", (0.62, 0.48, 0.33))
    c = np.array((0.06, 2.4, 0.02))
    hojas = 14 if lejos() else 30
    for h in range(hojas):
        a = 2.39996 * h
        t = h / hojas
        alza = 1.25 - 1.95 * t ** 0.85
        d = np.array((math.cos(a) * math.cos(alza), math.sin(alza), math.sin(a) * math.cos(alza)))
        L = al.uniform(1.0, 1.35)
        base = c + d * L - (0, 0.18 * math.cos(alza), 0)
        seca = t > 0.9
        color = (0.42, 0.34, 0.18) if seca else tuple(np.array((0.17, 0.27, 0.09)) * al.uniform(0.8, 1.3))
        if not lejos():
            P.tubo(m, [c, c + d * L * 0.5 + (0, 0.04, 0), base], [0.03, 0.022, 0.014], 3, "liso", tinte(color, 1.2))
        lado = np.cross(d, (0, 1, 0))
        lado /= np.linalg.norm(lado) + 1e-9
        alto = np.cross(lado, d)
        n = 7 if lejos() else 15
        R_ = al.uniform(0.95, 1.2)
        for k in range(n):
            g = (k / (n - 1) - 0.5) * 3.7
            e = d * math.cos(g) + lado * math.sin(g)
            per = (-d * math.sin(g) + lado * math.cos(g)) * R_ * 0.085 * (15 / n)
            medio = base + e * R_ * 0.6 + alto * 0.05 * math.cos(g)
            punta = base + e * R_ * al.uniform(0.92, 1.05) - np.array((0, 0.28, 0))
            luz = 0.8 + 0.4 * (k % 2)
            m.doble([base, medio - per, punta, medio + per], alto, "liso", tinte(color, luz), [(0.5, 0), (0.3, 0.5), (0.5, 1), (0.7, 0.5)])


def arbolado():
    m = Malla()
    for i, (x, y, z, k) in enumerate(D["arboles"]):
        # Alcorque al ras y tronco encalado.
        ir(m, (x, y, z), 1.3 * i)
        P.torno(m, [(0.62, 0.012), (0.6, 0.05), (0.48, 0.05), (0.46, 0.015), (0.0, 0.02)], 14, "cantera", (0.5, 0.45, 0.42), min_n=8)
        ir(m, (x, y, z), 1.9 * i, k)
        Q.tabachin(m, 61 + i)
    for i, p in enumerate(D["cubos"]):
        ir(m, p, D["foro"]["yaw"])
        for s in (-0.12, 0.12):
            Q.tronco_encalado(m, (s, -0.3, 0), [(s * 1.3, 0.5, 0.03), (s * 2.5, 1.2, 0)], 0.07)
        P.copa(m, (0, 2.05, 0), (0.95, 1.2, 0.95), 2 if lejos() else 3, 71 + i, caja_=0.95, relieve=0.05, matas=90, talla=0.2)
    return m


def mobiliario():
    m = Malla()
    asta(m)
    monumento(m)
    palma(m)
    return m


def colision_mobiliario():
    m = Malla()
    ir(m, ORIGEN, D["asta"]["yaw"])
    baja = D["asta"]["baja"] - 0.4
    # Faldón tendido: la plataforma se sube andando.
    a, b = anillo(2.8, 2.8), anillo(2.1, 2.1)
    for i in range(4):
        j = (i + 1) % 4
        n = P.fuera_de(b, b[i], b[j])
        m.cara([(a[i][0], baja + 0.2, a[i][1]), (a[j][0], baja + 0.2, a[j][1]), (b[j][0], 0.06, b[j][1]), (b[i][0], 0.06, b[i][1])], (n[0], 1, n[1]), "hierro")
    P.tapa(m, b, 0.06, "hierro")
    P.prisma(m, anillo(1.78, 1.78), -0.2, 1.3)
    P.prisma(m, anillo(0.66, 0.66), 1.2, 3.5)
    r = 2.95
    for x, z in ((-r, -r), (0, -r), (r, -r), (r, 0), (r, r), (0, r), (-r, r), (-r, 0)):
        P.prisma(m, [[x - 0.1, z - 0.1], [x + 0.1, z - 0.1], [x + 0.1, z + 0.1], [x - 0.1, z + 0.1]], -0.6, 0.85)
    ocho = lambda R_: [[R_ * math.cos(math.pi * (k + 0.5) / 4), R_ * math.sin(math.pi * (k + 0.5) / 4)] for k in range(8)]
    ir(m, D["monumento"]["p"], 0)
    P.prisma(m, ocho(2.25), -0.5, 0.85)
    P.prisma(m, anillo(1.0, 1.0), 0.8, 5.5)
    ir(m, D["palma"]["p"], 0)
    P.prisma(m, ocho(1.46), -2.5, 0.44)
    P.prisma(m, ocho(0.42), 0.4, 2.6)
    for x, y, z, k in D["arboles"]:
        ir(m, (x, y, z))
        P.prisma(m, anillo(0.2, 0.2), -0.2, 3.2)
    for p in D["cubos"]:
        ir(m, p, D["foro"]["yaw"])
        P.prisma(m, anillo(0.28, 0.28), -0.3, 1.2)
    return m


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    solo = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mats = C.texturas()
    muros = mats["muros"]
    if not solo or "foro" in solo:
        C.exportar(CALLE, "foro", [("Foro", foro, True), ("Colision-colonly", colision_foro, False)], muros)
    if not solo or "escuela" in solo:
        C.exportar(CALLE, "escuela", [("Escuela", escuela, True), ("MuroPiedra", piedra_braza, False, mats["mamposteria"]), ("Colision-colonly", colision_escuela, False)], muros)
    if not solo or "mobiliario" in solo:
        C.exportar(CALLE, "mobiliario", [("Arbolado", arbolado, True), ("Mobiliario", mobiliario, True), ("Colision-colonly", colision_mobiliario, False)], muros)


if __name__ == "__main__":
    main()
