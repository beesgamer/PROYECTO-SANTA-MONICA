"""Calle boulevard: Blvd. Lázaro Cárdenas y Plazuela Cabadas. Referencias: refs/calles/17_boulevard.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard.py [-- MercadoArcada ...]

Block_Centro_06: JugosNaranja … ConcretoAletas. Block_Centro_03: ModaTelas … CremeriaEsquina y la plazuela, FarmaciaLerma … AbarrotesPlazuela.
Block_Centro_01: CarnitasFilo … LocalRojoBoulevard. Block_Centro_02: MercadoArcada. De ToldoAzulBoulevard a PlasticosBlanco no hay foto de
frente (árboles del camellón): son inventadas. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

PIEDRA_CLARA, DURAZNO, AMARILLA = (0.8, 0.6, 0.44), (0.88, 0.5, 0.36), (0.95, 0.66, 0.06)
tienda = lambda u0, u1, alto=2.8: Pu(u0, u1, alto, abierto(max(2, round((u1 - u0) / 1.2)), 0.05))
bajada = lambda u0, u1, c=CLARA, alto=2.8: Pu(u0, u1, alto, corre(c))
raya = lambda u0, u1, y, vuelo, a=ROJO: Rayas(u0, u1, y, vuelo, [a, BLANCA])


def Urna(u, y, color=CANTERA):
    """Remate de cantera con bola."""
    return X(lambda m, f, n: [caja(m, f, u - a, u + a, n.piso + y + b, n.piso + y + c, -0.28 - a, -0.28 + a, "cantera", color, "uUYDd") for a, b, c in ((0.22, 0, 0.3), (0.14, 0.3, 0.5), (0.24, 0.5, 0.85), (0.1, 0.85, 1.15))])


def Aleta(u, y0, y1, sale=0.7, ancho=0.16, color=GRISACEA):
    """Costilla vertical de concreto."""
    return X(lambda m, f, n: caja(m, f, u - ancho / 2, u + ancho / 2, n.piso + y0, n.piso + y1, 0, sale, "concreto", color, "uUyYD"))


def mercado(c):
    """Mercado Mpal. Gral. Gildardo Magaña: portal de cantera rosa con columnas, portada al centro y muro interior encalado.

    Medidas tomadas de la foto del playtest. 6 arcos por lado; el portal tiene 3.4 m de fondo y el muro de los locales va detrás.
    """
    n = c.edificio("MercadoArcada")
    n.sin_local, n.desde = True, n.bajo
    f, L, Y = n.f[0], n.f[0].largo, n.piso
    ROSA_C, ROSA_O, FONDO = (1.0, 0.86, 0.74), (0.92, 0.72, 0.6), -3.4
    CAL_, MARINO, VIGA = (0.95, 0.94, 0.9), (0.03, 0.07, 0.3), (0.3, 0.16, 0.09)
    c0, c1 = L / 2 - 3.3, L / 2 + 3.3  # portada
    arranque, arriba, remate = Y + 2.75, Y + 4.75, Y + 6.1
    g = Frente(tuple(np.array(f.a) + np.array(f.n) * 0.3), tuple(np.array(f.a) + np.array(f.n) * 0.3 + np.array(f.t) * L))  # la portada sale 30 cm

    def alas():
        """(inicio, fin, ejes de las columnas) de cada lado; un pilar cuadrado remata la esquina."""
        for a, b in ((0.0, c0), (c1, L)):
            p0, p1 = (a + 0.95, b) if a == 0 else (a, b - 0.95)
            yield a, b, [p0 + (p1 - p0) * i / 6 for i in range(7)]

    def columna(m, u):
        P.torno(m, [(0.31, 0), (0.31, 0.16), (0.26, 0.2), (0.29, 0.27), (0.27, 0.34), (0.225, 0.4), (0.225, 1.2), (0.195, 2.3), (0.235, 2.34), (0.2, 2.4), (0.29, 2.55)], 16, "cantera", ROSA_C, c=f(u, Y, -0.28))
        caja(m, f, u - 0.32, u + 0.32, arranque - 0.2, arranque, -0.6, 0.04, "cantera", ROSA_O, "uUyYdD")

    def arcada(m, s):
        for a, b, ejes in alas():
            hs = []
            for p, q in zip(ejes, ejes[1:]):
                r = (q - p) / 2 - 0.2
                h = ((p + q) / 2 - r, (p + q) / 2 + r, arranque, arranque + r)
                hs.append(h)
                arco(m, f, h, "silleria", ROSA_C, marco=0.17, sale=0.05, c_marco=ROSA_C, muro_=s, fondo=0.56, n=16)
            muro(s, f, a, b, arranque, remate, hs, color=ROSA_C, reg="silleria")
            m.plano(lambda u, y: f(u, y, -0.56), a, b, max(h[3] for h in hs), arriba, f.dir(0, 0, -1), "estuco", [0.85 * k for k in CAL_])
            k = 6 if lejos() else 14
            for h in hs:  # cara interior de las enjutas
                x, r = (h[0] + h[1]) / 2, (h[1] - h[0]) / 2
                z = [(x - r * math.cos(math.pi * i / k), arranque + r * math.sin(math.pi * i / k)) for i in range(k + 1)]
                for v, w in zip(z, z[1:]):
                    m.cara([f(*v, -0.56), f(*w, -0.56), f(w[0], h[3], -0.56), f(v[0], h[3], -0.56)], f.dir(0, 0, -1), "estuco", [0.85 * t for t in CAL_], [(0.02, 0.02), (0.04, 0.02), (0.04, 0.06), (0.02, 0.06)])
            for u in ejes[1:-1]:
                columna(m, u)
            for e in (ejes[0], ejes[-1]):  # media caña contra el pilar de esquina y contra la portada
                dentro = 0.2 if e == min(ejes) else -0.2
                caja(m, f, min(e, e + dentro), max(e, e + dentro), n.bajo, arranque, -0.56, 0.05, "cantera", ROSA_C, "uUD")
                caja(m, f, min(e, e + dentro) - 0.04, max(e, e + dentro) + 0.04, arranque - 0.2, arranque, -0.6, 0.09, "cantera", ROSA_O, "uUyYD")
            u0, u1 = (0.0, 0.95) if a == 0 else (L - 0.95, L)
            muro(s, f, u0, u1, n.bajo, arranque, color=ROSA_C, reg="silleria")
            for x in ((u0 + 0.1, u0 + 0.85)):
                caja(m, f, x - 0.1, x + 0.1, n.bajo, remate - 0.5, 0, 0.1, "cantera", ROSA_C, "uUYD")
            caja(m, f, u0, u1, n.bajo, Y + 0.5, 0, 0.14, "cantera", ROSA_O, "uUYD")
            # Entablamento: faja lisa, cornisa volada y pretil con su albardilla.
            faja(m, f, a, b, Y + 4.72, Y + 4.86, 0.07, ROSA_O)
            cornisa(m, f, a, b, Y + 5.45, 1.25, ROSA_C)
            caja(m, f, a, b, remate - 0.12, remate + 0.03, -0.3, 0.08, "cantera", ROSA_O, "uUyYdD")

    def central(m, s):
        x, r = (c0 + c1) / 2, 1.75
        sube, alto, pico = Y + 3.55, Y + 6.35, Y + 7.45
        h = (x - r, x + r, Y, sube + r)
        arco(m, g, h, "silleria", ROSA_C, flecha=r, marco=0.3, sale=0.09, c_marco=ROSA_C, muro_=s, fondo=0.86, n=20)
        muro(s, g, c0, c1, n.bajo, alto, [(x - r, x + r, n.bajo, sube + r)], color=ROSA_C, reg="silleria")
        muro(m, g, x - r, x + r, n.bajo, Y, color=ROSA_O, reg="cantera")
        for u, e in ((x - r, 1), (x + r, -1)):
            m.plano(lambda k, y: g(u, y, -k), 0, 0.86, Y, sube, g.dir(e, 0, 0), "cantera", [0.85 * k for k in ROSA_C])
        for u, e in ((c0, -1), (c1, 1)):  # lo que sobresale de las alas
            m.plano(lambda k, y: g(u, y, -k), 0, 0.3, n.bajo, alto, g.dir(e, 0, 0), "cantera", ROSA_C)
        for u in (c0 + 0.28, c0 + 0.78, c1 - 0.78, c1 - 0.28):  # pilastras pareadas
            pilastra(m, g, u, 0.3, n.bajo, alto - 0.4, 0.12, ROSA_C, 0.9, 0.34)
        for a, b in ((c0, x - r - 0.3), (x + r + 0.3, c1)):
            faja(m, g, a, b, sube - 0.14, sube + 0.04, 0.16, ROSA_O)
        # Frontón: cornisa a cada lado, dos faldones y tímpano.
        base = alto - 0.35
        for a, b in ((c0 - 0.15, c0 + 1.15), (c1 - 1.15, c1 + 0.15)):
            perfil(m, g, a, b, [(0, base - 0.1), (0.16, base), (0.18, base + 0.1), (0.36, base + 0.22), (0.36, base + 0.34), (0, base + 0.4)], color=ROSA_C)
        m.cara([g(c0, alto, 0), g(c1, alto, 0), g(x, pico, 0)], g.dir(0, 0, 1), "cantera", ROSA_C, [(0.02, 0.1), (0.98, 0.1), (0.5, 0.6)])
        for (ua, ya), (ub, yb) in (((c0 - 0.3, alto - 0.05), (x, pico)), ((x, pico), (c1 + 0.3, alto - 0.05))):
            for sale, y0, y1 in ((0.22, 0.0, 0.14), (0.4, 0.14, 0.3)):
                m.cara([g(ua, ya + y0, sale), g(ub, yb + y0, sale), g(ub, yb + y1, sale), g(ua, ya + y1, sale)], g.dir(0, 0, 1), "cantera", ROSA_C if y0 else ROSA_O)
                m.cara([g(ua, ya + y0, 0), g(ub, yb + y0, 0), g(ub, yb + y0, sale), g(ua, ya + y0, sale)], g.dir(0, -1, 0), "cantera", [0.7 * k for k in ROSA_C])
                m.cara([g(ua, ya + y1, -0.3), g(ub, yb + y1, -0.3), g(ub, yb + y1, sale), g(ua, ya + y1, sale)], g.dir(0, 1, 0), "cantera", ROSA_C)
            for u, e in ((ua, -1),) if ua < ub and ub == x else ((ub, 1),):
                y = ya if u == ua else yb
                m.cara([g(u, y, 0), g(u, y, 0.4), g(u, y + 0.3, 0.4), g(u, y + 0.3, 0)], g.dir(e, 0, 0), "cantera", ROSA_C)
        # Ático detrás del frontón y copas sobre las pilastras.
        a0, a1, at = c0 + 0.1, c1 - 0.1, Y + 7.75
        caja(m, f, a0, a1, remate - 0.5, at, -0.6, -0.02, "cantera", ROSA_C, "uUYdD")
        perfil(m, f, a0 - 0.1, a1 + 0.1, [(-0.02, at - 0.05), (0.1, at), (0.14, at + 0.12), (-0.02, at + 0.16)], color=ROSA_O)
        for u in (c0 + 0.35, c1 - 0.35):
            caja(m, g, u - 0.34, u + 0.34, alto + 0.1, alto + 0.85, -0.5, 0.18, "cantera", ROSA_C, "uUYdD")
            caja(m, g, u - 0.4, u + 0.4, alto + 0.85, alto + 0.97, -0.56, 0.24, "cantera", ROSA_O, "uUyYdD")
            P.torno(m, [(0.24, 0), (0.24, 0.08), (0.12, 0.2), (0.14, 0.3), (0.3, 0.72), (0.34, 1.05), (0.28, 1.14), (0.31, 1.22), (0.16, 1.36), (0.09, 1.46), (0.15, 1.58), (0.1, 1.72), (0, 1.8)], 14, "cantera", ROSA_C, c=g(u, alto + 0.97, -0.16))
        # Escudo labrado sobre el arco: tarja con marco curvo, follaje y roleos que bajan a los lados.
        y0, y1 = sube + r + 0.42, Y + 6.62
        caja(m, g, x - 1.25, x + 1.25, y0, y1 - 0.2, 0, 0.1, "cantera", ROSA_O, "uUyYD")
        k = 5 if lejos() else 13
        z = [(x + 1.4 * math.cos(math.pi * (1 - i / k)), y1 - 0.25 + 0.34 * math.sin(math.pi * i / k)) for i in range(k + 1)]
        for v, w in zip(z, z[1:]):
            m.cara([g(*v, 0.16), g(*w, 0.16), g(w[0], w[1] - 0.16, 0.16), g(v[0], v[1] - 0.16, 0.16)], g.dir(0, 0, 1), "cantera", ROSA_C)
            m.cara([g(*v, 0), g(*w, 0), g(*w, 0.16), g(*v, 0.16)], g.dir(0, 1, 0), "cantera", ROSA_C)
            m.cara([g(v[0], v[1] - 0.16, 0.1), g(w[0], w[1] - 0.16, 0.1), g(w[0], y1 - 0.25, 0.1), g(v[0], y1 - 0.25, 0.1)], g.dir(0, 0, 1), "cantera", ROSA_O)
        if not lejos():
            for e in (-1, 1):
                for i in range(6):  # follaje simétrico, en relieve
                    for j, (y, t) in enumerate(((y0 + 0.16, 0.085), (y0 + 0.38, 0.1), (y0 + 0.6, 0.085))):
                        u = x + e * (0.14 + 0.2 * i + 0.06 * (j % 2))
                        if abs(u - x) < 1.2:
                            P.torno(m, [(t, 0), (t * 0.75, 0.05), (0, 0.08)], 6, "cantera", [(0.9 + 0.12 * ((i + j) % 2)) * q for q in ROSA_C], c=g(u, y - 0.03, 0.11))
                            caja(m, g, u - t * 0.8, u + t * 0.8, y - t * 0.55, y + t * 0.55, 0.1, 0.145, "cantera", ROSA_C, "uUyYD")
                for i in range(9):  # roleo: baja por el costado de la archivolta
                    t = i / 8
                    u, y = x + e * (1.4 + 0.34 * math.sin(t * 2.6)), y1 - 0.3 - 1.75 * t
                    caja(m, g, u - 0.13 + 0.03 * t, u + 0.13 - 0.03 * t, y - 0.13, y + 0.11, 0, 0.15 - 0.05 * (i % 2), "cantera", ROSA_C, "uUyYD")
            caja(m, g, x - 0.17, x + 0.17, sube + r - 0.05, sube + r + 0.5, 0, 0.24, "cantera", ROSA_C, "uUyYD")
        for u in (c0 + 0.53, c1 - 0.53):
            farol(m, g, u, Y + 3.15)

    def portal(m):
        """Piso, peldaño, muro de los locales y techo de vigas."""
        m.plano(lambda u, k: f(u, Y, k), 0, L, FONDO, 0.3, f.dir(0, 1, 0), "concreto", (0.62, 0.55, 0.5))
        for a, b in ((0, c0), (c1, L)):
            caja(m, f, a, b, n.bajo, Y, -0.1, 0.3, "cantera", ROSA_O, "uUD")
            caja(m, f, a, b, n.bajo, Y - 0.24, 0.3, 0.66, "cantera", ROSA_O, "uUYD")
        pu = [(a, b, Y, Y + 3.0) for a, b in ((4.6, 6.4), (11.0, 12.6), (17.4, 19.0), (28.4, 30.2), (35.0, 36.8), (41.6, 43.4))]
        q = lambda u, y, d=0.0: f(u, y, FONDO + d)
        q.dir = f.dir
        muro(m, f, 0, L, Y, arriba + 0.75, pu, [(Y, Y + 0.95, MARINO), (Y + 0.95, Y + 1.0, (0.3, 0.45, 0.7))], CAL_, d=FONDO)
        for i, h in enumerate(pu):
            derrame(m, f, h, 0.3, "estuco", CAL_, d=FONDO)
            if i % 3 == 1:
                cortina(m, f, *h, FONDO - 0.3, (0.55, 0.56, 0.56))
            else:
                m.plano(lambda u, y: f(u, y, FONDO - 0.3), *h, f.dir(0, 0, 1), "liso", (0.035, 0.03, 0.03))
        for x, ancho in ((14.9, 4.6), (32.6, 4.5)):
            letras(m, f, "MERCADO MPAL.", x, Y + 2.55, 0.5, FONDO + 0.012, TINTA, NEGRITA, ancho)
            letras(m, f, "Gral. Gildardo Magaña", x, Y + 1.95, 0.42, FONDO + 0.012, TINTA, NEGRITA, ancho)
        # Mosaico enmarcado que se ve por el arco central y toldo rojo de los primeros locales.
        caja(m, f, L / 2 - 1.5, L / 2 - 0.1, Y + 1.7, Y + 3.2, FONDO, FONDO + 0.06, "tablas", VIGA, "uUyYD")
        if not lejos():
            al = np.random.default_rng(5)
            for i in range(10):
                for j in range(10):
                    a, b = L / 2 - 1.42 + 0.124 * i, Y + 1.78 + 0.134 * j
                    azul = al.uniform(0.5, 1.1)
                    m.plano(lambda u, y: f(u, y, FONDO + 0.066), a, a + 0.118, b, b + 0.128, f.dir(0, 0, 1), "liso", [azul * k for k in ((0.05, 0.25, 0.42) if al.uniform() < 0.7 else (0.5, 0.45, 0.12))])
        toldo(m, q_frente, 0.9, 7.6, Y + 2.45, 0.6, 1.5, (0.75, 0.07, 0.04), 0.3)
        for a, b, y in ((0, c0, arriba), (c0, c1, arriba + 0.75), (c1, L, arriba)):  # el cielo sube detrás del arco grande
            m.plano(lambda u, k: f(u, y, k), a, b, FONDO, -0.5, f.dir(0, -1, 0), "tablas", (0.34, 0.2, 0.12))
            if not lejos():
                for u in np.arange(a + 0.5, b - 0.1, 0.95):
                    caja(m, f, u - 0.08, u + 0.08, y - 0.22, y, FONDO, -0.55, "corteza", VIGA, "uUy")
        for u, e in ((c0, 1), (c1, -1)):
            m.plano(lambda k, y: f(u, y, k), FONDO, -0.5, arriba, arriba + 0.75, f.dir(e, 0, 0), "estuco", CAL_)

    q_frente = Frente(tuple(np.array(f.a) + np.array(f.n) * FONDO), tuple(np.array(f.a) + np.array(f.n) * FONDO + np.array(f.t) * L))

    def azotea(m):
        """Antenas que asoman en la foto."""
        for u, alto, r in ((L / 2 - 0.6, 5.2, 0.03), (L / 2 + 14.0, 5.0, 0.03)):
            P.tubo(m, [f(u, remate - 0.5, -4.5), f(u, remate + alto, -4.5)], r, 5, "aluminio")
        if lejos():
            return
        for i in range(3):
            a = 2 * math.pi * i / 3
            P.tubo(m, [f(L / 2 + 2.2 + 0.16 * math.cos(a), remate - 0.5, -5.2 + 0.16 * math.sin(a)), f(L / 2 + 2.2 + 0.16 * math.cos(a), remate + 8.0, -5.2 + 0.16 * math.sin(a))], 0.018, 4, "aluminio")
        for k in range(22):
            y = remate - 0.3 + 0.38 * k
            P.tubo(m, [f(L / 2 + 2.2 + 0.16 * math.cos(2 * math.pi * i / 3), y, -5.2 + 0.16 * math.sin(2 * math.pi * i / 3)) for i in range(4)], 0.01, 3, "aluminio")

    def fachada(m, s):
        portal(m)
        arcada(m, s)
        central(m, s)
        azotea(m)
    n.exportar(fachada, remate, 0.5)


RECETAS = {
    # ------------------------------------------------ B06
    "JugosNaranja": casa("JugosNaranja", 6.8, (0.82, 0.3, 0.12), [tienda(1.0, 5.2), Pu(6.2, 8.0, 2.7, oscura), T(0.4, 8.8, 2.9, 1.0, BLANCA, None, 0.4), R(0.6, 8.6, 3.0, 4.0, BLANCA, ("JUGOS Y LICUADOS", 0.62, 0.4, ROJO, NEGRITA, 6.4), ("El Compadre", 0.22, 0.34, AZUL, MANO), d=0.12), V(3.3, 4.2, 4.6, 6.0, hoja=aluminio, arco=0.45), V(4.6, 5.5, 4.6, 6.0, hoja=aluminio, arco=0.45)],
        lados={i: [] for i in range(5, 11)}, marco=CANTERA, g=0.14, tinacos=((2.5, 2.0), (4.5, 2.0))),
    "LocalAzulChico": casa("LocalAzulChico", 4.8, (0.15, 0.3, 0.5), [tienda(1.0, 5.6), R(0.8, 6.0, 3.1, 4.3, (0.08, 0.3, 0.6), ("REGALOS LUPE", 0.5, 0.5, BLANCA, NEGRITA, 4.4), d=0.1), percha(1.2, 5.4, 2.4, 4)], marco=0),
    "EdificioBandasVidrio": casa("EdificioBandasVidrio", 11.4, (0.58, 0.54, 0.5), [bajada(0.95, 4.2), bajada(4.9, 8.0), tienda(8.8, 12.9), R(8.6, 13.4, 3.1, 4.0, TINTA, ("MENTA", 0.5, 0.6, BLANCA, NEGRITA, 3.0), d=0.12), *[q for y in (4.3, 6.8, 9.2) for q in (corrida(0.4, 13.6, y + 0.1, y + 1.6), M(0, 14, y - 0.35, y, 0.35, (0.66, 0.62, 0.58), "concreto"))], M(0, 14, 11.0, 11.4, 0.4, (0.62, 0.58, 0.54), "concreto")], marco=0, reg="concreto"),
    "FotoAmarillo": casa("FotoAmarillo", 5.4, (0.85, 0.52, 0.06), [tienda(0.95, 4.0), R(0.5, 4.4, 3.0, 3.9, AZUL, ("FOTO LERMA", 0.5, 0.42, AMARILLO, NEGRITA, 3.2), d=0.1), R(4.2, 4.9, 4.2, 8.4, AMARILLA, *[(c, 0.9 - 0.2 * i, 0.5, ROJO, NEGRITA) for i, c in enumerate("FOTO")], d=0.5)], marco=0),
    "TelasLunares": casa("TelasLunares", 5.4, (0.5, 0.48, 0.75), [tienda(0.95, 4.1), M(0.4, 4.6, 3.1, 5.2, 0.05, (0.35, 0.3, 0.65)), R(1.2, 3.8, 3.7, 4.6, BLANCA, ("Lunares", 0.5, 0.5, MORADO, MANO), d=0.09)], marco=0),
    "MueblesDurazno": casa("MueblesDurazno", 5.8, DURAZNO, [tienda(1.0, 4.4), tienda(5.4, 8.0), R(0.8, 4.6, 3.0, 3.6, AMARILLO, ("MUEBLES", 0.5, 0.36, ROJO, NEGRITA, 2.6), d=0.08), V(1.4, 4.0, 4.0, 5.0, marco=BLANCA, hoja=aluminio), R(5.2, 8.3, 3.2, 4.8, (0.2, 0.28, 0.34), ("Creaciones", 0.6, 0.46, BLANCA, MANO, 2.6), ("vestidos", 0.25, 0.3, BLANCA, FINA), d=0.06)], marco=0, g=0.14),
    "ModaNegra": casa("ModaNegra", 5.8, (0.05, 0.03, 0.07), [tienda(1.4, 6.6, 2.9), T(1.0, 7.0, 3.0, 1.2, BLANCA, None, 0.5), R(2.6, 5.4, 3.8, 4.8, BLANCA, ("MENTA", 0.5, 0.6, TINTA, NEGRITA, 2.2), d=0.06), percha(1.8, 6.2, 2.2, 8)], marco=0),
    "LocalBlancoHerreria": casa("LocalBlancoHerreria", 5.8, BLANCA, [Pu(0.95, 4.0, 2.9, cancel), M(0.5, 4.5, 3.1, 3.4, 0.2, GRISACEA)], marco=0),
    "SombrerosDurazno": casa("SombrerosDurazno", 5.8, DURAZNO, [tienda(1.4, 4.8), M(1.1, 1.4, 0, 2.9, 0.04, AZUL), M(4.8, 5.1, 0, 2.9, 0.04, AZUL), M(1.1, 5.1, 2.9, 3.2, 0.06, AZUL), percha(1.5, 4.7, 2.3, 9), V(2.4, 3.8, 3.8, 4.8, marco=BLANCA, hoja=de_tablas(DURAZNO))], marco=0, g=0.16),
    "PlayerasAzul": casa("PlayerasAzul", 5.8, (0.62, 0.64, 0.68), [tienda(0.95, 3.1), tienda(4.2, 6.2), R(0.8, 3.3, 3.4, 4.6, (0.1, 0.3, 0.55), ("PLAYERAS", 0.5, 0.34, BLANCA, NEGRITA, 2.1), d=0.06), R(4.0, 6.5, 3.4, 4.6, BLANCA, ("Deportes", 0.5, 0.44, AZUL, MANO, 2.1), d=0.06), M(3.8, 4.15, 0, 3.1, 0.05, AZUL), M(6.25, 6.6, 0, 3.1, 0.05, AZUL)], marco=0),
    "CocheraGuinda": casa("CocheraGuinda", 5.8, (0.32, 0.03, 0.06), [M(0, 0.5, -0.2, 3.1, 0.015, BLANCA), M(3.5, 4.0, -0.2, 3.1, 0.015, BLANCA), M(0, 4.0, 2.85, 3.2, 0.015, BLANCA), bajada(0.55, 3.45, (0.2, 0.2, 0.2))], marco=0),
    "LadrilloGuindaArcos": casa("LadrilloGuindaArcos", 9.4, (0.36, 0.08, 0.05), [tienda(0.8, 3.7, 2.7), R(0.5, 4.0, 2.8, 3.4, (0.3, 0.3, 0.6), ("BISUTERÍA", 0.5, 0.36, BLANCA, NEGRITA, 2.7), d=0.1), *[q for y in (3.7, 6.5) for q in (Barandal(0.2, 4.3, y, 0.7), V(0.8, 1.8, y + 0.1, y + 2.3, marco=CANTERA, hoja=oscura, arco=0.5), V(2.7, 3.7, y + 0.1, y + 2.3, marco=CANTERA, hoja=oscura, arco=0.5))]], marco=0, g=0.12),
    "ConcretoAletas": casa("ConcretoAletas", 11.0, (0.7, 0.66, 0.6), [Pu(0.9, 2.8, 2.8, oscura), tienda(3.6, 5.5), R(0.4, 3.0, 3.0, 3.8, BLANCA, ("Papelería", 0.5, 0.4, AZUL, MANO, 2.2), d=0.1), R(3.3, 6.0, 3.0, 3.8, (0.75, 0.2, 0.4), ("ESTÉTICA", 0.5, 0.36, BLANCA, NEGRITA, 2.2), d=0.1), *[V(u, u + 1.6, 4.1, 8.0, marco=0, hoja=de_vidrio((0.1, 0.1, 0.1), 3)) for u in (0.35, 2.4, 4.45)], *[Aleta(u, 2.0, 8.4) for u in (0.12, 2.17, 4.22, 6.28)], *[V(u, u + 2.2, 8.9, 10.0, marco=0, hoja=aluminio) for u in (0.6, 3.6)], M(0, 6.4, 8.2, 8.7, 0.7, (0.75, 0.71, 0.65), "concreto"), M(0, 6.4, 10.2, 11.0, 0.7, (0.75, 0.71, 0.65), "concreto")], marco=0, reg="concreto"),
    # ------------------------------------------------ B03, boulevard
    "ModaTelas": casa("ModaTelas", 7.6, (0.95, 0.78, 0.48), [tienda(1.2, 5.4), tienda(6.6, 10.8), tienda(12.0, 16.2), T(0.8, 8.2, 2.9, 1.2, (0.05, 0.15, 0.45), None, 0.5), T(8.6, 16.8, 2.9, 1.2, (0.05, 0.15, 0.45), None, 0.5), R(1.0, 16.4, 3.5, 4.5, ROJO, ("TELAS Y MODAS  ·  TELAS Y MODAS", 0.5, 0.6, BLANCA, NEGRITA, 14.0), d=0.14), *[V(u, u + 1.3, 4.9, 6.8, hoja=madera, balcon=True, arco=0.5) for u in (2.6, 8.0, 13.4)]], marco=CANTERA, g=0.2, cornisa_=0.7),
    "ToldoAzulBoulevard": casa("ToldoAzulBoulevard", 5.4, HUESO, [tienda(1.0, 5.0), bajada(6.2, 9.8), T(0.5, 10.5, 2.9, 1.3, (0.05, 0.2, 0.5), "ROPA AMERICANA", 0.5), percha(1.2, 4.8, 2.3, 11)], marco=0, manchas=((5.6, 4.4, 0.5),)),
    "RefaccionariaRoja": casa("RefaccionariaRoja", 6.0, BLANCA, [tienda(1.0, 6.2), bajada(7.4, 10.9, (0.55, 0.06, 0.04)), R(0.4, 11.6, 3.2, 4.6, ROJO, ("REFACCIONES EL PISTÓN", 0.55, 0.62, BLANCA, NEGRITA, 9.4), d=0.12)], marco=0, zocalo=(0.9, ROJO)),
    "CasaCremaBoulevard": casa("CasaCremaBoulevard", 7.0, (0.92, 0.76, 0.5), [Pu(1.0, 2.2, 2.8, madera), V(3.2, 4.6, 1.0, 2.8, hoja=aluminio, reja=True), bajada(5.6, 8.0), V(1.0, 2.4, 4.0, 6.0, hoja=madera, balcon=True), V(5.8, 7.2, 4.0, 6.0, hoja=madera, balcon=True)], marco=CANTERA, g=0.18, cornisa_=0.6, zocalo=(0.8, VINO), medidores=((2.7, 1.6),)),
    "LlanteraGris": casa("LlanteraGris", 5.6, (0.6, 0.6, 0.6), [bajada(1.0, 4.6, (0.5, 0.5, 0.5), 3.2), tienda(5.4, 9.0, 3.2), bajada(9.8, 13.0, (0.5, 0.5, 0.5), 3.2), M(0, 14, 3.5, 5.0, 0.12, AMARILLA), L("LLANTAS Y ALINEACIÓN", 7.0, 3.95, 0.6, TINTA, NEGRITA, 10.5, 0.14)], marco=0, reg="concreto", manchas=((9.4, 1.0, 0.4),)),
    "PinturasBlancas": casa("PinturasBlancas", 6.6, BLANCA, [tienda(1.0, 6.4, 3.0), Pu(7.8, 9.0, 2.7, de_vidrio((0.5, 0.5, 0.5), 2)), *[M(0.3 + 1.74 * i, 0.3 + 1.74 * (i + 1), 3.3, 4.5, 0.06, c) for i, c in enumerate((ROJO, NARANJA, AMARILLA, LIMA, (0.05, 0.4, 0.5), AZUL))], L("PINTURAS", 5.5, 3.6, 0.6, BLANCA, NEGRITA, 5.4, 0.08), corrida(1.0, 9.8, 4.9, 6.0)], marco=0),
    "EdificioOchavado": casa("EdificioOchavado", 9.6, (0.78, 0.7, 0.58), [tienda(1.0, 5.6), tienda(7.2, 11.8), M(0, 13, 3.1, 3.5, 0.6, GRISACEA, "concreto"), *[V(u, u + 2.4, y, y + 1.6, marco=0, hoja=aluminio) for y in (4.2, 7.0) for u in (1.0, 5.2, 9.4)], *[Aleta(u, 3.5, 9.5, 0.3) for u in (0.3, 4.3, 8.5, 12.7)], R(1.2, 5.4, 2.55, 3.1, AZUL, ("CONSULTORIOS", 0.5, 0.34, BLANCA, NEGRITA, 3.6), d=0.65)], marco=0),
    "MuebleriaVerde": casa("MuebleriaVerde", 6.2, (0.5, 0.7, 0.58), [tienda(1.0, 5.2, 3.0), tienda(6.6, 10.8, 3.0), R(0.8, 11.2, 3.4, 4.6, VERDE, ("MUEBLERÍA LA NUEVA", 0.5, 0.6, BLANCA, SERIF, 8.6), d=0.1), Celosia(0.4, 11.6, 4.9, 6.0, (0.7, 0.85, 0.75))], marco=0),
    "ForrajesOcre": casa("ForrajesOcre", 5.2, (0.78, 0.48, 0.16), [bajada(1.0, 4.6, (0.5, 0.35, 0.2), 3.0), Pu(5.6, 6.8, 2.7, madera), bajada(7.8, 11.0, (0.5, 0.35, 0.2), 3.0), L("FORRAJES Y SEMILLAS", 6.0, 3.5, 0.7, VINO, NEGRITA, 9.6)], marco=0, zocalo=(1.0, VINO), manchas=((5.1, 4.6, 0.5), (11.4, 1.6, 0.4))),
    "DulceriaRosa": casa("DulceriaRosa", 5.6, (0.95, 0.6, 0.65), [tienda(1.0, 6.2), bajada(7.2, 9.1), raya(0.5, 9.6, 2.9, 1.1, (0.8, 0.15, 0.35)), L("Dulcería La Piñata", 5.0, 4.1, 0.8, (0.6, 0.05, 0.25), MANO, 6.8)], marco=0),
    "PlasticosBlanco": casa("PlasticosBlanco", 6.0, BLANCA, [tienda(1.0, 6.4), tienda(7.4, 12.0), T(0.4, 12.6, 2.9, 1.3, (0.02, 0.3, 0.16), None, 0.5), R(1.0, 12.0, 3.9, 5.0, (0.02, 0.3, 0.16), ("PLÁSTICOS Y DESECHABLES", 0.5, 0.56, BLANCA, NEGRITA, 9.6), d=0.08)], marco=0),
    "CremeriaAmarilla": casa("CremeriaAmarilla", 5.6, AMARILLA, [tienda(1.0, 6.0), tienda(7.0, 12.0), T(0.4, 12.6, 2.9, 1.5, BLANCA, None, 0.5), L("CREMERÍA CHOLITA", 6.5, 4.0, 0.8, AZUL, NEGRITA, 8.8)], marco=0),
    # ------------------------------------------------ plazuela, B03
    "CremeriaEsquina": casa("CremeriaEsquina", 5.4, AMARILLA, [tienda(1.0, 6.2, 2.9), tienda(6.8, 12.0, 2.9), T(0.0, 13.0, 3.0, 1.8, BLANCA, "CREMERÍA CHOLITA", 0.5), L("PLÁSTICOS Y MATERIAS PRIMAS", 6.5, 4.5, 0.6, NARANJA, NEGRITA, 10.5)],
        lados={1: [], 4: [tienda(1.0, 6.0, 2.9), tienda(7.0, 12.4, 2.9), T(0.0, 13.8, 3.0, 1.6, BLANCA, "CREMERÍA CHOLITA", 0.5), L("DESECHABLES", 6.9, 4.5, 0.6, NARANJA, NEGRITA, 5.0)], 5: [], 6: []}, marco=0),
    "FarmaciaLerma": casa("FarmaciaLerma", 4.8, (0.9, 0.9, 0.9), [tienda(1.2, 4.0), tienda(4.6, 7.4), M(0, 8.37, 3.0, 3.2, 0.6, BLANCA), R(0.4, 8.0, 3.3, 4.5, BLANCA, ("Farmacia del Lerma", 0.58, 0.62, (0.05, 0.1, 0.4), NEGRITA, 6.6), ("cuidamos tu salud", 0.2, 0.28, ROJO, MANO), d=0.3)],
        lados={1: [V(1.2, 4.4, 0.6, 2.7, marco=0, hoja=aluminio), R(0.6, 5.0, 3.3, 4.5, BLANCA, ("FARMACIA", 0.5, 0.6, ROJO, NEGRITA, 3.8), d=0.2)]}, marco=0),
    "ComidaChina": casa("ComidaChina", 5.0, BLANCA, [tienda(1.2, 4.2), tienda(5.0, 8.0), T(0.3, 8.8, 2.9, 1.2, ROJO, None, 0.5), R(1.0, 8.0, 3.6, 4.8, AMARILLO, ("COMIDA CHINA", 0.5, 0.7, ROJO, NEGRITA, 5.8), d=0.12)], marco=0),
    "LadrilloPlazuela": casa("LadrilloPlazuela", 9.4, (0.58, 0.24, 0.14), [tienda(1.0, 4.2), bajada(5.2, 8.5), T(0.4, 9.1, 2.9, 1.2, ROJO, "TACOS · TORTAS", 0.5), V(1.4, 3.4, 4.6, 5.8, marco=0, hoja=aluminio), V(5.8, 7.8, 4.6, 5.8, marco=0, hoja=aluminio), V(3.2, 6.2, 7.4, 8.6, marco=0, hoja=aluminio, reja=True), Pu(10.4, 11.5, 2.7, madera), V(10.0, 12.0, 4.6, 5.8, marco=0, hoja=aluminio)], marco=0, tinacos=((4.0, 3.0),)),
    "AbarrotesPlazuela": casa("AbarrotesPlazuela", 5.4, (0.86, 0.8, 0.6), [tienda(1.0, 5.0), tienda(6.2, 10.4), raya(0.5, 5.6, 2.9, 1.1, VERDE), raya(5.8, 10.9, 2.9, 1.1), R(1.0, 10.4, 4.0, 4.9, VERDE, ("ABARROTES LA PLAZUELA", 0.5, 0.46, BLANCA, NEGRITA, 8.2), d=0.08)], marco=0),
    # ------------------------------------------------ B01
    "CarnitasFilo": casa("CarnitasFilo", 9.4, (0.88, 0.7, 0.5), [tienda(1.0, 6.8), raya(0.2, 7.6, 2.9, 1.2), M(0, 7.79, 3.6, 5.0, 0.3, BLANCA), L("Don Filo", 3.9, 3.9, 0.9, ROJO, MANO, 4.0, 0.32), *[V(u, u + 0.9, 6.4, 8.0, marco=0, hoja=aluminio) for u in (0.8, 2.4, 4.4, 6.0)], *[Fr(0, 7.79, y, y + 0.05, 0.02, (0.5, 0.36, 0.25)) for y in (5.6, 6.2, 8.2, 8.8)]],
        lados={1: [], 2: [], 3: [tienda(1.0, 3.6), bajada(4.4, 6.2, BLANCA), M(0, 7.1, 3.6, 5.0, 0.3, BLANCA), raya(0.2, 4.0, 2.9, 1.2), L("Don Filo", 3.5, 3.9, 0.9, ROJO, MANO, 4.0, 0.32), *[V(u, u + 0.9, 6.4, 8.0, marco=0, hoja=aluminio) for u in (0.8, 2.4, 4.0, 5.6)], *[Fr(0, 7.1, y, y + 0.05, 0.02, (0.5, 0.36, 0.25)) for y in (5.6, 6.2, 8.2, 8.8)]], 6: [], 7: [], 8: []}, marco=0),
    "CelularesPlazuela": casa("CelularesPlazuela", 8.6, BLANCA, [Pu(0.6, 1.6, 2.7, cancel, arco=0.5), tienda(2.6, 6.8), T(2.2, 7.2, 2.9, 1.1, (0.04, 0.12, 0.45), "COPIAS E IMPRESIONES", 0.6, curvo=True), R(2.2, 7.2, 3.8, 4.6, AZUL, ("CELULARES", 0.5, 0.5, BLANCA, NEGRITA, 3.8), d=0.1), Barandal(0.3, 7.8, 4.7, 0.6), V(1.0, 3.2, 4.8, 6.6, marco=0, hoja=oscura, reja=True), V(4.6, 6.8, 4.8, 6.6, marco=0, hoja=oscura, reja=True), R(0.6, 7.2, 7.0, 8.2, (0.25, 0.45, 0.65), ("SALUD BUCAL", 0.5, 0.5, BLANCA, NEGRITA, 4.6), d=0.06), Ondas(0.2, 7.8, 8.6, 3, BLANCA, 0.5, BLANCA)], marco=0),
    "CortinaVerde": casa("CortinaVerde", 7.0, (0.85, 0.84, 0.8), [Pu(0.9, 4.6, 2.7, media_cortina(2.6, CLARA, cols=3)), T(0.3, 5.2, 2.9, 0.9, (0.02, 0.28, 0.18), None, 0.5), Barandal(0.2, 5.3, 3.7, 0.6, BLANCA), V(1.0, 4.4, 4.0, 5.8, marco=0, hoja=oscura, reja=True)], marco=0, zocalo=(0.9, (0.1, 0.16, 0.35))),
    "MueblesLenceria": casa("MueblesLenceria", 6.6, (0.86, 0.72, 0.45), [bajada(0.9, 2.9, (0.2, 0.15, 0.12)), tienda(3.6, 4.6), R(0.6, 5.0, 2.85, 3.4, (0.3, 0.03, 0.03), ("MUEBLES DE MADERA", 0.5, 0.3, BLANCA, NEGRITA, 3.8), d=0.08), Barandal(0.2, 5.3, 3.7, 0.7, BLANCA), V(0.8, 4.6, 3.9, 5.6, marco=0, hoja=aluminio), Ondas(0.1, 5.4, 6.6, 4, (0.86, 0.72, 0.45), 0.35)], marco=0),
    "ZapateriaToldo": casa("ZapateriaToldo", 8.6, (0.3, 0.3, 0.32), [tienda(0.9, 3.8), T(0.2, 4.4, 2.9, 1.3, AMARILLO, None, 0.5), R(0.3, 4.3, 3.6, 4.6, (0.8, 0.72, 0.6), ("ZAPATERÍA RAMOS", 0.5, 0.4, TINTA, NEGRITA, 3.5), d=0.2), corrida(0.3, 4.3, 5.2, 6.6), M(0, 4.6, 6.9, 8.6, 0.3, (0.25, 0.25, 0.27), "concreto")], marco=0),
    "CarnesEsquina": casa("CarnesEsquina", 11.6, BLANCA, [tienda(0.5, 3.2), R(0.0, 3.62, 3.0, 4.4, ROJO, ("CARNES", 0.6, 0.56, BLANCA, NEGRITA, 3.0), ("mayoreo y menudeo", 0.24, 0.26, BLANCA, MANO), d=0.3), *[q for y in (5.0, 8.2) for q in (corrida(0.2, 3.4, y, y + 1.7), M(0, 3.62, y + 1.9, y + 3.1, 0.35, (0.22, 0.22, 0.24), "concreto"))]],
        lados={1: [M(0, 2.4, 3.0, 4.4, 0.3, ROJO)], 2: [M(0, 2.38, 3.0, 4.4, 0.3, ROJO)], 3: [M(0, 2.8, 3.0, 4.4, 0.3, ROJO)], 4: [tienda(0.8, 6.0), R(0.0, 7.0, 3.0, 4.4, ROJO, ("CARNES LERMA", 0.5, 0.7, BLANCA, NEGRITA, 5.6), d=0.3), *[q for y in (5.0, 8.2) for q in (corrida(0.3, 6.7, y, y + 1.7), M(0, 7.0, y + 1.9, y + 3.1, 0.35, (0.22, 0.22, 0.24), "concreto"))]]}, marco=0),
    "PlazaVidrio": casa("PlazaVidrio", 10.4, (0.9, 0.74, 0.44), [tienda(0.9, 4.4), tienda(5.4, 9.1), M(0, 10, 3.1, 3.5, 0.4, (0.9, 0.78, 0.5)), V(3.4, 6.6, 3.8, 9.6, marco=0, hoja=de_vidrio((0.15, 0.35, 0.38), 3)), V(0.8, 2.6, 4.4, 5.8, marco=0, hoja=aluminio), V(7.4, 9.2, 4.4, 5.8, marco=0, hoja=aluminio), V(0.8, 2.6, 7.2, 8.6, marco=0, hoja=aluminio), V(7.4, 9.2, 7.2, 8.6, marco=0, hoja=aluminio), Ondas(2.6, 7.4, 10.4, 1, (0.9, 0.74, 0.44), 0.8)], marco=0),
    "LocalRojoBoulevard": casa("LocalRojoBoulevard", 8.4, (0.75, 0.12, 0.08), [tienda(1.0, 4.4), bajada(5.4, 8.9), T(0.4, 9.5, 2.9, 1.3, ROJO, None, 0.5), *[V(u, u + 2.2, y, y + 1.5, marco=0, hoja=aluminio) for y in (4.4, 6.5) for u in (1.2, 6.4)], M(3.9, 5.9, 3.6, 8.4, 0.3, BLANCA)], marco=0),
    # ------------------------------------------------ B02
    "MercadoArcada": mercado,
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard").construir(RECETAS)
