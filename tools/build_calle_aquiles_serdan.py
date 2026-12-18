"""Calle aquiles_serdan: andador comercial, de la plaza a la Plazuela Cabadas. Referencias: refs/calles/05_aquiles_serdan.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_aquiles_serdan.py [-- Taqueria ...]

Acera poniente (Block_Centro_04) desde la plaza: AnexoNaranja … EsquinaBandas. Acera oriente (Block_Centro_03) desde la
plazuela: ZapateriaEsquina, FarmaciaSalud … y los tres portales de la plaza, que se recorren: PortalGarcia, EdificioRosa
y PortalBalaustrada (esquina con Morelos). Las marcas son ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, CREMA = (1.0, 1.0, 0.98), (0.95, 0.86, 0.68)
NARANJA, GUINDA = (0.78, 0.2, 0.06), (0.4, 0.07, 0.06)
ROSA, PIEDRA = (0.93, 0.62, 0.5), (0.78, 0.62, 0.5)
VERDE, AZUL = (0.04, 0.3, 0.13), (0.03, 0.09, 0.33)
ROJO, AMARILLO = (0.6, 0.03, 0.03), (0.85, 0.58, 0.08)
CLARA = (0.75, 0.75, 0.73)
PUERTA = (0.42, 0.18, 0.07)


def percha(u0, u1, y, sem, filas=2):
    return X(lambda m, f, n: ropa(m, f, u0, u1, n.piso + y, sem, filas))


def canceles(m, f, h, d):
    """Local abierto, al fondo en sombra, con su mostrador."""
    de_vidrio((0.6, 0.6, 0.6), 3)(m, f, h, d)


# ==================================================================== acera poniente
def marco_falso(u0, u1, y1, cant=CANTERA):
    """Vano tapiado con su marco de cantera, pintado como el muro."""
    return X(lambda m, f, n: [caja(m, f, a, b, n.bajo, n.piso + y1, 0, 0.06, color=cant, caras="uUD") for a, b in ((u0 - 0.25, u0), (u1, u1 + 0.25))] + [caja(m, f, u0 - 0.25, u1 + 0.25, n.piso + y1, n.piso + y1 + 0.35, 0, 0.06, color=cant, caras="uUyYD")])


def octogono(m, f, n):
    """Marco mixtilíneo de cantera alrededor de la ventana del centro."""
    x, y = 6.2, n.piso + 5.35
    q = [(0.75, 0.35), (0.35, 0.75), (-0.35, 0.75), (-0.75, 0.35), (-0.75, -0.35), (-0.35, -0.75), (0.35, -0.75), (0.75, -0.35)]
    for a, b in zip(q, q[1:] + q[:1]):
        k = 1.28
        m.cara([f(x + a[0], y + a[1], 0.08), f(x + b[0], y + b[1], 0.08), f(x + k * b[0], y + k * b[1], 0.08), f(x + k * a[0], y + k * a[1], 0.08)], f.dir(0, 0, 1), "cantera", CANTERA)
        m.cara([f(x + k * a[0], y + k * a[1], 0), f(x + k * b[0], y + k * b[1], 0), f(x + k * b[0], y + k * b[1], 0.08), f(x + k * a[0], y + k * a[1], 0.08)], f.dir(a[0] + b[0], a[1] + b[1], 0), "cantera", CANTERA)
        m.cara([f(x + a[0], y + a[1], 0.02), f(x + b[0], y + b[1], 0.02), f(x, y, 0.02)], f.dir(0, 0, 1), "vidrio", VIDRIO, [(0.3, 0.3), (0.6, 0.3), (0.5, 0.6)])


def bandas(m, s, n):
    """Torre de cuatro pisos: fajas naranjas voladas y ventanas corridas en cada frente de la esquina."""
    for i in n.frentes:
        f = n.f[i]
        for k in range(1, 4):
            y = n.piso + 0.6 + 3.0 * k
            caja(m, f, 0, f.largo, y - 0.35, y + 0.1, 0, 0.45, "estuco", (0.75, 0.25, 0.07), "uUyYD")
            caja(m, f, 0, f.largo, y + 0.1, y + 0.8, 0.3, 0.38, "estuco", CREMA, "uUYDd")


def esquina_bandas(c):
    pisos = [(0.6 + 3.0 * k + 0.95, 0.6 + 3.0 * k + 2.4) for k in (1, 2, 3)]
    vent = lambda a, b: [V(a, b, *p, hoja=de_vidrio((0.3, 0.3, 0.3), 3), marco=0) for p in pisos]
    return casa("EsquinaBandas", 13.2, CREMA, [Pu(0.5, 3.0, 2.8, corre(CLARA)), Pu(3.5, 6.2, 2.8, canceles), T(0.2, 6.5, 2.5, 1.3, (0.7, 0.2, 0.1), "NOVEDADES LA TORRE", 0.6), percha(3.02, 3.5, 2.3, 1), *vent(0.8, 2.9), *vent(3.9, 6.0)],
                lados={1: [Pu(0.6, 3.0, 2.8, corre(CLARA)), T(0.1, 3.5, 2.5, 1.2, (0.7, 0.2, 0.1), None, 0.6), *vent(0.8, 2.8)], 2: [Pu(0.6, 2.9, 2.8, canceles), T(0.1, 3.4, 2.5, 1.2, (0.7, 0.2, 0.1), None, 0.6), *vent(0.8, 2.7)], 3: [V(0.7, 2.6, *p, marco=0) for p in pisos], 4: []},
                marco=0, extra=bandas, tinacos=((2.0, 5.0), (3.4, 5.2)), manchas=((2.2, 3.4, 0.4), (5.2, 6.6, 0.35)))(c)


# ==================================================================== portales de la plaza
def piso_de(c, nombre):
    """Cota absoluta del corredor de un portal."""
    d = c.negocios[nombre]
    return d["p"][1] + max(d["piso"]) + 0.14


def portal_garcia(c):
    """Arquería de cantera de un piso; detrás, el letrero de la tienda sobre la azotea."""
    L = 17.5
    s = Portal(c, "PortalGarcia", None, 5.5, L, gradas=3, sigue=piso_de(c, "EdificioRosa"), faldon=(True, False), fondo=3.2, imposta=2.75, techo=4.25, color=(0.9, 0.84, 0.72), cant=PIEDRA, zocalo=(0.6, 0.45, 0.33), vigas=(0.2, 0.1, 0.06), cielo=(0.6, 0.5, 0.4), alta=[(0, 0), (L, 0), (L, 9.5), (0, 9.5)])
    n, g, p = s.n, s.g, s.piso
    ps = [n.puerta(a, a + 3.6, 2.9, h) for a, h in ((0.5, corre(CLARA)), (4.8, canceles), (9.1, canceles), (13.4, corre(CLARA)))]
    n.rampas.clear()
    bordes = [0.3 + (L - 0.3) * i / 6 for i in range(7)]
    s.ejes, s.pilas = [(u, 0.26) for u in bordes[1:]], [(0.3, 0.35)]

    def fachada(m, _):
        s.bajos(m, ps, [("ZAPATERÍA", 2.3, 3.4, 0.24, ROJO, 1.6), ("ROPA Y CALZADO", 8.9, 3.4, 0.26, AZUL, 3.0), ("REGALOS", 15.2, 3.4, 0.24, VERDE, 1.5)])
        s.arqueria(m, bordes, (0.3,))
        s.altos(m, [])
        gargolas(m, g, [1.6 + 2.45 * i for i in range(7)], p + 4.85, 0.55)
        farol(m, g, bordes[3], p + 4.3)
        ropa(m, n.f[0], 4.12, 4.78, p + 2.3, 2, 2)
        ropa(m, n.f[0], 12.72, 13.38, p + 2.3, 5, 2)
        # Letrero de lámina sobre la azotea.
        y = s.top
        caja(m, g, 3.4, 13.6, y + 0.1, y + 2.1, -2.9, -2.6, "liso", (0.62, 0.64, 0.66), "uUyYDd")
        letras(m, g, "galeana", 8.5, y + 1.1, 1.35, -2.55, (0.13, 0.15, 0.18), "Arial Rounded Bold.ttf", 8.4, siempre=True)
        for u in (4.0, 8.5, 13.0):
            P.tubo(m, [g(u, y - 0.5, -4.2), g(u, y + 1.8, -2.95)], 0.04, 5, "aluminio")
            P.tubo(m, [g(u, y - 0.5, -2.9), g(u, y + 0.2, -2.9)], 0.05, 5, "aluminio")
        descarapelado(m, g, [(6.4, p + 4.7, 0.25), (14.6, p + 4.75, 0.3)], 90)
    n.exportar(fachada, s.top)


def balcon_cantera(m, g, u0, u1, y, color=PIEDRA, vuelo=0.55):
    """Losa con balaustres de cantera."""
    caja(m, g, u0, u1, y - 0.16, y, 0, vuelo, color=color, caras="uUyYD")
    perfil(m, g, u0 + 0.1, u1 - 0.1, [(0, y - 0.45), (0.2, y - 0.38), (vuelo - 0.1, y - 0.16)], color=color)
    caja(m, g, u0, u1, y + 0.72, y + 0.84, vuelo - 0.18, vuelo, color=color, caras="uUyYDd")
    for u in (u0 + 0.08, u1 - 0.08):
        caja(m, g, u - 0.08, u + 0.08, y, y + 0.72, vuelo - 0.17, vuelo - 0.01, color=color, caras="uUDd")
        caja(m, g, u - 0.05, u + 0.05, y + 0.72, y + 0.82, 0, vuelo - 0.1, color=color, caras="uUyY")
    if lejos():
        caja(m, g, u0 + 0.2, u1 - 0.2, y + 0.1, y + 0.65, vuelo - 0.12, vuelo - 0.06, color=[0.8 * k for k in color], caras="Dd")
        return
    for u in np.linspace(u0 + 0.3, u1 - 0.3, max(3, round((u1 - u0 - 0.5) / 0.21))):
        P.torno(m, [(0.05, 0), (0.035, 0.08), (0.075, 0.26), (0.035, 0.5), (0.055, 0.72)], 6, "cantera", color, c=g(u, y, vuelo - 0.09))


def edificio_rosa(c):
    """Tres pisos: arcos y vanos rectos abajo, y dos filas de balcones con balaustres."""
    L = 8.8
    s = Portal(c, "EdificioRosa", None, 10.4, L, sigue=piso_de(c, "PortalBalaustrada"), fondo=3.2, imposta=2.6, techo=4.05, color=ROSA, cant=PIEDRA, zocalo=(0.55, 0.3, 0.22), vigas=(0.25, 0.12, 0.08), cielo=(0.6, 0.4, 0.33), alta=[(0, 0), (L, 0), (L, 9.5), (0, 9.5)])
    n, g, p = s.n, s.g, s.piso
    ps = [n.puerta(0.6, 3.0, 2.85, canceles), n.puerta(3.7, 5.2, 2.85, corre(CLARA)), n.puerta(6.0, 8.3, 2.85, canceles)]
    n.rampas.clear()
    s.ejes, s.pilas = [(0.0, 0.26), (2.75, 0.26)], [(5.55, 0.36), (L, 0.3)]
    xs = (1.75, 4.4, 7.05)

    def fachada(m, _):
        s.bajos(m, ps, [("CAFETERÍA DEL PORTAL", 2.0, 3.4, 0.2, (0.3, 0.1, 0.05), 2.6), ("NEVERÍA", 7.1, 3.4, 0.24, ROJO, 1.4)])
        s.arqueria(m, [0.0, 2.75, 5.5], (5.5,))
        vano = (5.92, L - 0.2, p + 2.9, p + 3.5)
        s.claros = [*s.claros, (5.92, L - 0.2, p + 2.5, p + 3.5)]
        filas = [(x - 0.5, x + 0.5, y, y + 1.6) for y in (4.75, 7.65) for x in xs]
        v = [(a, b, p + c_, p + e) for a, b, c_, e in filas]
        muro(m, g, 0, L, p + s.imposta, s.top, s.claros + v, color=ROSA)
        caja(m, g, 5.92, L, p + 3.5, p + 3.8, -0.46, 0.06, color=PIEDRA, caras="uUyYD")
        caja(m, g, L - 0.3, L, p - 0.1, p + 3.5, -0.5, 0.05, color=PIEDRA, caras="uUYdD")
        for h in v:
            derrame(m, g, h, 0.2, "cantera", PIEDRA)
            de_vidrio((0.35, 0.22, 0.15), 2)(m, g, h, -0.18)
            jambas(m, g, h, 0.14, 0.05, PIEDRA, clave=False, umbral=False)
            balcon_cantera(m, g, h[0] - 0.45, h[1] + 0.45, h[2] - 0.02)
        cornisa(m, g, 0, L, s.top, 0.7, PIEDRA)
        farol(m, g, 5.5, p + 4.3)
        for u in np.arange(0.3, L, 1.1):  # tubo del barandal de la azotea
            caja(m, g, u - 0.02, u + 0.02, s.top, s.top + 0.8, -0.2, -0.16, "aluminio", caras="uUdD")
        caja(m, g, 0.2, L - 0.2, s.top + 0.78, s.top + 0.83, -0.21, -0.15, "aluminio", caras="yYdD")
        for u, k in ((0.005, -1), (L - 0.005, 1)):
            m.plano(lambda e, y: g(u, y, -e), 0, 9.5, p + 4.1, s.top, g.dir(k, 0, 0), "estuco", [0.9 * t for t in ROSA])
        descarapelado(m, g, [(3.1, p + 4.4, 0.3), (5.8, p + 7.0, 0.35), (0.7, p + 9.6, 0.25)], 91)
    n.exportar(fachada, s.top)


def portal_balaustrada(c):
    """Esquina con Morelos: portal de columnas en dos lados, terraza con balaustrada y un piso remetido."""
    n = c.edificio("PortalBalaustrada", frentes=(0, 1), alto=3.6)
    n.piso = p = round(max(n.suelo) + 0.14, 3)
    F, H = 3.2, 3.9  # ancho del corredor (la planta arranca ahí) y altura de la losa
    borde = [(0, -F), (6.84, -F + 0.04), (9.66, -F + 0.91), (11.3, -F + 2.78), (11.83, -F + 5.2), (11.7, 6.3)]  # en coordenadas de la planta
    borde = [(u, d + F) for u, d in borde]
    f0 = Frente((0, 0), (1, 0))
    top = p + 7.3
    ps = [n.puerta(0.7, 3.4, 2.85, canceles), n.puerta(4.4, 7.4, 2.85, corre(CLARA)), n.puerta(0.9, 4.6, 2.85, canceles, lado=1)]
    n.rampas.clear()
    lados = [Frente(a, b) for a, b in zip(borde, borde[1:])]
    A = [(0, 0), (6.84, 0.04), (9.66, 0.91), (11.3, 2.78), (11.39, F), (0, F)]
    B = [(8.6, F), (11.39, F), (11.83, 5.2), (11.7, 9.5), (8.6, 9.5)]
    cols = [(0.35, 0.3), (3.5, 0.3), (6.7, 0.32), (9.45, 1.15), (10.98, 3.0), (11.45, 5.4), (11.35, 9.1)]
    bajo = n.bajo - 0.1

    # La planta del local está en (u, d - F) respecto al borde: todo se dibuja con d medido desde la calle.
    q3 = lambda u, y, d: (-u, y, d)

    def solido(m):
        for Q in (A, B):
            P.prisma(m, [[-u, d] for u, d in Q], bajo, p)
            P.prisma(m, [[-u, d] for u, d in Q], p + H, p + H + 1.0)
        for u, d in cols:
            P.prisma(m, [[-u + 0.27 * math.cos(math.pi * (2 * i + 1) / 8), d + 0.27 * math.sin(math.pi * (2 * i + 1) / 8)] for i in range(8)], p, p + H)
        for e in lados:
            y = min(n.suelo) - 0.1
            m.cara([e(-0.1, y, 0.75), e(e.largo + 0.1, y, 0.75), e(e.largo, p, 0), e(0, p, 0)], (0, 1, 0), "liso")
    n.solidos.append(solido)

    def fachada(m, _):
        for Q in (A, B):
            P.tapa(m, [[-u, d] for u, d in Q], p, "concreto", (0.75, 0.66, 0.6))
            P.tapa(m, [[-u, d] for u, d in Q], p + H, "estuco", (0.6, 0.45, 0.36), arriba=False)
            P.tapa(m, [[-u, d] for u, d in Q], p + H + 0.45, "azotea", (0.95, 0.85, 0.75))
        for e in lados:
            L = e.largo
            caja(m, e, 0, L, bajo, p, -0.02, 0, color=PIEDRA, caras="D")
            caja(m, e, -0.05, L + 0.05, bajo, p - 0.16, 0, 0.32, color=PIEDRA, caras="uUYD")
            muro(m, e, 0, L, p + H - 0.55, p + H + 0.4, color=(0.95, 0.75, 0.6))
            m.plano(lambda u, y: e(u, y, -0.4), 0, L, p + H - 0.55, p + H, e.dir(0, 0, -1), "estuco", (0.7, 0.55, 0.45))
            m.plano(lambda u, d: e(u, p + H - 0.55, -d), 0, L, 0, 0.4, (0, -1, 0), "cantera", PIEDRA)
            cornisa(m, e, 0, L, p + H + 0.45, 0.7, PIEDRA)
            # Balaustrada.
            y = p + H + 0.45
            caja(m, e, 0, L, y + 0.75, y + 0.88, -0.3, -0.05, color=PIEDRA, caras="uUyYDd")
            for u in (0.1, L - 0.1):
                caja(m, e, u - 0.14, u + 0.14, y, y + 1.0, -0.32, -0.03, color=PIEDRA, caras="uUYDd")
            if lejos():
                caja(m, e, 0.2, L - 0.2, y, y + 0.75, -0.2, -0.14, color=[0.8 * k for k in PIEDRA], caras="Dd")
            else:
                for u in np.arange(0.35, L - 0.25, 0.24):
                    P.torno(m, [(0.055, 0), (0.04, 0.08), (0.085, 0.27), (0.04, 0.52), (0.06, 0.75)], 6, "cantera", PIEDRA, c=e(u, y, -0.17))
        for u, d in cols:
            P.torno(m, [(0.3, 0), (0.3, 0.16), (0.24, 0.24), (0.26, 0.3), (0.21, 0.38), (0.2, 1.4), (0.18, H - 1.0), (0.22, H - 0.95), (0.2, H - 0.88), (0.31, H - 0.68), (0.31, H - 0.55)], 14, "cantera", PIEDRA, c=q3(u, p, d))
        # Locales y piso alto.
        for i, rot in ((0, [("HELADOS", 2.05, 3.25, 0.24, ROJO, 1.6), ("TIENDA DE REGALOS", 5.9, 3.25, 0.22, AZUL, 2.6)]), (1, [("CAFÉ LA ESQUINA", 2.75, 3.25, 0.24, (0.2, 0.08, 0.03), 2.4)])):
            f = n.f[i]
            hs = [h for h in ps if h in n.huecos.get(i, [])]
            v = [(x - 0.5, x + 0.5, p + 5.0, p + 6.6) for x in ((1.4, 4.3, 7.2) if i == 0 else (1.5, 4.6))]
            muro(m, f, 0, f.largo, p, top, hs + v, [(p, p + 0.9, (0.5, 0.2, 0.12))], (0.95, 0.75, 0.6))
            for h in hs + v:
                derrame(m, f, h, 0.2, "cantera", PIEDRA)
                jambas(m, f, h, 0.15, 0.05, PIEDRA, clave=False, umbral=False)
            for h in v:
                de_tablas((0.35, 0.17, 0.08))(m, f, h, -0.18)
            for t, u, y, alto, color, ancho in rot:
                letras(m, f, t, u, p + y, alto, 0.012, color, NEGRITA, ancho)
            cornisa(m, f, 0, f.largo, top, 0.6, PIEDRA)
        farol(m, lados[2], 1.2, p + H + 0.35)
    n.exportar(fachada, top)


# ==================================================================== fichas
toldo_rayas = X(lambda m, f, n: [toldo(m, f, 3.0 + i * 0.72, 3.0 + (i + 1) * 0.72, n.piso + 2.75, 0.7, 1.3, ((0.12, 0.2, 0.36) if i % 2 else (0.9, 0.86, 0.74)), 0.24, curvo=True, brazos=i in (0, 12), lados=(i == 0, i == 12)) for i in range(13)])

RECETAS = {
    "AnexoNaranja": casa("AnexoNaranja", 5.2, NARANJA, [marco_falso(1.2, 2.6, 2.9), marco_falso(3.9, 5.3, 2.9), R(0.3, 0.95, 1.2, 2.5, (0.75, 0.3, 0.1), ("café", 0.6, 0.2, BLANCA, MANO)), X(lambda m, f, n: ropa(m, f, 5.55, 6.25, n.piso + 2.4, 3, 2))],
                         lados={4: [R(0.5, 2.4, 1.3, 2.6, (0.85, 0.45, 0.2), ("Capuchinos", 0.72, 0.28, (0.3, 0.1, 0.04), MANO, 1.5), ("fríos y calientes", 0.3, 0.15, (0.3, 0.1, 0.04), FINA))], 3: []}, cornisa_=0.8, faroles=((3.25, 3.9),), manchas=((1.9, 1.0, 0.3), (4.6, 3.9, 0.3)), semilla=11, frentes=(0, 2, 3, 4)),
    "Merceria": casa("Merceria", 6.9, BLANCA, [Pu(1.0, 3.6, 2.6, canceles), Pu(4.6, 6.8, 2.6, corre(CLARA)), Pu(8.2, 11.4, 2.7, canceles), T(0.6, 4.2, 2.5, 1.2, ROJO), T(7.8, 11.9, 2.55, 1.1, AZUL, "ROPA PARA DAMA"),
        R(1.0, 6.4, 3.75, 4.75, (0.9, 0.88, 0.82), ("Mercería El Ovillo", 0.62, 0.42, (0.16, 0.12, 0.1), SERIF, 4.6), ("hilos · estambres · botones", 0.2, 0.18, (0.16, 0.12, 0.1), FINA)), percha(3.75, 4.55, 2.35, 4), percha(6.95, 8.1, 2.35, 7), V(8.4, 9.4, 4.3, 5.9), V(10.6, 11.6, 4.3, 5.9)], cornisa_=0.9, faroles=((7.4, 4.6),), manchas=((7.0, 5.6, 0.4), (4.2, 3.2, 0.3)), zocalo=(0.6, (0.75, 0.6, 0.5))),
    "CasaOctogono": casa("CasaOctogono", 7.6, BLANCA, [Pu(0.9, 2.2, 2.75, de_tableros(PUERTA, 0.4, 4)), Pu(3.3, 7.6, 2.7, canceles), Pu(8.7, 11.9, 2.7, corre(CLARA)), toldo_rayas, T(0.6, 2.7, 2.95, 0.7, (0.9, 0.87, 0.78), None, 0.6, curvo=True),
        V(3.9, 4.8, 4.5, 6.2), V(7.6, 8.5, 4.5, 6.2), X(octogono), V(10.6, 11.5, 4.5, 6.2), percha(2.45, 3.2, 2.2, 2), percha(7.75, 8.6, 2.2, 9)], cornisa_=1.0, faroles=((2.6, 4.9),), g=0.18, manchas=((9.6, 3.8, 0.4), (1.5, 5.6, 0.3))),
    "CasaZocalo": casa("CasaZocalo", 6.3, BLANCA, [Pu(0.9, 3.1, 3.1, de_tableros(PUERTA, 0.5, 4)), V(4.6, 5.6, 1.65, 4.0, hoja=de_tablas((0.2, 0.12, 0.08)), reja=True), V(7.4, 8.4, 1.65, 4.0, hoja=de_tablas((0.2, 0.12, 0.08)), reja=True), V(10.4, 11.4, 1.65, 4.0, hoja=de_tablas((0.2, 0.12, 0.08)), reja=True)],
        zocalo=(1.45, (0.8, 0.62, 0.5), "cantera"), cornisa_=1.1, g=0.24, faroles=((3.9, 4.3), (12.6, 4.3)), fajas=((5.2, 5.32, 0.05, CANTERA),), gargola=((2.0, 6.0, 9.4, 12.2), 5.75), manchas=((12.4, 2.3, 0.35), (6.6, 4.4, 0.25))),
    "ZapatosMarquesina": casa("ZapatosMarquesina", 5.9, (0.82, 0.78, 0.7), [Pu(0.4, 4.9, 2.95, media_cortina(0.5, CLARA)), M(0, 5.3, 3.3, 4.7, 1.2, (0.8, 0.77, 0.7), "concreto"), L("CALZADO EL PASO", 2.65, 4.0, 0.42, (0.35, 0.08, 0.04), d=1.215, ancho=4.4)], marco=0, manchas=((1.0, 5.2, 0.3),)),
    "Celulares": casa("Celulares", 6.4, (0.93, 0.93, 0.9), [Pu(0.5, 5.3, 2.75, media_cortina(0.45, CLARA)), R(0.9, 4.9, 2.95, 3.6, AZUL, ("CelMóvil", 0.58, 0.4, BLANCA, "Arial Bold Italic.ttf"), ("distribuidor autorizado", 0.16, 0.13, BLANCA, FINA), d=0.18), M(0, 5.8, 3.75, 6.1, 1.15, GUINDA), L("ALMACENES DEL", 3.3, 5.0, 0.6, BLANCA, ancho=4.6, d=1.165)], marco=0),
    "RopaRosticeria": casa("RopaRosticeria", 6.4, (0.93, 0.93, 0.9), [Pu(0.3, 2.3, 2.8, media_cortina(0.4, CLARA)), Pu(2.7, 5.6, 2.8, media_cortina(0.4, CLARA)), M(0, 5.9, 3.75, 6.1, 1.15, GUINDA), L("CENTRO", 2.9, 5.0, 0.6, BLANCA, ancho=2.9, d=1.165), R(2.75, 5.5, 3.0, 3.55, AMARILLO, ("ROSTICERÍA EL GALLO", 0.5, 0.24, ROJO), d=0.12),
        R(2.35, 2.65, 0.9, 2.4, ROJO, ("2x1", 0.8, 0.14, BLANCA)), percha(0.02, 0.3, 2.3, 5)], marco=0),
    "PapeleriaOficina": casa("PapeleriaOficina", 6.1, (0.94, 0.93, 0.9), [Pu(0.6, 3.6, 2.8, canceles), Pu(5.1, 7.8, 2.6, vitrina(ALUMINIO, 3, 0.4)), M(0, 9, 3.6, 4.2, 1.0, (0.9, 0.89, 0.86)), R(1.0, 3.6, 2.95, 3.5, AZUL, ("Papelería Trazo", 0.5, 0.28, (1.0, 0.85, 0.15), NEGRITA, 2.3)), L("OFICINA", 6.4, 3.05, 0.34, (0.03, 0.05, 0.2), d=0.03), V(1.2, 3.0, 4.6, 5.6, marco=0), V(5.6, 7.4, 4.6, 5.6, marco=0),
        X(lambda m, f, n: pilastra(m, f, 4.35, 0.7, n.bajo, n.piso + 3.6, 0.28, (0.92, 0.91, 0.88)))], marco=0, manchas=((8.3, 2.0, 0.3), (4.6, 5.3, 0.3)), medidores=((8.4, 1.6),)),
    "BazarSombrillas": casa("BazarSombrillas", 5.2, (0.75, 0.68, 0.58), [Pu(0.5, 3.4, 2.7, canceles), Pu(4.0, 7.0, 2.7, corre(CLARA)), T(0.2, 3.7, 2.45, 1.4, (0.16, 0.22, 0.36)), T(3.8, 7.3, 2.45, 1.2, ROJO, "BAZAR LUPITA"), percha(3.42, 3.95, 2.3, 8), percha(7.02, 7.45, 2.3, 3)], marco=0, reg="aplanado", manchas=(), cornisa_=0.5, c_cornisa=GRIS),
    "ModasVertice": casa("ModasVertice", 7.2, (0.96, 0.96, 0.94), [Pu(1.2, 7.4, 2.9, media_cortina(0.35, CLARA, cols=5)), M(0, 8.7, 3.75, 4.5, 1.1, (0.12, 0.14, 0.16)), L("VÉRTICE", 4.3, 3.3, 0.36, (0.12, 0.12, 0.12)), L("V É R T I C E", 4.3, 5.6, 1.0, (0.07, 0.07, 0.08), d=0.08, ancho=7.0), percha(0.15, 1.1, 2.4, 6), percha(7.5, 8.6, 2.4, 1)], marco=0),
    "EsquinaBandas": esquina_bandas,
    # ---- acera oriente
    "ZapateriaEsquina": casa("ZapateriaEsquina", 5.9, (0.9, 0.88, 0.8), [Pu(0.6, 5.4, 2.9, media_cortina(0.4, CLARA, cols=4)), T(0.2, 6.2, 2.75, 1.2, AMARILLO, "ZAPATERÍA SERRANO", 0.5, tinta=(0.3, 0.12, 0.02)), R(0.6, 6.0, 3.9, 5.5, (0.9, 0.91, 0.86), ("ZAPATERÍA", 0.7, 0.46, (0.03, 0.12, 0.12), NEGRITA, 3.4), ("SERRANO", 0.3, 0.46, (0.2, 0.45, 0.38), NEGRITA, 2.9)), percha(5.6, 7.7, 2.3, 4)],
        lados={3: [], 4: [Pu(0.3, 2.1, 2.7, corre(CLARA))], 5: [Pu(0.4, 2.5, 2.7, corre(CLARA)), T(0.1, 2.8, 2.75, 1.0, AMARILLO)], 6: [R(0.3, 2.5, 3.9, 5.2, (0.1, 0.4, 0.2), ("SERRANO", 0.5, 0.36, (1.0, 0.85, 0.2)))]}, marco=0, cornisa_=0.5, c_cornisa=GRIS, manchas=((7.0, 4.4, 0.4),)),
    "FarmaciaSalud": casa("FarmaciaSalud", 5.4, (0.85, 0.82, 0.76), [Pu(0.6, 4.4, 2.75, media_cortina(0.3, CLARA)), R(0.1, 5.1, 3.45, 6.3, ROJO, ("S+", 0.78, 0.85, (1.0, 0.85, 0.6), NEGRITA, 1.2), ("Farmacia", 0.45, 0.6, (0.35, 0.75, 0.9), MANO, 3.9), ("LA SALUD", 0.17, 0.5, BLANCA, NEGRITA, 3.2), d=0.3), T(0.1, 5.1, 2.7, 1.0, ROJO, "El ahorro de tu familia", 0.5)], marco=0),
    "AbarrotesVerde": casa("AbarrotesVerde", 4.9, (0.85, 0.87, 0.82), [Pu(0.7, 3.4, 2.7, canceles), Pu(4.4, 7.6, 2.7, media_cortina(0.4, CLARA)), T(0.4, 8.1, 2.5, 1.3, ROJO, "REFRESCOS Y ANTOJITOS", 0.6), L("ABARROTES EL CENTRO", 4.2, 4.1, 0.36, (0.1, 0.25, 0.16), ancho=6.2), L("VINOS Y LICORES", 4.2, 3.55, 0.3, (0.1, 0.1, 0.1), ancho=4.0)], marco=0, fajas=((4.45, 4.9, 0.05, (0.1, 0.42, 0.28)),), manchas=((1.0, 3.6, 0.3), (7.9, 3.3, 0.3)), faroles=((3.9, 4.6),)),
    "CasaGuinda": casa("CasaGuinda", 5.4, GUINDA, [Pu(0.3, 1.4, 2.5, de_tablas((0.25, 0.3, 0.3))), Pu(1.95, 4.7, 2.75, media_cortina(0.3, CLARA)), T(1.7, 4.95, 2.6, 0.8, (0.7, 0.68, 0.6), "ESTÉTICA GALA", 0.4, tinta=(0.1, 0.1, 0.1)), R(0.15, 2.6, 4.0, 5.2, (0.72, 0.75, 0.8), ("MULTISERVICIOS", 0.75, 0.22, ROJO, NEGRITA, 2.1), ("copias · internet", 0.35, 0.18, AZUL, FINA)), R(3.2, 4.6, 4.2, 4.95, (0.85, 0.84, 0.78), ("GALA", 0.5, 0.4, (0.05, 0.05, 0.05), SERIF)), R(0.1, 1.6, 2.75, 3.3, AZUL, ("INTERNET", 0.5, 0.24, BLANCA), d=0.35)], marco=0, cornisa_=0.5, c_cornisa=(0.5, 0.12, 0.1), zocalo=(0.7, (0.25, 0.05, 0.04))),
    "CasaBalcones": casa("CasaBalcones", 6.5, CREMA, [Pu(0.4, 1.4, 2.3, de_reja(), arco=0.5), Pu(2.1, 5.4, 2.6, canceles), Pu(6.3, 9.0, 2.6, corre(CLARA)), Pu(9.9, 12.6, 2.6, canceles), T(1.9, 5.6, 2.5, 1.2, ROJO), T(5.9, 9.2, 2.5, 1.2, ROJO, "JUGUETES"), T(9.6, 12.9, 2.6, 1.1, (0.8, 0.79, 0.74)), V(2.3, 3.3, 3.75, 5.5, hoja=de_tablas(PUERTA), balcon=True), V(5.9, 6.9, 3.75, 5.5, hoja=de_tablas(PUERTA), balcon=True), V(9.4, 10.4, 3.75, 5.5, hoja=de_tablas(PUERTA), balcon=True),
        R(5.2, 10.6, 5.75, 6.25, (0.55, 0.68, 0.8), ("CLÍNICA DENTAL SANTA MÓNICA", 0.5, 0.26, AZUL, NEGRITA, 4.8), d=0.06), R(11.2, 13.0, 4.0, 5.9, (0.2, 0.4, 0.62), ("DENTISTA", 0.65, 0.28, BLANCA), ("ortodoncia", 0.35, 0.2, BLANCA, FINA), d=0.06), percha(5.5, 6.2, 2.3, 3), percha(9.1, 9.8, 2.3, 6)], cornisa_=0.8, faroles=((12.2, 3.9),), manchas=((4.6, 4.6, 0.4), (1.2, 3.4, 0.3))),
    "Taqueria": casa("Taqueria", 4.1, (0.72, 0.6, 0.48), [Pu(1.1, 4.6, 2.5, canceles), Pu(5.4, 9.3, 2.5, canceles), T(0.2, 4.9, 2.35, 1.5, (0.72, 0.22, 0.08), "TAQUERÍA EL FOGÓN", 0.9, curvo=True), T(5.0, 9.7, 2.35, 1.5, (0.72, 0.22, 0.08), "BIRRIA · TACOS · TORTAS", 0.9, curvo=True)], marco=0, manchas=((2.5, 3.7, 0.3), (7.0, 3.7, 0.3))),
    "HermanosLona": casa("HermanosLona", 5.3, (0.95, 0.94, 0.88), [Pu(0.6, 4.5, 2.5, media_cortina(0.3, CLARA, cols=4)), Pu(5.0, 8.9, 2.5, media_cortina(0.3, CLARA, cols=4)), T(0.2, 9.3, 2.35, 1.4, (0.92, 0.9, 0.84), "TRES HERMANOS        TRES HERMANOS", 0.5, tinta=ROJO), R(0.1, 9.4, 3.05, 5.2, (0.88, 0.86, 0.78), ("HERMANOS", 0.52, 0.95, (0.35, 0.24, 0.1), NEGRITA, 7.4), d=0.12)], marco=0),
    "PiedraToldos": casa("PiedraToldos", 5.8, (0.96, 0.93, 0.9), [Pu(1.0, 4.4, 2.55, corre(CLARA)), Pu(5.4, 8.9, 2.6, media_cortina(0.3, CLARA)), T(0.6, 5.0, 2.65, 0.9, (0.5, 0.12, 0.3), "MERCERÍA Y REGALOS", 0.45), T(5.1, 9.2, 2.75, 0.9, AZUL, "ProAs", 0.55), T(9.3, 10.6, 2.75, 0.8, AMARILLO)], piedra="silleria", marco=PIEDRA, cornisa_=0.8, faroles=((5.4, 4.7),), g=0.2),
    "PiedraPuertasVerdes": casa("PiedraPuertasVerdes", 5.8, (0.96, 0.93, 0.9), [*[Pu(u, u + w, 2.9, de_tablas((0.03, 0.3, 0.12))) for u, w in ((1.0, 1.5), (5.0, 1.0), (7.5, 1.1), (10.9, 1.5), (14.8, 1.4))], L("Hermanos", 6.9, 4.65, 0.62, (0.72, 0.16, 0.04), NEGRITA, 3.4, 0.08), L("MÓVIL", 2.6, 4.6, 0.46, (0.07, 0.07, 0.09), NEGRITA, 1.7, 0.08), L("Todo con vale", 11.9, 4.6, 0.42, (0.7, 0.2, 0.04), NEGRITA, 2.4, 0.08), R(14.4, 17.3, 4.2, 4.9, (0.85, 0.83, 0.76), ("ZAPATERÍAS", 0.5, 0.3, (0.1, 0.1, 0.1), SERIF)), percha(13.0, 14.4, 2.3, 2), percha(16.6, 17.8, 2.3, 7)],
        piedra="silleria", marco=PIEDRA, cornisa_=0.8, g=0.22, clave=True, faroles=((9.6, 4.1),)),
    "PortalGarcia": portal_garcia, "EdificioRosa": edificio_rosa, "PortalBalaustrada": portal_balaustrada,
}

if __name__ == "__main__":
    Calle("aquiles_serdan").construir(RECETAS)
