"""Calle hidalgo: Av. Hidalgo, de la plaza a Riva Palacio. Referencias: refs/calles/01_hidalgo.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_hidalgo.py [-- CasaDelSiglo ...]

Lee tools/la_piedad/datos/calle_hidalgo.json y deja un .glb por edificio en assets/models/streets/hidalgo/.
Acera oriente (Block_Centro_11), desde la plaza: FarmaciaPlaza, CasaDelSiglo, CanteraFarmacia, CanteraLibreria,
CanteraHelados y FarmaciaTapatia. Acera poniente (Block_Centro_14), desde Riva Palacio: EsquinaCristal, OpticaMedica,
LocalGris, LocalRosa, ArticulosReligiosos, TorreAmarilla y CasonaDelBanco. Las marcas son ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_kit import *

ROJO = (0.47, 0.075, 0.05)
PIEDRA = (1.0, 0.95, 0.9)
BLANCA = (1.0, 1.0, 1.0)
COPPER = "/System/Library/Fonts/Supplemental/Copperplate.ttc"
TOPE_CANTERA = 20.05  # cota del mapa del remate de la casa de cantera: tres módulos, una sola línea


# ==================================================================== acera oriente
def farmacia_plaza(c):
    """Edificio moderno de la esquina: planta baja de mosaico pardo, marquesina corrida y volumen blanco con logias."""
    n = c.edificio("FarmaciaPlaza", frentes=(0, 3, 4))
    top, medio = 9.4, 5.5
    pardo, rosa = (0.5, 0.37, 0.27), (0.83, 0.3, 0.36)
    pf = n.puerta(0.5, 2.3, 2.55, de_vidrio(cols=2))
    v0 = (2.7, 5.4, n.piso + 0.45, n.piso + 2.55)
    po = n.puerta(1.2, 4.7, 2.55, de_vidrio(cols=4), lado=4)
    vl = (0.6, 3.8, n.piso + 0.45, n.piso + 2.55)

    def fachada(m, s):
        for lado, bajos, altas, logias in ((0, [pf, v0], [(0.6, 4.6)], [(0.7, 3.5), (5.2, 8.4)]), (4, [po], [(0.6, 5.3)], [(0.9, 5.0)]), (3, [vl], [(0.5, 3.9)], [(0.7, 3.7)])):
            f = n.f[lado]
            L = f.largo
            vent = [(a, b, 4.15, 5.05) for a, b in altas]
            log = [(a, b, 6.3, 8.35) for a, b in logias]
            muro(m, f, 0, L, -0.9, medio, bajos + vent, color=pardo, reg="mosaico")
            muro(m, f, 0, L, medio, top, log, color=(1, 1, 0.99))
            for h in bajos:
                derrame(m, f, h, 0.25, "mosaico", pardo)
            if lado != 4:
                ventana(m, f, v0 if lado == 0 else vl, 0.18, 3, None, VIDRIO, ALUMINIO, "mosaico", pardo)
            for h in vent:
                ventana(m, f, h, 0.2, 4, None, VIDRIO, ALUMINIO, "mosaico", pardo)
            for a, b, y0, y1 in log:  # logia honda con barandal blanco
                derrame(m, f, (a, b, y0, y1), 1.3, "estuco", (0.95, 0.95, 0.93), "mosaico")
                m.plano(lambda u, y: f(u, y, -1.3), a, b, y0, y1, f.dir(0, 0, 1), "estuco", (0.7, 0.69, 0.66))
                m.cara([f(a + 0.4, y0, -1.28), f(b - 0.4, y0, -1.28), f(b - 0.4, y1 - 0.2, -1.28), f(a + 0.4, y1 - 0.2, -1.28)], f.dir(0, 0, 1), "vidrio", VIDRIO, [(0, 0), (1, 0), (1, 1), (0, 1)])
                if not lejos():
                    for y in (y0 + 0.1, y0 + 0.85):
                        caja(m, f, a, b, y - 0.025, y + 0.025, -0.1, -0.05, "liso", BLANCA, "yYDd")
                    for u in np.arange(a + 0.1, b, 0.13):
                        caja(m, f, u - 0.012, u + 0.012, y0 + 0.1, y0 + 0.85, -0.09, -0.06, "liso", BLANCA, "uUDd")
            caja(m, f, 0, L, medio - 0.12, medio + 0.1, 0, 0.1, "concreto", (1.2, 1.2, 1.2), "uUyYD")
            caja(m, f, 0, L, top - 0.18, top, 0, 0.06, "concreto", (1.2, 1.2, 1.2), "uUyD")
        f = n.f[0]
        cartel(m, f, 0.0, 5.7, 2.95, 3.85, (0.88, 0.8, 0.82), [("farmacias", 0.42, 0.8, 0.17, rosa, "Arial Rounded Bold.ttf"), ("bienvivir", 0.52, 0.38, 0.46, (0.14, 0.13, 0.5), "Arial Rounded Bold.ttf", 3.6)], 0.42, rosa)
        cartel(m, f, 0.0, 0.55, 2.97, 3.83, rosa, d=0.425)
        # Marquesina inclinada de mosaico con remate rojo, sobre el paño ciego.
        a, b = 5.8, 8.95
        m.plano(lambda u, k: f(u, 2.95 + k, 0.3 + 0.25 * k), a, b, 0, 0.95, f.dir(0, -0.25, 1), "mosaico", (0.62, 0.46, 0.33))
        caja(m, f, a, b, 3.9, 4.0, 0, 0.58, "liso", (0.5, 0.12, 0.1), "uUyYD")
        caja(m, f, a, b, 2.95, 3.9, 0, 0.3, "mosaico", (0.5, 0.36, 0.26), "uUy")
        f = n.f[4]
        cartel(m, f, 0.15, f.largo - 0.15, 2.95, 3.85, (0.88, 0.8, 0.82), [("bienvivir", 0.5, 0.42, 0.5, (0.14, 0.13, 0.5), "Arial Rounded Bold.ttf", 3.2)], 0.4, rosa)
        cartel(m, n.f[3], 0.1, 4.2, 2.95, 3.85, rosa, [("24 horas", 0.5, 0.5, 0.42, BLANCA, "Arial Rounded Bold.ttf")], 0.35, rosa)
        tinaco(m, n.f[0], 3.0, -5.0, top - 0.5)
        mufa(m, n.f[0], 5.6, 3.9, 9.6)
    n.exportar(fachada, top)


def casa_del_siglo(c):
    """Casona roja de dos plantas con medias columnas pareadas, balcones y entablamento de cantera."""
    n = c.edificio("CasaDelSiglo")
    f, top, piso2 = n.f[0], 9.7, 5.0
    cant = (1.25, 1.22, 1.2)
    p = [n.puerta(2.45, 3.75, 3.0, de_tableros((0.5, 0.29, 0.14), 0.8)), n.puerta(6.65, 7.95, 3.0, de_tableros((0.5, 0.29, 0.14), 0.8)),
         n.puerta(9.15, 11.75, 3.1, de_tableros((0.44, 0.24, 0.12), 0.9, 4))]
    v = [(0.85, 1.75, n.piso + 0.75, n.piso + 3.0), (5.05, 5.95, n.piso + 0.75, n.piso + 3.0)]
    b = [(x - 0.55, x + 0.55, piso2 + 0.1, piso2 + 2.7) for x in (2.15, 6.35, 10.45)]

    def fachada(m, s):
        muro(m, f, 0, 12.6, -0.4, top, p + v + b, color=ROJO)
        for h in p:
            derrame(m, f, h, 0.24, "estuco", (0.8, 0.76, 0.7), c_umbral=PIEDRA)
        for h in v:  # repisón de cantera hasta el suelo
            ventana(m, f, h, 0.22, 2, 0.75, VIDRIO, (0.25, 0.14, 0.08), "estuco", (0.8, 0.76, 0.7))
            reja(m, f, h, 0.03)
            caja(m, f, h[0] - 0.2, h[1] + 0.2, -0.3, h[2] - 0.08, 0, 0.1, color=cant, caras="uUD")
            faja(m, f, h[0] - 0.26, h[1] + 0.26, h[2] - 0.12, h[2], 0.18, cant)
        for h, g in ((v[0], 0.2), (p[0], 0.2), (v[1], 0.2), (p[1], 0.2), (p[2], 0.28)):
            jambas(m, f, (h[0], h[1], h[2] if h in v else -0.3, h[3]), g, 0.09, cant, clave=False)
        for h in b:
            m.cara([f(h[0], h[2], -0.3), f(h[1], h[2], -0.3), f(h[1], h[3], -0.3), f(h[0], h[3], -0.3)], f.dir(0, 0, 1), "vidrio", (0.9, 0.9, 0.95), [(0, 0), (1, 0), (1, 1), (0, 1)])
            derrame(m, f, h, 0.3, "estuco", (0.8, 0.76, 0.7))
            if not lejos():
                x = (h[0] + h[1]) / 2
                for q in (h[0] + 0.04, x, h[1] - 0.04):
                    caja(m, f, q - 0.04, q + 0.04, h[2], h[3] - 0.5, -0.3, -0.25, "liso", MADERA, "uUD")
                caja(m, f, h[0], h[1], h[3] - 0.55, h[3] - 0.48, -0.3, -0.24, "liso", MADERA, "yYD")
                lamina(m, f, h[0] + 0.06, h[1] - 0.06, h[3] - 0.46, h[3] - 0.05, -0.2, "lona", (0.95, 0.94, 0.9))
            jambas(m, f, h, 0.22, 0.1, cant)
            balcon(m, f, h[0] - 0.55, h[1] + 0.55, piso2 + 0.1, 0.5, color=cant)
        # Entablamentos, frisos y las columnas: pareadas en los extremos.
        for u0, u1, y, k in ((0, 12.6, 4.55, 0.62), (0, 12.6, top, 1.0)):
            cornisa(m, f, u0, u1, y, k, cant, dentellon=True)
        faja(m, f, 0, 12.6, 4.02, 4.2, 0.07, cant)
        faja(m, f, 0, 12.6, 8.55, 8.68, 0.07, cant)
        for u in (0.16, 0.5, 4.22, 8.42, 12.1, 12.44):
            for y0, y1 in ((0.62, 4.05), (4.6, 8.6)):
                media_columna(m, f, u, y0, y1, 0.14, cant)
        for a, e in ((0, 0.68), (4.0, 4.44), (8.2, 8.64), (11.92, 12.6)):
            caja(m, f, a, e, -0.3, 0.64, 0, 0.3, color=cant, caras="uUYD")
            caja(m, f, a, e, 4.05, 4.62, 0, 0.3, color=cant, caras="uUyYD")
            caja(m, f, a, e, 8.6, top - 0.36, 0, 0.26, color=cant, caras="uUyD")
        letras(m, f, "ÓPTICA RIVERA", 6.35, 4.12, 0.2, 0.14, BLANCA, COPPER, 2.1)
        if not lejos():
            for k, t in enumerate("LA CASA DEL SIGLO"):
                if t != " ":
                    letras(m, f, t, 8.84, 3.95 - k * 0.165, 0.11, 0.1, (0.9, 0.88, 0.82), COPPER)
            lamina(m, f, 5.12, 5.88, 1.2, 3.1, 0.075, "cartel_a", (0.75, 0.9, 1.0))
            for u, y, r in ((4.75, 7.4, 0.1), (9.2, 6.2, 0.12), (0.95, 5.2, 0.1)):
                descarapelado(m, f, [(u, y, r)], int(u * 10))
        mufa(m, f, 12.5, 4.7, 9.9)
    n.exportar(fachada, top, 0.7)


def cantera(n, s, m, huecos, gargs):
    """Paño común de la casa de cantera de una planta: sillares, friso, cornisa y gárgolas."""
    f, L, top = n.f[0], n.ancho, TOPE_CANTERA - n.y
    muro(s, f, 0, L, -0.4, top, huecos)
    cornisa(m, f, 0, L, top, 0.7, (0.95, 0.88, 0.82), dentellon=True)
    faja(m, f, 0, L, top - 0.62, top - 0.5, 0.05, (0.9, 0.84, 0.78))
    gargolas(m, f, gargs, top - 0.75)
    return top


def dintel(m, f, h, alto=0.42, sobra=0.22):
    """Dintel de una sola piedra, apenas saliente."""
    faja(m, f, h[0] - sobra, h[1] + sobra, h[3], h[3] + alto, 0.035, (1.0, 0.93, 0.86))


def cantera_farmacia(c):
    n = c.edificio("CanteraFarmacia")
    f = n.f[0]
    p1 = n.puerta(1.5, 4.4, 3.1, de_cortina((1.35, 1.35, 1.35), 1.0))
    p2 = n.puerta(6.2, 7.6, 2.85, de_cortina((1.1, 1.08, 1.02)))

    def fachada(m, s):
        top = cantera(n, s, m, [p1, p2], (0.9, 2.5, 4.1, 5.7, 7.3, 8.6))
        for h in (p1, p2):
            derrame(m, f, h, 0.24, "cantera", PIEDRA)
            dintel(m, f, h)
        letras(m, f, "Cantera", 6.6, 4.18, 0.42, 0.05, NEGRO, "Brush Script.ttf", 1.5)
        letras(m, f, "FARMACIA", 6.9, 3.62, 0.27, 0.06, (0.06, 0.12, 0.55), "Arial Black.ttf", 1.75)
        if not lejos():
            lamina(m, f, 5.0, 5.75, 1.35, 2.75, 0.02, "cartel_b", (0.95, 0.95, 0.95))
            letras(m, f, "41", 4.75, 3.5, 0.13, 0.01, (0.1, 0.1, 0.3))
        medidor(m, f, 8.3, 1.8)
    n.exportar(fachada, TOPE_CANTERA - n.y)


def cantera_libreria(c):
    n = c.edificio("CanteraLibreria")
    f = n.f[0]
    porton = n.puerta(1.0, 2.8, 3.2, de_tableros((0.3, 0.14, 0.075), 0.75, 4))
    verde = (0.03, 0.2, 0.1)
    p1 = n.puerta(4.5, 5.9, 2.9, de_tablas(verde))
    p2 = n.puerta(6.9, 8.3, 2.9, de_tablas(verde))

    def fachada(m, s):
        cantera(n, s, m, [porton, p1, p2], (0.5, 2.1, 3.6, 5.1, 6.7, 8.2, 9.2))
        derrame(m, f, porton, 0.24, "cantera", PIEDRA)
        portada(m, f, porton, 0.26, 0.1, 0.34, color=(0.97, 0.9, 0.84))
        for h in (p1, p2):
            derrame(m, f, h, 0.24, "cantera", PIEDRA)
        if not lejos():  # cartela tallada sobre el portón
            P.torno(m, [(0.05, 0), (0.2, 0.08), (0.24, 0.24), (0.16, 0.4), (0.0, 0.46)], 8, "cantera", (0.85, 0.78, 0.72), c=f(1.9, 3.95, 0.12))
        farol(m, f, 1.9, 4.75)
        # Toldo de franjas azules y grises.
        a, b, k = 3.9, 8.9, 14
        for i in range(k):
            toldo(m, f, a + (b - a) * i / k, a + (b - a) * (i + 1) / k, 2.55, 0.95, 1.05, (0.12, 0.22, 0.42) if i % 2 == 0 else (0.16, 0.19, 0.2), 0.2, brazos=False, lados=(i == 0, i == k - 1))
        if not lejos():
            P.tubo(m, [f(a, 2.5, 1.0), f(b, 2.5, 1.0)], 0.018, 5, "aluminio")
            for u in (a + 0.1, (a + b) / 2, b - 0.1):
                P.tubo(m, [f(u, 2.2, 0.03), f(u, 2.5, 1.0)], 0.016, 4, "aluminio")
        cartel(m, f, 5.0, 8.2, 3.85, 4.55, (0.62, 0.53, 0.16), [("LIBRERÍA  CULTURA", 0.5, 0.5, 0.34, (0.1, 0.09, 0.05), "DIN Condensed Bold.ttf", 2.8)], 0.06, (0.4, 0.35, 0.2))
        if not lejos():
            letras(m, f, "33", 3.35, 2.75, 0.12, 0.01, (0.1, 0.1, 0.3))
    n.exportar(fachada, TOPE_CANTERA - n.y)


def cantera_helados(c):
    n = c.edificio("CanteraHelados")
    f = n.f[0]
    aluminio = (0.85, 0.85, 0.83)
    p1, p2 = n.puerta(0.9, 2.2, 2.9, de_vidrio(aluminio, 1)), n.puerta(3.0, 4.3, 2.9, de_vidrio(aluminio, 1))
    azul = (0.015, 0.03, 0.42)
    p3, p4 = n.puerta(5.9, 7.0, 2.75, de_tableros(azul, 0.3, 3)), n.puerta(7.75, 8.85, 2.75, de_tableros(azul, 0.3, 3))

    def fachada(m, s):
        cantera(n, s, m, [p1, p2, p3, p4], (0.5, 2.0, 3.5, 5.0, 6.5, 8.0, 9.3))
        for h in (p1, p2, p3, p4):
            derrame(m, f, h, 0.24, "cantera", PIEDRA)
        for h in (p3, p4):
            dintel(m, f, h, 0.36, 0.14)
        a, b, y0, y1 = 0.75, 4.45, 3.3, 4.25
        cartel(m, f, a, b, y0, y1, (0.85, 0.42, 0.08), d=0.12)
        for i in range(0, 12, 2):  # franjas azules
            m.plano(lambda u, y: f(u, y, 0.124), a + (b - a) * i / 12, a + (b - a) * (i + 1) / 12, y0 + 0.2, y1, f.dir(0, 0, 1), "liso", (0.1, 0.3, 0.75))
        m.plano(lambda u, y: f(u, y, 0.126), a, b, y0, y0 + 0.2, f.dir(0, 0, 1), "liso", (0.08, 0.26, 0.7))
        letras(m, f, "HELADOS · DONAS · CAFÉ", (a + b) / 2, y0 + 0.1, 0.09, 0.13, BLANCA)
        cartel(m, f, 1.95, 3.25, 3.42, 4.32, (0.95, 0.94, 0.9), [("Dolfi", 0.5, 0.45, 0.4, (0.05, 0.1, 0.45), "Arial Rounded Bold.ttf", 1.05)], 0.17, (0.05, 0.1, 0.45))
        cartel(m, f, 6.7, 8.1, 3.5, 4.3, (0.07, 0.07, 0.075), [("Dulcería", 0.36, 0.75, 0.14, (0.8, 0.8, 0.78), "Brush Script.ttf"), ("ROBLES", 0.5, 0.36, 0.24, (0.85, 0.55, 0.12), COPPER)], 0.06)
        if not lejos():
            for u in (7.1, 8.95):
                lamina(m, f, u, u + 0.55, 1.75, 2.5, 0.015, "cartel_b", (1.0, 0.92, 0.5))
        mufa(m, f, 5.1, 3.0, 6.2)
    n.exportar(fachada, TOPE_CANTERA - n.y)


def farmacia_tapatia(c):
    """Esquina alta de estuco arena: arcos de cantera abajo, ventanales con celosía y nicho de concha."""
    n = c.edificio("FarmaciaTapatia", frentes=(0, 1, 2), alto=3.5)
    f, g, k, top = n.f[0], n.f[1], n.f[2], 12.6
    arena, tono = (0.72, 0.56, 0.38), (1.0, 0.86, 0.72)
    a1 = n.puerta(0.9, 3.7, 3.2, de_vidrio((0.8, 0.8, 0.78), 3))
    a2 = n.puerta(4.9, 7.7, 3.2, de_vidrio((0.8, 0.8, 0.78), 3, (0.75, 0.8, 0.85)))
    lado = n.puerta(2.2, 4.6, 2.6, de_vidrio(ALUMINIO, 3), lado=2)
    altas = [(1.5, 3.1, 5.9, 9.9), (5.7, 7.3, 5.9, 9.9)]

    def fachada(m, s):
        muro(m, f, 0, f.largo, -0.4, top, [a1, a2] + altas, color=arena)
        muro(m, g, 0, g.largo, -0.5, top, [(1.7, 3.3, 5.9, 9.9)], color=arena)
        cel = [(1.2, 2.2, 4.6, 5.4), (5.0, 6.6, 6.6, 8.2)]
        muro(m, k, 0, k.largo, -0.9, top, [lado] + cel, color=arena)
        for h in (a1, a2):
            arco(m, f, h, "estuco", arena, c_marco=tono, marco=0.3)
        derrame(m, k, lado, 0.24, "estuco", arena)
        for q, hs in ((f, altas), (g, [(1.7, 3.3, 5.9, 9.9)]), (k, cel)):
            for h in hs:
                derrame(m, q, h, 0.25, "estuco", arena)
                q_ = q
                m.plano(lambda u, y: q_(u, y, -0.25), h[0], h[1], h[2], h[3], q.dir(0, 0, 1), "celosia", (0.5, 0.36, 0.26))
                if h[3] > 9:
                    jambas(m, q, h, 0.24, 0.09, tono, clave=False)
                    faja(m, q, h[0] - 0.36, h[1] + 0.36, h[2] - 0.22, h[2], 0.18, tono)
                    faja(m, q, h[0], h[1], (h[2] + h[3]) / 2 - 0.14, (h[2] + h[3]) / 2 + 0.14, 0.05, tono)
        # Nicho de concha y farol en la ochava.
        P.vano_arco(m, g, 2.5, 1.35, 0.8, 1.5, "cantera", 0.16, 0.1, color=tono, tinte=(0.42, 0.34, 0.28))
        if not lejos():
            for i in range(7):
                t = math.pi * (i + 0.5) / 7
                P.tubo(m, [g(2.5, 2.45, 0.05), g(2.5 + 0.34 * math.cos(t), 2.45 + 0.34 * math.sin(t), 0.06)], [0.02, 0.05], 5, "cantera", tono)
        farol(m, g, 4.3, 4.0)
        rojo = (0.62, 0.02, 0.03)
        cartel(m, f, 0.15, 8.6, 3.95, 4.75, (0.93, 0.92, 0.88), [("FARMACIA TAPATÍA", 0.5, 0.5, 0.5, rojo, "Arial Black.ttf", 7.6)], 0.3, (0.4, 0.42, 0.45))
        cartel(m, f, 0.3, 2.3, 4.85, 5.12, (0.12, 0.32, 0.6), [("ABIERTO DÍA Y NOCHE", 0.5, 0.5, 0.13, BLANCA)], 0.1)
        # Anuncio redondo en bandera sobre el centro.
        u0, y0, r, z = 4.4, 7.6, 1.15, 24 if not lejos() else 12
        aro = [(math.cos(2 * math.pi * i / z), math.sin(2 * math.pi * i / z)) for i in range(z)]
        m.cara([f(u0 + r * x, y0 + r * y, 0.3) for x, y in aro], f.dir(0, 0, 1), "liso", (0.9, 0.92, 0.95), [(0.3, 0.3)] * z)
        m.cara([f(u0 + r * 0.9 * x, y0 + r * 0.9 * y, 0.31) for x, y in aro], f.dir(0, 0, 1), "liso", (0.08, 0.3, 0.62), [(0.3, 0.3)] * z)
        for p, q in zip(aro, aro[1:] + aro[:1]):
            m.cara([f(u0 + r * p[0], y0 + r * p[1], 0), f(u0 + r * q[0], y0 + r * q[1], 0), f(u0 + r * q[0], y0 + r * q[1], 0.3), f(u0 + r * p[0], y0 + r * p[1], 0.3)], f.dir(p[0], p[1], 0), "aluminio")
        letras(m, f, "FT", u0, y0 + 0.2, 0.75, 0.32, (0.92, 0.94, 0.96), COPPER, 1.15)
        letras(m, f, "TAPATÍA", u0, y0 - 0.5, 0.22, 0.32, (0.92, 0.94, 0.96), ancho=1.2)
        letras(m, f, "Súper", u0 + 0.1, 5.75, 0.34, 0.06, rojo, "Arial Bold Italic.ttf")
        letras(m, f, "Farmacia", u0 + 0.1, 5.32, 0.34, 0.06, (0.08, 0.22, 0.6), "Arial Bold Italic.ttf")
        toldo(m, k, 1.9, 4.9, 2.75, 0.7, 0.9, (0.03, 0.06, 0.25), 0.25)
        for q in (f, g, k):
            cornisa(m, q, 0, q.largo, top, 1.0, tono)
        descarapelado(m, k, [(7.2, 3.5, 0.5), (1.0, 9.0, 0.45), (6.0, 10.5, 0.6)], 31)
        if not lejos():
            lamina(m, f, 3.95, 4.55, 1.2, 2.0, 0.02, "cartel_a", (0.8, 0.9, 1))
    n.exportar(fachada, top, 0.8)


# ==================================================================== acera poniente
def esquina_cristal(c):
    """Comercio moderno de la esquina con Riva Palacio: cristal, marquesina blanca y lámina azul."""
    n = c.edificio("EsquinaCristal", frentes=(0, 3, 4), alto=3.2)
    top, gris = 7.9, (0.62, 0.57, 0.5)
    p = n.puerta(1.6, 4.4, 2.75, de_vidrio(ALUMINIO, 3))
    q = n.puerta(1.0, 5.7, 2.75, de_vidrio(ALUMINIO, 4, (0.6, 0.12, 0.12)), lado=4)

    def fachada(m, s):
        for lado, hs in ((0, [p]), (4, [q]), (3, [])):
            f = n.f[lado]
            L = f.largo
            muro(m, f, 0, L, -0.9, 3.5, hs, color=gris, reg="concreto")
            for h in hs:
                derrame(m, f, h, 0.24, "concreto", gris)
            caja(m, f, 0, L, 3.4, 4.35, 0, 0.75, "estuco", (0.98, 0.97, 0.95), "uUyYD")
            vent = [(0.5, L - 0.5, 4.75, 5.7)]
            muro(m, f, 0, L, 4.35, top, vent, color=(0.05, 0.16, 0.36), reg="cortina")
            ventana(m, f, vent[0], 0.15, 3, None, VIDRIO, (0.8, 0.8, 0.8), "cortina", (0.05, 0.16, 0.36))
            caja(m, f, 0, L, top - 0.15, top, 0, 0.1, "liso", (0.04, 0.12, 0.28), "uUyYD")
        f = n.f[4]
        cartel(m, f, 1.2, 5.4, 5.95, 7.35, (0.9, 0.92, 0.94), [("CÁMARA DE COMERCIO", 0.5, 0.3, 0.24, (0.05, 0.14, 0.4), "DIN Condensed Bold.ttf", 3.4)], 0.12)
        for a, b in (((2.4, 6.75), (3.3, 7.2)), ((3.3, 7.2), (4.2, 6.75))):  # techo a dos aguas del logotipo
            m.cara([f(a[0], a[1], 0.127), f(b[0], b[1], 0.127), f(b[0], b[1] - 0.16, 0.127), f(a[0], a[1] - 0.16, 0.127)], f.dir(0, 0, 1), "liso", (0.1, 0.35, 0.7), [(0.3, 0.3)] * 4)
        letras(m, f, "CALZADO ANDARIEGO", 3.35, 3.87, 0.32, 0.76, (0.12, 0.11, 0.1), "Arial Bold.ttf", 4.2)
        letras(m, n.f[0], "ANDARIEGO", 2.5, 3.87, 0.32, 0.76, (0.12, 0.11, 0.1), "Arial Bold.ttf", 3.0)
    n.exportar(fachada, top)


def optica_medica(c):
    n = c.edificio("OpticaMedica")
    f, top, nar = n.f[0], 9.8, (0.66, 0.24, 0.07)
    p = n.puerta(0.85, 4.1, 2.6, de_cortina((1.15, 1.05, 0.85)))

    def fachada(m, s):
        vent = [(0.35, 4.65, 7.2, 8.3)]
        muro(m, f, 0, 5, -0.4, top, [p] + vent, color=nar)
        derrame(m, f, p, 0.24, "estuco", nar)
        ventana(m, f, vent[0], 0.15, 3, None, (0.5, 0.5, 0.55), NEGRO, "estuco", nar)
        azul = (0.05, 0.22, 0.5)
        cartel(m, f, 0.0, 4.85, 3.5, 4.55, (0.75, 0.84, 0.92), [("ÓPTICA MÉDICA", 0.42, 0.66, 0.4, BLANCA, "Arial Black.ttf", 3.7), ("EXAMEN DE LA VISTA", 0.4, 0.2, 0.17, azul)], 0.3, azul)
        m.plano(lambda u, y: f(u, y, 0.303), 0.04, 4.0, 3.82, 4.5, f.dir(0, 0, 1), "liso", azul)
        cartel(m, f, 0.25, 4.6, 4.75, 5.6, (0.12, 0.3, 0.52), [("ESTILISMO · INFORMÁTICA", 0.55, 0.68, 0.22, BLANCA, "Arial Bold.ttf", 3.2), ("INSTITUTO DEL BAJÍO", 0.55, 0.25, 0.2, (0.9, 0.75, 0.2), "Arial Bold.ttf", 2.8)], 0.06)
        cartel(m, f, 0.4, 4.9, 5.9, 6.95, (0.88, 0.88, 0.9), [("GRUPO EDUCATIVO", 0.45, 0.72, 0.28, (0.05, 0.14, 0.45), "Arial Black.ttf", 3.2), ("¡INSCRIPCIONES ABIERTAS!", 0.45, 0.36, 0.16, (0.65, 0.04, 0.05))], 0.1)
        letras(m, f, "ABOGADOS", 2.5, 7.75, 0.34, -0.1, (0.75, 0.58, 0.2), COPPER, 1.9)
        toldo(m, f, 0.6, 4.4, 2.65, 0.7, 0.75, (0.07, 0.065, 0.06), 0.1, curvo=True)
        caja(m, f, 0, 5, top - 0.2, top, 0, 0.08, "estuco", nar, "uUyYD")
    n.exportar(fachada, top)


def local_gris(c):
    n = c.edificio("LocalGris")
    f, top = n.f[0], 5.7
    p = n.puerta(0.85, 2.85, 2.6, de_cortina((0.8, 0.8, 0.82), 0.5))

    def fachada(m, s):
        muro(m, f, 0, 3.6, -0.4, top, [p], [(-0.4, 3.05, (0.42, 0.42, 0.45))], (0.86, 0.81, 0.72), desfase=(1.1, 0.4))
        derrame(m, f, p, 0.24, "estuco", (0.42, 0.42, 0.45))
        tejadillo(m, f, 0.1, 3.6, 3.12)
        caja(m, f, 1.75, 2.45, 4.15, 4.6, 0, 0.02, "estuco", (0.75, 0.7, 0.6), "uUyYD")
        cornisa(m, f, 0, 3.6, top, 0.45, (0.8, 0.72, 0.64))
        descarapelado(m, f, [(0.4, 0.5, 0.25), (3.2, 3.9, 0.2), (0.5, 5.0, 0.3)], 11)
        medidor(m, f, 0.4, 1.7)
    n.exportar(fachada, top)


def local_rosa(c):
    n = c.edificio("LocalRosa")
    f, top, rosa = n.f[0], 5.65, (0.8, 0.27, 0.45)
    p = n.puerta(0.65, 2.75, 2.65, de_cortina((1.1, 0.7, 0.85)))

    def fachada(m, s):
        muro(m, f, 0, 3.4, -0.4, top, [p], color=rosa, desfase=(0.5, 1.9))
        derrame(m, f, p, 0.24, "estuco", rosa)
        tejadillo(m, f, 0, 3.4, 3.12, 0.5)
        lamina(m, f, 0.45, 3.05, 3.5, 4.6, 0.2, "lona", (0.92, 0.9, 0.86))
        caja(m, f, 0.4, 3.1, 3.45, 4.65, 0, 0.19, "aluminio", (0.8, 0.8, 0.8), "uUyY")
        letras(m, f, "REGALOS KARI", 1.75, 4.05, 0.28, 0.21, (0.62, 0.1, 0.3), "Chalkboard.ttc", 2.1)
        cornisa(m, f, 0, 3.4, top, 0.45, (0.8, 0.66, 0.62))
        if not lejos():
            for k, t in enumerate(("PELUCHES", "BISUTERÍA", "ENVOLTURAS")):
                letras(m, f, t, 0.33, 2.6 - k * 0.22, 0.08, 0.008, BLANCA)
        descarapelado(m, f, [(3.1, 0.5, 0.2), (0.2, 4.9, 0.18)], 12)
    n.exportar(fachada, top)


def articulos_religiosos(c):
    n = c.edificio("ArticulosReligiosos")
    f, top = n.f[0], 5.75
    puerta = n.puerta(0.75, 1.85, 2.85, de_tablas((0.3, 0.05, 0.045)))
    claro = n.puerta(3.4, 5.3, 2.55, de_cortina((1.1, 1.08, 1.05)))

    def fachada(m, s):
        crema, cal = (0.85, 0.76, 0.66), (0.97, 0.96, 0.95)
        muro(m, f, 0, 2.5, -0.4, top, [puerta], color=crema, desfase=(2.4, 0.8))
        muro(m, f, 2.5, 6, -0.4, top, [claro], color=cal)
        derrame(m, f, puerta, 0.24, "estuco", crema)
        derrame(m, f, claro, 0.24, "estuco", cal)
        portada(m, f, puerta, 0.22, 0.08, 0.3, color=(0.95, 0.88, 0.8))
        farol(m, f, 2.6, 4.75)
        letras(m, f, "ARTÍCULOS", 3.95, 4.6, 0.34, 0.006, NEGRO, "Arial Black.ttf", 1.75)
        letras(m, f, "RELIGIOSOS", 3.95, 4.17, 0.34, 0.006, NEGRO, "Arial Black.ttf", 1.95)
        letras(m, f, "SAN JOSÉ", 5.4, 4.4, 0.22, 0.006, NEGRO, "Arial Bold Italic.ttf", 0.8)
        for i in range(9):
            toldo(m, f, 2.9 + i * 0.3, 3.2 + i * 0.3, 2.6, 0.6, 0.8, (0.04, 0.05, 0.05) if i % 2 == 0 else (0.75, 0.75, 0.72), 0.16, brazos=False, lados=(i == 0, i == 8))
        caja(m, f, 2.85, 5.65, 3.2, 3.28, 0, 0.14, "concreto", caras="uUyYD")
        cornisa(m, f, 0, 6, top, 0.5, (0.78, 0.68, 0.6))
        descarapelado(m, f, [(0.35, 0.5, 0.3), (2.2, 3.9, 0.25), (1.4, 4.7, 0.35), (5.7, 0.5, 0.2)], 13)
        medidor(m, f, 2.3, 1.75)
        if not lejos():
            lamina(m, f, 0.1, 0.45, 1.3, 1.8, 0.01, "cartel_a")
    n.exportar(fachada, top)


def torre_amarilla(c):
    """Edificio angosto de oficinas: cuatro pisos de cancel corrido con parteluces amarillos."""
    n = c.edificio("TorreAmarilla")
    f, top = n.f[0], 15.6
    p = n.puerta(0.5, 3.5, 2.6, de_cortina((1.25, 1.25, 1.25)))

    def fachada(m, s):
        gris = (0.72, 0.71, 0.69)
        vent = [(0.35, 3.65, y, y + 1.45) for y in (4.5, 7.35, 10.2, 13.05)]
        muro(m, f, 0, 4, -0.4, top, [p] + vent, [(-0.4, 0.6, (0.04, 0.08, 0.28))], gris, "concreto")
        derrame(m, f, p, 0.24, "concreto", gris)
        for i, h in enumerate(vent):
            ventana(m, f, h, 0.14, 4, None, (1.2, 1.25, 1.3), (0.75, 0.75, 0.74), "concreto", gris)
            if not lejos():  # persianas
                a = 0.4 + 0.82 * (i % 3)
                m.cara([f(a, h[2] + 0.1, -0.13), f(a + 0.75, h[2] + 0.1, -0.13), f(a + 0.75, h[3] - 0.05, -0.13), f(a, h[3] - 0.05, -0.13)], f.dir(0, 0, 1), "persiana", (1.1, 1.1, 1.05), [(0, 0), (1, 0), (1, 1), (0, 1)])
        for u in (0.18, 1.42, 2.6, 3.82):
            caja(m, f, u - 0.05, u + 0.05, 4.0, top, 0, 0.14, "liso", (0.6, 0.44, 0.1), "uUyYD")
        cartel(m, f, 0.1, 3.9, 3.05, 3.95, (0.8, 0.66, 0.06), [("PUMARI", 0.36, 0.5, 0.42, NEGRO, "Arial Black.ttf", 1.9)], 0.28, (0.5, 0.4, 0.05))
        m.cara([f(2.75, 3.3, 0.288), f(3.6, 3.3, 0.288), f(3.3, 3.75, 0.288)], f.dir(0, 0, 1), "liso", NEGRO, [(0.3, 0.3)] * 3)
        cartel(m, f, 1.5, 3.75, 4.55, 5.5, (0.03, 0.05, 0.08), [("ABOGADOS", 0.5, 0.45, 0.28, (0.72, 0.56, 0.2), COPPER, 1.7)], 0.05)
        caja(m, f, 0, 4, top - 0.35, top, 0, 0.1, "concreto", (1.1, 1.1, 1.08), "uUyYD")
        tinaco(m, f, 2, -4, top - 0.5)
    n.exportar(fachada, top)


def casona_del_banco(c):
    """Casona porfiriana de la esquina de la plaza: sillería abajo, balcones, pilastras almohadilladas y balaustrada."""
    n = c.edificio("CasonaDelBanco", frentes=(0, 1, 2), alto=3.6)
    f, g, k = n.f[:3]
    top, piso2 = 9.7, 4.95
    cant, cal = (1.0, 0.9, 0.82), (0.92, 0.84, 0.8)
    paso = (f.largo - 3.7) / 5
    ejes = [1.9] + [3.7 + paso * (i + 0.5) for i in range(5)]
    cortes = [0.22, 3.7, *[3.7 + paso * i for i in range(1, 5)], f.largo - 0.22]
    zaguan = n.puerta(0.75, 3.05, 3.4, de_tableros((0.2, 0.11, 0.07), 0.0, 4))
    bancoch = n.puerta(1.55, 4.15, 2.75, de_vidrio(ALUMINIO, 3, (0.55, 0.6, 0.65)), lado=1)
    arcos = [(x - 1.05, x + 1.05, 1.25, 3.35) for x in ejes[1:4]]
    esc = [(x - paso / 2 + 0.3, x + paso / 2 - 0.3, 0.75, 3.2) for x in ejes[4:]]
    esc2 = [(1.0, 4.0, 0.75, 3.2)]

    def fachada(m, s):
        bajos = [(f, [zaguan] + arcos + esc, ejes, cortes), (g, [bancoch], [], [0.2, g.largo - 0.2]), (k, esc2, [3.2], [0.2, k.largo - 0.25])]
        for q, hs, balc, pil in bajos:
            L = q.largo
            muro(s, q, 0, L, -0.9, 4.6, hs)
            altos = [(x - 0.6, x + 0.6, piso2 + 0.1, piso2 + 2.75) for x in balc] + ([(g.largo / 2 - 0.65, g.largo / 2 + 0.65, piso2 + 0.2, piso2 + 2.9)] if q is g else [])
            muro(m, q, 0, L, 4.6, top - 0.5, altos, color=cal)
            faja(m, q, 0, L, -0.3, 0.5, 0.07, (0.85, 0.82, 0.8))
            cornisa(m, q, 0, L, 4.95, 0.8, cant)
            faja(m, q, 0, L, 6.75, 6.9, 0.04, cant)
            faja(m, q, 0, L, 8.35, 8.5, 0.05, cant)
            cornisa(m, q, 0, L, top, 1.15, cant, dentellon=True)
            for u in pil:  # pilastras almohadilladas de la planta alta
                pilastra(m, q, u, 0.4, 4.95, top - 0.4, 0.1, cant, 0.3, 0.45)
                if not lejos():
                    for j in range(5):
                        caja(m, q, u - 0.26, u + 0.26, 5.4 + j * 0.62, 5.7 + j * 0.62, 0, 0.13, color=[(0.93 + 0.03 * (j % 3)) * x for x in cant], caras="uUyYD")
            balaustres(m, q, 0.1, L - 0.1, top, cant, paso if q is f else 4.0)
            for x in balc:
                vano_porfiriano(m, q, x, piso2, cant, cal)
        arco(m, f, zaguan, "silleria", flecha=0.75, marco=0, muro_=s, c_marco=cant)
        derrame(m, f, zaguan[:3] + (zaguan[3] - 0.75,), 0.3, "cantera", cant)
        for h in arcos:
            arco(m, f, h, "silleria", flecha=0.32, marco=0, muro_=s, c_marco=cant)
            m.plano(lambda u, y: f(u, y, -0.22), h[0], h[1], h[2], h[3], f.dir(0, 0, 1), "persiana", (0.55, 0.75, 0.72))
            for a, e in ((h[0], 1), (h[1], -1)):
                m.plano(lambda w, y: f(a, y, -w), 0, 0.22, h[2], h[3] - 0.3, f.dir(e, 0, 0), "cantera", (0.8, 0.74, 0.68))
            m.plano(lambda u, w: f(u, h[2], -w), h[0], h[1], 0, 0.22, f.dir(0, 1, 0), "cantera", cant)
            reja(m, f, (h[0] - 0.04, h[1] + 0.04, h[2] - 0.05, h[3] - 0.02), 0.05)
            x = (h[0] + h[1]) / 2
            if not lejos():  # dovelas en abanico hasta la cornisa
                for t, w in ((0, 0.16), (-0.75, 0.1), (0.75, 0.1), (-1.25, 0.1), (1.25, 0.1)):
                    caja(m, f, x + t - w, x + t + w, h[3] - (0.1 if not t else 0.02), 4.5 - abs(t) * 0.35, 0, 0.05 if t else 0.09, color=cant, caras="uUyYD")
            faja(m, f, h[0] - 0.2, h[1] + 0.2, h[2] - 0.16, h[2] - 0.04, 0.1, cant)
        for q, hs in ((f, esc), (k, esc2)):  # escaparates del banco y visera de lámina
            for h in hs:
                ventana(m, q, h, 0.2, 3, 0.88, (1.3, 1.45, 1.6), (0.7, 0.7, 0.7), "cantera", cant)
                m.plano(lambda u, y: q(u, y, -0.19), h[0] + 0.03, h[1] - 0.03, h[2] + 0.75, h[2] + 1.25, q.dir(0, 0, 1), "liso", (0.5, 0.56, 0.62))
                caja(m, q, h[0] - 0.15, h[1] + 0.15, 3.35, 3.62, 0, 0.22, "cortina", (0.5, 0.42, 0.38), "uUyYD")
                letras(m, q, "BDL", h[1] - 0.7, h[3] - 0.65, 0.26, -0.185, (0.85, 0.88, 0.9), "Arial Black.ttf")
        # Ochava: entrada del banco con losa volada y ventana de medio punto.
        derrame(m, g, bancoch, 0.24, "cantera", cant)
        caja(m, g, 0.9, g.largo - 0.9, 3.75, 3.95, 0, 0.6, color=cant, caras="uUyYD")
        letras(m, g, "BANCO DEL LERMA", g.largo / 2, 3.42, 0.28, 0.04, (0.9, 0.92, 0.95), "Arial Bold.ttf", 2.7)
        x = g.largo / 2
        h = (x - 0.65, x + 0.65, piso2 + 0.2, piso2 + 2.9)
        m.plano(lambda u, y: g(u, y, -0.25), h[0], h[1], h[2], h[3], g.dir(0, 0, 1), "vidrio", (1.6, 1.9, 2.1))
        derrame(m, g, h, 0.25, "estuco", cal)
        arco(m, g, h, "estuco", cal, None, 0.24, 0.1, cant, n=10)
        balcon(m, g, x - 1.2, x + 1.2, piso2 + 0.1, 0.5, color=cant)
        # Cúpula de la esquina, retranqueada en la azotea.
        P.torno(m, [(1.75, 0), (1.75, 1.1), (1.9, 1.15), (1.9, 1.3), (1.6, 2.1), (1.0, 2.8), (0.35, 3.15), (0.2, 3.2), (0.2, 3.6), (0, 3.9)], 16, "estuco", (0.8, 0.79, 0.77), c=f(f.largo - 1.2, top - 0.5, -4.6))
        farol(m, f, 3.75, 4.4)
        if not lejos():
            lamina(m, f, ejes[3] - 2.3, ejes[3] - 1.75, 2.7, 3.0, 0.02, "cartel_a", (1, 1, 1))
            lamina(m, f, f.largo - 0.95, f.largo - 0.25, 2.75, 2.95, 0.02, "liso", (0.9, 0.9, 0.88))
            letras(m, f, "AV. HIDALGO", f.largo - 0.6, 2.85, 0.08, 0.026, NEGRO)
    n.exportar(fachada, top, 0.5)


RECETAS = {"FarmaciaPlaza": farmacia_plaza, "CasaDelSiglo": casa_del_siglo, "CanteraFarmacia": cantera_farmacia, "CanteraLibreria": cantera_libreria, "CanteraHelados": cantera_helados,
           "FarmaciaTapatia": farmacia_tapatia, "EsquinaCristal": esquina_cristal, "OpticaMedica": optica_medica, "LocalGris": local_gris, "LocalRosa": local_rosa,
           "ArticulosReligiosos": articulos_religiosos, "TorreAmarilla": torre_amarilla, "CasonaDelBanco": casona_del_banco, "Mobiliario": mobiliario}

if __name__ == "__main__":
    Calle("hidalgo").construir(RECETAS)
