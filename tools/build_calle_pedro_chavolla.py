"""Calle pedro_chavolla: Pedro Chavolla, de la plaza a Guillermo Prieto. Referencias: refs/calles/03_pedro_chavolla.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_pedro_chavolla.py [-- CasaRosada ...]

Acera noroeste (Block_Centro_05), desde la plaza: la casona roja en cinco módulos, Lenceria, CasaNacar, CasaPorton,
CasaVerdePatio, CasaVerdeMuro y CasaRosada. Acera sureste (Block_Centro_11), desde Nicolás Bravo: BancoAlborada,
TiendaZaguan, TiendaVitrinas y FarmaciaCostado, que sigue a FarmaciaPlaza (calle hidalgo).
Las marcas son ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_kit import *

BLANCA, CAL = (1.0, 1.0, 1.0), (0.97, 0.96, 0.95)
ROJA, CANT = (0.52, 0.135, 0.095), (0.95, 0.86, 0.76)
PARDO = (0.5, 0.37, 0.27)
NEGRITA = "Arial Bold.ttf"
CORTINA = (1.2, 1.19, 1.16)
# Cota del remate de cada módulo de la casona: baja por escalones con la calle.
TOPE = {"CasonaRojaPortal": 19.4, "CasonaRojaReja": 19.4, "CasonaRojaCaja": 18.85, "CasonaRojaFonda": 18.85,
        "CasonaRojaInfantil": 18.25, "Lenceria": 18.25, "CasaNacar": 17.95, "CasaPorton": 17.95}


# ==================================================================== acera noroeste: la casona roja
def rojo(n, m, huecos, semilla, manchas=(), color=ROJA, remate=True):
    """Muro, marcos de cantera y cornisa comunes. huecos: puertas y ventanas con su marco."""
    f, L, top = n.f[0], n.ancho, TOPE[n.nombre] - n.y
    muro(m, f, 0, L, n.bajo, top, huecos, color=color, desfase=(semilla * 0.7 % 4, 0))
    for h in huecos:
        derrame(m, f, h, 0.24, "cantera", CANT)
        portada(m, f, h, 0.24, 0.09, 0.3, color=CANT)
    if remate:
        cornisa(m, f, 0, L, top, 0.7, (0.78, 0.62, 0.52))
    else:
        caja(m, f, 0, L, top - 0.14, top, 0, 0.06, color=(0.78, 0.62, 0.52), caras="uUyD")
    libre = lambda q: not any(h[0] - 0.3 - q[2] < q[0] < h[1] + 0.3 + q[2] and q[1] < h[3] + 0.7 + q[2] for h in huecos)
    descarapelado(m, f, [q for q in manchas if libre(q)], semilla)
    descarapelado(m, f, [q for q in ((L * 0.3, top - 0.9, 0.3), (L * 0.8, top - 0.7, 0.24), (L * 0.55, 0.35, 0.22), (L * 0.12, 0.4, 0.2)) if libre(q)], semilla + 1, "estuco", (0.9, 0.66, 0.58), 0.003)
    return f, L, top


def ventana_colonial(m, f, h, color=(0.3, 0.15, 0.09), panza=False):
    """Ventana de madera con reja y poyo de cantera."""
    hojas_puerta(m, f, h, -0.22, "tablas", color)
    reja(m, f, (h[0] - 0.05, h[1] + 0.05, h[2], h[3] + 0.05), 0.12 if panza else 0.05, 0.11)
    faja(m, f, h[0] - 0.36, h[1] + 0.36, h[2] - 0.18, h[2], 0.2 if panza else 0.16, CANT)


def cables(m, f, L, y):
    """Cables grapados al muro."""
    if not lejos():
        for k in range(3):
            P.tubo(m, [f(u, y + 0.08 * k + 0.05 * math.sin(u * 1.7 + k), 0.02) for u in np.linspace(0.1, L - 0.1, 14)], 0.009, 3, "liso", NEGRO)


def casona_roja_portal(c):
    """Arranca en la ochava junto al portal noreste."""
    n = c.edificio("CasonaRojaPortal", frentes=(0, 3))
    p1 = n.puerta(0.95, 2.0, 2.75, de_tableros((0.4, 0.22, 0.12), 0.5, 3))
    v = (3.1, 4.1, n.piso + 0.75, n.piso + 2.7)
    p2 = n.puerta(5.3, 6.4, 2.75, de_tableros((0.46, 0.28, 0.16), 0.5, 3))

    def fachada(m, s):
        f, L, top = rojo(n, m, [p1, v, p2], 3, [(8.6, 1.0, 0.26), (9.6, 1.35, 0.12), (7.2, 2.5, 0.2)])
        ventana(m, f, v, 0.2, 2, None, VIDRIO, (0.3, 0.16, 0.1), "cantera", CANT)
        g = n.f[3]
        muro(m, g, 0, g.largo, n.bajo, top, color=ROJA, desfase=(1.1, 0))
        cornisa(m, g, 0, g.largo, top, 0.7, (0.78, 0.62, 0.52))
        cables(m, f, L, 4.5)
        if not lejos():  # registro eléctrico
            caja(m, f, 8.9, 9.5, 1.45, 2.2, 0, 0.06, "aluminio", (0.3, 0.29, 0.27), "uUyYD")
        lamina(m, g, 2.2, 3.1, 2.75, 2.95, 0.02, "liso", (0.9, 0.9, 0.88))
        letras(m, g, "PEDRO CHAVOLLA", 2.65, 2.85, 0.075, 0.026, NEGRO, ancho=0.78)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


def casona_roja_reja(c):
    n = c.edificio("CasonaRojaReja")
    v = (2.9, 4.5, n.piso + 0.6, n.piso + 2.95)
    p = n.puerta(7.5, 8.9, 2.95, de_reja())

    def fachada(m, s):
        f, L, top = rojo(n, m, [v, p], 5, [(6.2, 0.6, 0.2), (9.7, 1.4, 0.24), (1.2, 0.8, 0.16)])
        ventana_colonial(m, f, v, panza=True)
        cables(m, f, L, 4.4)
        letras(m, f, "21 A", 6.95, 2.9, 0.15, 0.012, NEGRO)
        mufa(m, f, 1.0, 2.6, top)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


def casona_roja_caja(c):
    n = c.edificio("CasonaRojaCaja")
    p1 = n.puerta(2.4, 3.9, 2.85, de_reja())
    v = (5.7, 7.1, n.piso + 0.6, n.piso + 2.85)
    p2 = n.puerta(8.2, 9.6, 2.85, de_reja())
    azul, cielo = (0.03, 0.07, 0.26), (0.05, 0.17, 0.5)

    def fachada(m, s):
        f, L, top = rojo(n, m, [p1, v, p2], 7, [(0.8, 1.1, 0.2), (4.8, 0.6, 0.2), (7.7, 1.5, 0.12)])
        ventana_colonial(m, f, v)
        farol(m, f, 0.9, 4.5)
        cartel(m, f, 1.4, 4.4, 4.05, 4.75, azul, [("CAJA ENCINO", 0.56, 0.6, 0.32, BLANCA, NEGRITA, 2.3), ("ahorro y préstamo", 0.56, 0.2, 0.13, (0.8, 0.85, 0.95), "Arial.ttf")], 0.12)
        cartel(m, f, 5.0, 10.1, 4.0, 4.95, cielo, [("ENVÍOS RELÁMPAGO", 0.5, 0.66, 0.32, BLANCA, "Arial Black.ttf", 4.4), ("Paquetería y mensajería", 0.5, 0.25, 0.18, (0.85, 0.9, 1.0), NEGRITA, 2.9)], 0.1)
        lamina(m, f, 4.9, 5.35, 0.5, 2.6, 0.03, "cartel_b", (0.8, 1.0, 0.9))
        letras(m, f, "21 C", 7.65, 2.75, 0.14, 0.012, NEGRO)
        cables(m, f, L, 3.72)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


def casona_roja_fonda(c):
    n = c.edificio("CasonaRojaFonda")
    madera = (0.42, 0.17, 0.08)
    ps = [n.puerta(a, b, h, de_tableros(madera, 0.4, 4)) for a, b, h in ((1.0, 2.5, 2.8), (4.1, 5.3, 2.6), (6.1, 7.3, 2.6))]

    def fachada(m, s):
        f, L, top = rojo(n, m, ps, 9, [(3.2, 0.6, 0.26), (5.75, 0.7, 0.15), (7.65, 1.2, 0.13)])
        cartel(m, f, 0.4, 3.3, 4.05, 4.95, (0.82, 0.8, 0.77), [("LA TINAJA", 0.5, 0.63, 0.32, (0.42, 0.06, 0.07), "Rockwell.ttc", 2.3), ("Fonda y antojitos", 0.5, 0.24, 0.17, (0.25, 0.1, 0.08), "Rockwell.ttc")], 0.1)
        toldo(m, f, 3.75, 7.75, 3.15, 0.8, 1.05, (0.72, 0.64, 0.5))
        lamina(m, f, 2.95, 3.6, 1.75, 3.0, 0.03, "lona", (0.75, 0.66, 0.32))
        letras(m, f, "PROMOCIONES", 3.27, 2.8, 0.08, 0.036, (0.25, 0.08, 0.05))
        for k in range(5):
            letras(m, f, ("Enchiladas", "Pozole", "Carnitas", "Comida corrida", "Agua fresca")[k], 3.27, 2.6 - k * 0.15, 0.07, 0.036, (0.2, 0.1, 0.06), "Arial.ttf")
        caja(m, f, 2.95, 3.55, 1.05, 1.7, 0, 0.07, "aluminio", (0.28, 0.28, 0.27), "uUyYD")
        medidor(m, f, 5.7, 1.6)
        cables(m, f, L, 3.5)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


def casona_roja_infantil(c):
    n = c.edificio("CasonaRojaInfantil")
    ps = [n.puerta(a, b, 2.85, de_cortina(CORTINA)) for a, b in ((0.65, 2.0), (2.7, 4.05))]
    morado, crema = (0.13, 0.04, 0.2), (0.78, 0.74, 0.7)

    def fachada(m, s):
        f, L, top = rojo(n, m, ps, 11, [(4.9, 1.0, 0.22), (2.35, 0.5, 0.14)])
        if not lejos():
            for i, t in enumerate("PEQUEÑINES"):  # letras sueltas de bulto
                letras(m, f, t, 0.85 + i * 0.33, 4.45 + 0.02 * (i % 2), 0.3, 0.1, morado, "Arial Black.ttf")
                letras(m, f, t, 0.85 + i * 0.33, 4.45 + 0.02 * (i % 2), 0.3, 0.05, [0.5 * k for k in morado], "Arial Black.ttf")
        for a, b in ((0.35, 2.3), (2.42, 4.35)):
            toldo(m, f, a, b, 2.98, 0.25, 0.5, crema, 0.28)
            letras(m, f, "PEQUEÑINES", (a + b) / 2, 2.83, 0.17, 0.512, (0.2, 0.07, 0.3), "Arial Black.ttf", 1.6)
        farol(m, f, 5.45, 4.4)
        medidor(m, f, 4.7, 1.6)
        cables(m, f, L, 3.75)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


def lenceria(c):
    n = c.edificio("Lenceria")
    ps = [n.puerta(a, b, 2.75, de_cortina((0.7, 0.66, 0.62))) for a, b in ((0.4, 1.7), (2.1, 3.4))]
    rosa = (0.68, 0.2, 0.4)

    def fachada(m, s):
        f, L, top = rojo(n, m, ps, 13, [(1.9, 0.7, 0.12)])
        toldo(m, f, 0.1, 3.6, 2.95, 0.85, 1.1, rosa, 0.32)
        letras(m, f, "Lencería Dalia", 1.85, 2.8, 0.22, 1.112, (0.25, 0.04, 0.12), "Brush Script.ttf", 2.3)
        lamina(m, f, 0.35, 3.3, 3.95, 5.15, 0.03, "liso", (0.86, 0.85, 0.83))
        letras(m, f, "Dalia", 1.82, 4.82, 0.34, 0.036, (0.5, 0.1, 0.25), "Brush Script.ttf")
        letras(m, f, "MODA Y ELEGANCIA", 1.82, 4.45, 0.14, 0.036, (0.15, 0.15, 0.15), "Arial.ttf")
        letras(m, f, "Ropa interior para toda la familia", 1.82, 4.2, 0.12, 0.036, (0.15, 0.15, 0.15), "Arial.ttf", 2.5)
        pilastra(m, f, 3.75, 0.28, n.bajo, top - 0.25, 0.12, CANT)
    n.exportar(fachada, TOPE[n.nombre] - n.y)


OSCURA = (0.43, 0.085, 0.045)


def piso_alto(n, m, u0, u1, ventanas, top):
    """Segundo piso remetido, sobre la azotea."""
    f = n.f[0]
    y0, y1, d = top - 0.5, top + 2.6, -2.4
    v = [(a, b, top + 0.75, top + 1.95) for a, b in ventanas]
    muro(m, f, u0, u1, y0, y1, v, color=(0.6, 0.16, 0.1), d=d)
    for a, b, y2, y3 in v:
        m.cara([f(a, y2, d - 0.08), f(b, y2, d - 0.08), f(b, y3, d - 0.08), f(a, y3, d - 0.08)], f.dir(0, 0, 1), "vidrio", (0.75, 1.0, 0.9), [(0, 0), (1, 0), (1, 1), (0, 1)])
        for q, r, s, t in ((a - 0.1, b + 0.1, y2 - 0.1, y2), (a - 0.1, b + 0.1, y3, y3 + 0.1), (a - 0.1, a, y2, y3), (b, b + 0.1, y2, y3), ((a + b) / 2 - 0.03, (a + b) / 2 + 0.03, y2, y3)):
            caja(m, f, q, r, s, t, d - 0.08, d + 0.04, "liso", (0.85, 0.85, 0.83), "uUyYD")
    for u, k in ((u0, -1), (u1, 1)):
        m.plano(lambda e, y: f(u, y, d - e), 0, 6.3, y0, y1, f.dir(k, 0, 0), "estuco", (0.6, 0.16, 0.1))
    m.plano(lambda u, y: f(u, y, d - 6.3), u0, u1, y0, y1, f.dir(0, 0, -1), "estuco", (0.6, 0.16, 0.1))
    m.plano(lambda u, e: f(u, y1, d - e), u0, u1, 0, 6.3, f.dir(0, 1, 0), "azotea", (0.95, 0.9, 0.85))


def casa_nacar(c):
    n = c.edificio("CasaNacar")
    ps = [n.puerta(a, b, 2.9, de_cortina(CORTINA)) for a, b in ((1.95, 3.8), (5.5, 7.4))]
    top = TOPE[n.nombre] - n.y

    def fachada(m, s):
        f, L, _ = rojo(n, m, ps, 15, [(0.9, 0.5, 0.15)], OSCURA)
        faja(m, f, 0, L, top - 0.75, top - 0.62, 0.05, (0.78, 0.62, 0.52))
        cartel(m, f, 0.6, 1.4, 2.55, 3.85, (0.02, 0.02, 0.022), [("N", 0.5, 0.64, 0.55, BLANCA, "Times New Roman.ttf"), ("nácar", 0.5, 0.26, 0.2, BLANCA, "Times New Roman.ttf"), ("UÑAS", 0.5, 0.12, 0.09, BLANCA, "Arial.ttf")], 0.1)
        cartel(m, f, 4.6, 8.2, 4.2, 5.05, (0.88, 0.88, 0.86), [("Papelería El Tintero", 0.5, 0.6, 0.27, (0.1, 0.16, 0.3), "Brush Script.ttf", 3.0), ("Mayoreo y menudeo", 0.5, 0.22, 0.15, (0.2, 0.2, 0.2), "Arial.ttf")], 0.08)
        medidor(m, f, 1.2, 1.6)
        cables(m, f, L, 3.95)
        piso_alto(n, m, 0.4, L, [(2.2, 3.5), (5.8, 7.1)], top)
    n.exportar(fachada, top)


def casa_porton(c):
    n = c.edificio("CasaPorton", alto=3.5)
    p1 = n.puerta(0.95, 2.75, 2.9, de_cortina(CORTINA))

    def zaguan(m, f, h, d):  # portón blanco de rejas
        m.plano(lambda u, y: f(u, y, d - 0.05), h[0], h[1], h[2], h[3], f.dir(0, 0, 1), "persiana", (0.16, 0.16, 0.16))
        if lejos():
            return
        for u in np.arange(h[0] + 0.06, h[1], 0.14):
            caja(m, f, u - 0.014, u + 0.014, h[2] + 0.06, h[3], d, d + 0.028, "liso", BLANCA, "uUD")
        for y in (h[2] + 0.08, h[2] + 1.1, h[3] - 0.5, h[3] - 0.05):
            caja(m, f, h[0], h[1], y - 0.03, y + 0.03, d - 0.01, d + 0.04, "liso", BLANCA, "yYD")
        for u in (h[0] + 0.04, (h[0] + h[1]) / 2, h[1] - 0.04):
            caja(m, f, u - 0.04, u + 0.04, h[2], h[3], d - 0.01, d + 0.045, "liso", BLANCA, "uUD")
    p2 = n.puerta(4.0, 8.2, 3.2, zaguan)
    top = TOPE[n.nombre] - n.y

    def fachada(m, s):
        f, L, _ = rojo(n, m, [p1, p2], 17, [(3.3, 0.6, 0.14), (0.4, 1.1, 0.12)], OSCURA)
        faja(m, f, 0, L, top - 0.75, top - 0.62, 0.05, (0.78, 0.62, 0.52))
        pilastra(m, f, L - 0.2, 0.34, n.bajo, top - 0.25, 0.12, CANT)
        letras(m, f, "35", 0.35, 2.7, 0.18, 0.012, (0.6, 0.45, 0.38))
        medidor(m, f, 0.4, 1.7)
        cables(m, f, L, 4.0)
        piso_alto(n, m, 0, L - 0.5, [(1.2, 2.5), (5.2, 6.5)], top)
    n.exportar(fachada, top)


# ==================================================================== acera noroeste: las casas verde y rosada
VERDE, TEZONTLE = (0.6, 0.83, 0.56), (0.72, 0.42, 0.33)


def almohadillado(m, f, u, g, y0, y1, d=0.0, sale=0.08):
    """Cadena de bloques rústicos, alternando ancho."""
    if lejos():
        caja(m, f, u - g, u + g, y0, y1, d, d + sale, color=TEZONTLE, caras="uUYD")
        return
    n = max(2, round((y1 - y0) / 0.3))
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        k = g * (1.25 if i % 2 else 0.8)
        tono = 0.9 + 0.2 * ((i * 7) % 5) / 5
        caja(m, f, u - k, u + k, a + 0.012, b, d, d + sale * (1.3 if i % 2 else 0.8), color=[tono * c for c in TEZONTLE], caras="uUyYD")


def casa_verde_patio(c):
    """Pórtico hundido 2.2 m: piso alto, columnas rústicas, barandal y escalinata."""
    n = c.edificio("CasaVerdePatio")
    n.piso = piso = 0.6
    f, L, top, V = n.f[0], n.ancho, 5.4, 2.2  # V = plano de la banqueta, medido desde la casa
    g = Frente((0, 0), (L, 0))
    madera = (0.4, 0.2, 0.1)
    p0 = n.puerta(3.75, 4.95, 2.35, de_tableros(madera, 0.3, 4))
    p1 = n.puerta(1.75, 2.85, 2.2, de_reja((0.3, 0.15, 0.08)))
    v = (6.2, 7.6, piso + 0.5, piso + 2.2)
    n.rampas.clear()
    baja = min(n.suelo[:2]) - 0.05
    e0, e1, huella = 2.95, 5.75, 0.32  # escalinata dentro del pórtico
    cols = (0.28, 2.72, 5.98, L - 0.28)

    def patio(m):
        for a, b in ((0, e0), (e1, L)):
            caja(m, g, a, b, n.bajo, piso, -V, 0, "liso", caras="uUYD")
            caja(m, g, a, b, piso, piso + 1.25, -0.24, 0, "liso", caras="uUYdD")
        fin = -4 * huella
        caja(m, g, e0, e1, n.bajo, piso, -V, fin, "liso", caras="YD")
        m.cara([g(e0, baja, 0), g(e1, baja, 0), g(e1, piso, fin), g(e0, piso, fin)], (0, 1, 0), "liso")
        for u in cols:
            caja(m, g, u - 0.24, u + 0.24, piso, 3.2, -0.48, 0, "liso", caras="uUdD")
    n.solidos.append(patio)

    def fachada(m, s):
        muro(m, f, 0, L, piso, top, [p0, p1, v], color=VERDE)
        for h in (p0, p1, v):
            derrame(m, f, h, 0.24, "cantera", TEZONTLE)
            jambas(m, f, (h[0], h[1], h[2], h[3]), 0.16, 0.07, TEZONTLE, clave=False, umbral=False)
        hojas_puerta(m, f, v, -0.22, "tablas", madera)
        reja(m, f, v, 0.04)
        cornisa(m, f, 0, L, top, 0.8, TEZONTLE)
        # Costados del pórtico: el de la izquierda, blanco, lleva el rótulo del local.
        for u, k, t in ((0.02, 1, CAL), (L - 0.02, -1, VERDE)):
            m.plano(lambda e, y: g(u, y, -e), 0, V, n.bajo, top, g.dir(k, 0, 0), "estuco", t)
        # Piso, zócalo de cantera y escalones.
        for a, b in ((0, e0), (e1, L)):
            m.plano(lambda u, e: g(u, piso, -e), a, b, 0, V, (0, 1, 0), "cantera", (0.8, 0.66, 0.58))
            m.plano(lambda u, y: g(u, y, 0), a, b, n.bajo, piso + 0.35, g.dir(0, 0, 1), "cantera", TEZONTLE)
            caja(m, g, a, b, piso, piso + 0.35, -0.24, 0, color=TEZONTLE, caras="Yd")
            for u, k in ((a, -1), (b, 1)):
                m.plano(lambda e, y: g(u, y, -e), 0, V, n.bajo, piso + (0.35 if k else 0), g.dir(k, 0, 0), "cantera", [0.85 * t for t in TEZONTLE]) if u in (e0, e1) else None
        for i in range(4):
            y = baja + (piso - baja) * (i + 1) / 4
            m.plano(lambda u, k: g(u, k, -i * huella), e0, e1, y - (piso - baja) / 4 - (0.4 if not i else 0), y, g.dir(0, 0, 1), "cantera", (0.75, 0.55, 0.46))
            m.plano(lambda u, e: g(u, y, -e), e0, e1, i * huella, (i + 1) * huella if i < 3 else V, (0, 1, 0), "cantera", (0.85, 0.68, 0.59))
        # Columnas rústicas en la línea de la calle.
        for u in cols:
            caja(m, g, u - 0.19, u + 0.19, piso, 3.2, -0.42, -0.04, color=TEZONTLE, caras="uUYdD")
            almohadillado(m, g, u, 0.21, piso, 3.2, -0.06, 0.08)
        # Barandales.
        blanco = (0.72, 0.85, 0.68)
        for a, b in ((cols[0] + 0.2, cols[1] - 0.2), (cols[2] + 0.2, cols[3] - 0.2)):
            for y in (piso + 0.45, piso + 1.2):
                caja(m, g, a, b, y - 0.03, y + 0.03, -0.2, -0.13, "liso", blanco, "yYdD")
            if not lejos():
                for u in np.arange(a + 0.08, b, 0.17):
                    caja(m, g, u - 0.018, u + 0.018, piso + 0.45, piso + 1.2, -0.18, -0.15, "liso", blanco, "uUdD")
        # Portada del centro: dos columnas, dintel y copete.
        for u in (3.35, 5.35):
            caja(m, f, u - 0.16, u + 0.16, piso, piso + 0.95, 0.3, 0.62, "estuco", VERDE, "uUYdD")
            caja(m, f, u - 0.1, u + 0.1, piso + 0.95, 3.1, 0.36, 0.56, color=TEZONTLE, caras="uUdD")
        caja(m, f, 3.05, 5.65, 3.1, 3.75, 0, 0.66, "estuco", VERDE, "uUyYD")
        perfil(m, f, 3.0, 5.7, [(0.66, 3.75), (0.74, 3.8), (0.8, 3.9), (0.66, 3.94)], color=TEZONTLE)
        caja(m, f, 3.75, 4.95, 3.94, 4.4, 0.4, 0.62, color=TEZONTLE, caras="uUYD")
        if not lejos():
            for u in (3.55, 5.15):  # roleos del copete
                P.torno(m, [(0.2, 0), (0.22, 0.1), (0.12, 0.2), (0.05, 0.32)], 8, "cantera", TEZONTLE, c=f(u, 3.94, 0.5))
            for u in (3.35, 5.35):  # macetas
                P.torno(m, [(0.12, 0), (0.2, 0.28), (0.22, 0.32), (0.16, 0.32)], 10, "liso", (0.35, 0.12, 0.06), c=f(u + (0.42 if u < 4 else -0.42), piso, 0.45))
                for k in range(7):
                    a = k * 0.9
                    m.doble([f(u + (0.42 if u < 4 else -0.42), piso + 0.3, 0.45), f(u + (0.42 if u < 4 else -0.42) + 0.3 * math.cos(a), piso + 0.75 + 0.05 * (k % 3), 0.45 + 0.3 * math.sin(a)), f(u + (0.42 if u < 4 else -0.42) + 0.3 * math.cos(a + 0.5), piso + 0.6, 0.45 + 0.3 * math.sin(a + 0.5))], f.dir(0, 1, 0.3), "hojas", (0.7, 1.0, 0.6))
        # Lona a la izquierda y lámina verde a la derecha.
        toldo(m, f, 0.1, 2.75, 3.05, 0.45, 2.1, (0.75, 0.73, 0.66), 0.2, lados=(False, True))
        m.doble([f(5.7, 3.75, 0.05), f(L - 0.05, 3.75, 0.05), f(L - 0.05, 3.2, 2.3), f(5.7, 3.2, 2.3)], f.dir(0, 1, 0.2), "cortina", (0.12, 0.42, 0.26), [(0, 0), (2, 0), (2, 1), (0, 1)])
        # Rótulos.
        cartel(m, g, 0.5, 2.3, 3.35, 3.75, (0.2, 0.19, 0.18), [("TATUAJES", 0.5, 0.5, 0.26, (0.9, 0.88, 0.82), "Rockwell.ttc", 1.5)], 0.04)
        cartel(m, g, 6.2, 7.9, 3.3, 3.85, (0.85, 0.86, 0.82), [("WOK JADE", 0.5, 0.62, 0.22, (0.05, 0.25, 0.14), NEGRITA), ("comida oriental", 0.5, 0.24, 0.11, (0.1, 0.1, 0.1), "Arial.ttf")], 0.06)
        descarapelado(m, f, [(5.8, 1.1, 0.16), (0.5, 4.4, 0.25)], 61)
    n.exportar(fachada, top)


def casa_verde_muro(c):
    n = c.edificio("CasaVerdeMuro")
    f, L, top = n.f[0], n.ancho, 5.65
    v = (1.75, 3.35, 1.45, 3.75)

    def fachada(m, s):
        muro(m, f, 0, L, 1.1, top, [v], color=VERDE, desfase=(2.2, 0.4))
        muro(m, f, 0, L, n.bajo, 1.1, color=TEZONTLE, reg="cantera", d=0.06)
        m.plano(lambda u, e: f(u, 1.1, e), 0, L, 0, 0.06, (0, 1, 0), "cantera", TEZONTLE)
        derrame(m, f, v, 0.24, "cantera", TEZONTLE)
        jambas(m, f, v, 0.2, 0.08, TEZONTLE, clave=False)
        hojas_puerta(m, f, v, -0.22, "tablas", (0.35, 0.17, 0.09))
        if not lejos():  # reja blanca
            for u in np.linspace(v[0] + 0.05, v[1] - 0.05, 10):
                caja(m, f, u - 0.02, u + 0.02, v[2] - 0.1, v[3] + 0.05, 0.1, 0.14, "liso", (0.82, 0.9, 0.82), "uUdD")
            for y in (v[2] + 0.05, 2.6, v[3] - 0.05):
                caja(m, f, v[0] - 0.05, v[1] + 0.05, y - 0.02, y + 0.02, 0.09, 0.15, "liso", (0.82, 0.9, 0.82), "uUyYD")
        perfil(m, f, 0, L, [(0, 4.72), (0.1, 4.76), (0.16, 4.86), (0.05, 4.92), (0, 4.94)], color=TEZONTLE)
        caja(m, f, 0, L, top - 0.1, top, 0, 0.05, "estuco", VERDE, "uUyD")
        almohadillado(m, f, L - 0.17, 0.16, n.bajo, 4.7)
        farol(m, f, 4.2, 4.6)
        cartel(m, f, 0.1, 0.75, 3.1, 3.7, (0.05, 0.2, 0.42), [("ABIERTO", 0.5, 0.5, 0.11, BLANCA, NEGRITA)], 0.04)
        descarapelado(m, f, [(1.0, 1.5, 0.2), (3.9, 2.3, 0.14), (0.9, 4.3, 0.2)], 63)
    n.exportar(fachada, top)


def casa_rosada(c):
    """Esquina con Guillermo Prieto: planta baja con visera de herrería y balcones corridos arriba."""
    n = c.edificio("CasaRosada", frentes=(0, 1, 2))
    n.desde = n.bajo  # su fondo queda a la vista por el hueco con CocheraConcreto
    rosa, cant, top, y2 = (0.93, 0.66, 0.53), (0.72, 0.58, 0.48), 8.1, 4.75
    f, g, k = n.f[:3]
    p1 = n.puerta(0.75, 3.25, 2.85, de_cortina((0.3, 0.28, 0.26)))
    p2 = n.puerta(4.2, 5.45, 2.85, de_reja())
    v1 = (0.55, 1.95, n.piso + 0.75, n.piso + 2.9)
    v2 = (2.6, 3.8, n.piso + 0.75, n.piso + 2.9)
    p3 = n.puerta(1.2, 3.6, 2.85, de_cortina((0.35, 0.33, 0.3)), lado=2)

    def fachada(m, s):
        altas = {0: (0.9, 2.95, 5.0), 1: (1.2, 3.2), 2: (1.4, 4.0)}
        for i, q, bajos in ((0, f, [p1, p2]), (1, g, [v1, v2]), (2, k, [p3])):
            L = q.largo
            va = [(x - 0.45, x + 0.45, y2 + 0.45, y2 + 2.15) for x in altas[i]]
            muro(m, q, 0, L, n.bajo, top, bajos + va, color=rosa, desfase=(i * 1.7, 0.2))
            for h in bajos:
                derrame(m, q, h, 0.24, "cantera", cant)
                jambas(m, q, (h[0], h[1], h[2] if i == 1 else n.bajo, h[3]), 0.2, 0.07, cant, clave=False, umbral=i == 1)
            for h in va:
                derrame(m, q, h, 0.24, "cantera", cant)
                de_tableros((0.36, 0.2, 0.12), 0.0, 1)(m, q, (h[0], h[1], h[2], h[2] + 0.5), -0.2)
                m.cara([q(h[0], h[2] + 0.5, -0.2), q(h[1], h[2] + 0.5, -0.2), q(h[1], h[3], -0.2), q(h[0], h[3], -0.2)], q.dir(0, 0, 1), "vidrio", VIDRIO, [(0, 0), (1, 0), (1, 1), (0, 1)])
                if not lejos():
                    x = (h[0] + h[1]) / 2
                    caja(m, q, x - 0.04, x + 0.04, h[2] + 0.5, h[3], -0.2, -0.14, "liso", (0.36, 0.2, 0.12), "uUD")
                jambas(m, q, h, 0.14, 0.05, cant, clave=False, umbral=False)
                # Antepecho volado con barandal bajo y ménsulas.
                a, b = h[0] - 0.4, h[1] + 0.4
                caja(m, q, a, b, y2, y2 + 0.45, 0, 0.36, "estuco", rosa, "uUYD")
                if not lejos():
                    for y in (y2 + 0.55, y2 + 0.8):
                        caja(m, q, a, b, y - 0.012, y + 0.012, 0.3, 0.325, "hierro", HIERRO, "uUyYdD")
                    for u in np.linspace(a + 0.05, b - 0.05, 5):
                        caja(m, q, u - 0.012, u + 0.012, y2 + 0.45, y2 + 0.8, 0.3, 0.325, "hierro", HIERRO, "uUdD")
                    for u in (a + 0.15, b - 0.15):
                        for j in range(3):
                            caja(m, q, u - 0.09, u + 0.09, y2 - 0.2 - j * 0.13, y2 - 0.07 - j * 0.13, 0, 0.36 - j * 0.1, color=cant, caras="uUyD")
            perfil(m, q, 0, L, [(0, y2 - 0.12), (0.1, y2 - 0.08), (0.36, y2 - 0.04), (0.4, y2 + 0.04), (0, y2 + 0.05)], color=cant)
            caja(m, q, 0, L, top - 0.1, top, 0, 0.05, "concreto", (1.1, 1.0, 0.95), "uUyD")
        for q, h in ((g, v1), (g, v2)):
            cortina(m, q, h[0], h[1], h[2], h[3], -0.2, (0.25, 0.24, 0.23))
            faja(m, q, h[0] - 0.3, h[1] + 0.3, h[2] - 0.2, h[2], 0.22, cant)
            muro(m, q, h[0] - 0.22, h[1] + 0.22, n.bajo, h[2] - 0.2, color=cant, reg="cantera", d=0.1)
            for u, e in ((h[0] - 0.22, -1), (h[1] + 0.22, 1)):
                m.plano(lambda d, y: q(u, y, d), 0, 0.1, n.bajo, h[2] - 0.2, q.dir(e, 0, 0), "cantera", cant)
        # Visera de lámina de la ochava, con escuadras de hierro, y losa sobre la cortina.
        hierro = (2.2, 2.1, 2.0)
        m.doble([g(0.1, 3.95, 0.02), g(g.largo - 0.1, 3.95, 0.02), g(g.largo - 0.1, 3.6, 1.0), g(0.1, 3.6, 1.0)], g.dir(0, 1, 0.3), "cortina", (0.09, 0.085, 0.08), [(0, 0), (4, 0), (4, 1), (0, 1)])
        if not lejos():
            for u in (0.3, 2.28, g.largo - 0.3):
                P.tubo(m, [g(u, 3.0, 0.04), g(u, 3.25, 0.3), g(u, 3.55, 0.85)], 0.02, 4, "hierro", hierro)
                P.tubo(m, [g(u, 3.6, 0.04), g(u, 3.55, 0.85)], 0.015, 4, "hierro", hierro)
            lamina(m, g, 2.02, 2.52, 2.5, 2.68, 0.02, "liso", (0.9, 0.9, 0.88))
            letras(m, g, "PEDRO CHAVOLLA", 2.27, 2.59, 0.05, 0.026, NEGRO, ancho=0.44)
            for h, t in ((v1, "BO"), (v2, "SK")):  # firma de aerosol sobre las cortinas: letra gorda con borde
                x, y = (h[0] + h[1]) / 2, h[2] + 0.95
                letras(m, g, t, x + 0.03, y - 0.03, 0.78, -0.17, (0.03, 0.05, 0.06), "Arial Rounded Bold.ttf", 1.1)
                letras(m, g, t, x, y, 0.72, -0.16, (0.2, 0.55, 0.5), "Arial Rounded Bold.ttf", 1.0)
        caja(m, f, 0.1, 3.6, 3.45, 3.6, 0, 0.75, "concreto", (1.25, 0.95, 0.8), "uUyYD")
        descarapelado(m, f, [(3.75, 1.0, 0.16), (0.35, 3.1, 0.2), (2.0, 4.2, 0.22)], 65)
        descarapelado(m, g, [(2.3, 1.2, 0.16)], 66)
        cables(m, f, f.largo, 4.2)
    n.exportar(fachada, top)


# ==================================================================== acera sureste
def alto_blanco(m, f, u0, u1, y0, y1, ventanas, celosias=(), balcones=()):
    """Último piso blanco y liso, con ventanas sueltas, paños de celosía y jardineras voladas."""
    v = [(a, b, y0 + 0.75, y0 + 2.0) for a, b in ventanas]
    z = [(a, b, y0 + 0.6, y0 + 2.2) for a, b in celosias]
    muro(m, f, u0, u1, y0, y1, v + z, color=CAL, desfase=(u0, 1.2), d=0.0)
    for h in v:
        ventana(m, f, h, 0.15, 2, None, VIDRIO, ALUMINIO, "estuco", CAL)
    for h in z:
        derrame(m, f, h, 0.14, "estuco", CAL)
        m.plano(lambda u, y: f(u, y, -0.12), *h, f.dir(0, 0, 1), "celosia", (1.0, 0.94, 0.88))
    for a, b in balcones:
        caja(m, f, a, b, y0 + 0.2, y0 + 0.8, 0, 0.55, "concreto", (1.0, 0.72, 0.6), "uUyYD")
        if not lejos():
            azar = np.random.default_rng(int(a * 10) + 5)
            for _ in range(70):  # enredadera que cuelga
                x, y = azar.uniform(a, b), y0 + 0.95 - 1.5 * azar.random() ** 1.6
                t, e = azar.uniform(0.1, 0.2), azar.uniform(0.5, 0.66)
                m.doble([f(x - t, y - t, e), f(x + t, y - t * 0.6, e + 0.04), f(x + t * 0.7, y + t, e), f(x - t * 0.8, y + t * 0.8, e + 0.03)], f.dir(0, 0.2, 1), "hojas", (0.6, 0.95, 0.5), [(0.1, 0.1), (0.4, 0.1), (0.4, 0.4), (0.1, 0.4)])
    caja(m, f, u0, u1, y1 - 0.15, y1, 0, 0.05, "concreto", (1.2, 1.2, 1.2), "uUyD")


ALTO_SE = 9.2


def banco_alborada(c):
    """Esquina con Nicolás Bravo: planta baja blanca de cristal, franja volada, piso de cantera y piso blanco."""
    n = c.edificio("BancoAlborada", frentes=(0, 3, 4, 5))
    n_f = n.f[0]
    y1, y2, y3 = 3.6, 4.9, 6.55
    p = n.puerta(3.75, 5.45, 2.6, de_vidrio(ALUMINIO, 2))
    v = {0: [(0.35, 3.15, n.piso + 0.55, 3.2), (6.2, 9.4, n.piso + 0.2, 3.2), (9.6, 11.2, n.piso + 0.2, 3.2)], 3: [(0.6, 3.0, n.piso + 0.55, 3.2)], 4: [(1.0, 3.8, n.piso + 0.55, 3.2)], 5: []}
    azul, coral = (0.03, 0.06, 0.25), (0.62, 0.09, 0.07)

    def fachada(m, s):
        for i in n.frentes:
            f = n.f[i]
            L = f.largo
            bajos = v[i] + ([p] if not i else [])
            medias = {0: [(0.5, 1.7), (2.6, 4.2), (4.9, 6.0), (6.4, 7.3), (7.8, 8.7), (9.2, 10.1), (10.5, 11.4)], 3: [(0.6, 1.6), (2.2, 3.2)], 4: [(0.6, 1.8), (2.8, 4.2)], 5: [(0.7, 2.0)]}[i]
            medias = [(a, b, y2 + 0.4, y3 - 0.2) for a, b in medias]
            muro(m, f, 0, L, n.bajo, y1, bajos, color=CAL, desfase=(i * 1.3, 0))
            muro(m, f, 0, L, y1, y3, medias, color=(1.0, 0.86, 0.8), reg="cantera")
            for h in v[i]:
                ventana(m, f, h, 0.2, 3 if h[1] - h[0] > 2 else 2, None, VIDRIO, ALUMINIO, "estuco", CAL)
            for h in medias:
                ventana(m, f, h, 0.15, 2, None, VIDRIO, (0.3, 0.3, 0.3), "cantera", (1.0, 0.86, 0.8))
            caja(m, f, -0.02 if i else 0, L, y1, y2, 0, 0.75 if not i else 0.7, "estuco", CAL, "uUyYD")
            alto_blanco(m, f, 0, L, y3, ALTO_SE, {0: [(0.5, 1.7), (8.7, 9.9)], 3: [(1.2, 2.4)], 4: [(1.8, 3.0)], 5: [(0.8, 2.0)]}[i], [(10.4, 11.7)] if not i else (), [(2.8, 6.2)] if not i else ())
        f = n_f
        derrame(m, f, p, 0.24, "estuco", CAL)
        faja(m, f, 0.2, 3.3, 0.5, 0.62, 0.35, CAL, "estuco")  # repisa donde la gente se sienta
        letras(m, f, "banco alborada", 5.7, 4.25, 0.5, 0.757, azul, "Arial Rounded Bold.ttf", 3.6, siempre=True)
        for j in range(6):  # sol del emblema
            a = math.pi * j / 5
            x, y = 7.95 + 0.34 * math.cos(a), 4.1 + 0.4 * math.sin(a)
            m.cara([f(7.95 + 0.14 * math.cos(a - 0.25), 4.1 + 0.16 * math.sin(a - 0.25), 0.757), f(7.95 + 0.14 * math.cos(a + 0.25), 4.1 + 0.16 * math.sin(a + 0.25), 0.757), f(x, y, 0.757)], f.dir(0, 0, 1), "liso", coral, [(0.3, 0.3)] * 3)
        cartel(m, f, 9.5, 11.4, 2.95, 3.4, azul, [("CAJERO 24 H", 0.5, 0.5, 0.22, BLANCA, NEGRITA, 1.5)], 0.22)
        lamina(m, f, 1.1, 2.0, 0.95, 2.6, -0.16, "cartel_a", (1, 0.9, 0.85))
        if not lejos():
            # Cajero automático tras el cristal.
            caja(m, f, 9.95, 10.75, n.piso + 0.25, 2.3, -0.19, -0.12, "liso", azul, "uUyYD")
            caja(m, f, 10.1, 10.6, 1.35, 1.8, -0.12, -0.1, "liso", (0.35, 0.5, 0.6), "uUyYD")
            for u in (1.0, 8.0):  # equipos de aire
                caja(m, f, u, u + 0.85, y2, y2 + 0.5, 0.15, 0.5, "aluminio", (1.1, 1.1, 1.08), "uUYDd")
            q = n.f[5]
            lamina(m, q, 1.2, 2.2, 2.5, 2.72, 0.02, "liso", (0.9, 0.9, 0.88))
            letras(m, q, "PEDRO CHAVOLLA", 1.7, 2.61, 0.085, 0.026, NEGRO, ancho=0.9)
        descarapelado(m, f, [(5.8, 0.5, 0.14)], 71)
    n.exportar(fachada, ALTO_SE)


def pardo(n, m, huecos, vitrinas, altas, saliente=None, banda=(3.4, 4.85)):
    """Comercio de los setenta: planta baja y faldón de grano lavado, cinta de ventanas y piso blanco."""
    f, L, y3 = n.f[0], n.ancho, 5.75
    cinta = [(a, b, banda[1] + 0.1, y3 - 0.15) for a, b in altas]
    muro(m, f, 0, L, n.bajo, banda[0], huecos + vitrinas, color=PARDO, reg="mosaico")
    muro(m, f, 0, L, banda[0], y3, cinta, color=PARDO, reg="mosaico")
    for h in huecos:
        derrame(m, f, h, 0.24, "mosaico", PARDO)
    for h in vitrinas:
        ventana(m, f, h, 0.18, 2, None, VIDRIO, (0.12, 0.09, 0.07), "mosaico", PARDO)
    for h in cinta:
        ventana(m, f, h, 0.2, 3, None, VIDRIO, ALUMINIO, "mosaico", PARDO)
    caja(m, f, 0, L, *banda, 0, 0.8, "mosaico", [0.9 * k for k in PARDO], "uUyYD")
    if not lejos():  # juntas verticales del faldón
        for u in np.arange(1.2, L, 2.4):
            caja(m, f, u - 0.012, u + 0.012, *banda, 0.8, 0.803, "liso", (0.12, 0.08, 0.06), "D")
    if saliente:
        a, b, y0, y1, d = saliente
        caja(m, f, a, b, y0, y1, 0, d, "mosaico", PARDO, "uUyYD")
    return f, L, y3


def tienda_zaguan(c):
    n = c.edificio("TiendaZaguan")
    p = n.puerta(0.9, 2.3, 2.6, de_vidrio((0.14, 0.1, 0.08), 2))

    def fachada(m, s):
        f, L, y3 = pardo(n, m, [p], [], [(5.9, 8.2)], (0.05, 5.4, 3.15, 5.35, 1.0))
        alto_blanco(m, f, 0, L, y3, ALTO_SE, [(5.5, 6.7)], [(0.6, 3.6)])
        cartel(m, f, 0.6, 2.6, 2.75, 3.1, (0.5, 0.1, 0.07), [("JUGOS Y LICUADOS", 0.5, 0.5, 0.17, BLANCA, NEGRITA, 1.7)], 0.08)
        medidor(m, f, 4.6, 1.8)
        if not lejos():
            P.tubo(m, [f(7.3, 0.3, 0.05), f(7.3, 3.4, 0.05)], 0.04, 5, "aluminio", (1.1, 0.95, 0.85))
            caja(m, f, 3.0, 4.0, 5.35, 5.85, 0.2, 0.75, "aluminio", (1.1, 1.1, 1.08), "uUYDd")
    n.exportar(fachada, ALTO_SE)


def tienda_vitrinas(c):
    n = c.edificio("TiendaVitrinas")
    vs = [(0.4, 4.4, n.piso + 0.5, 3.1), (4.9, 9.3, n.piso + 0.5, 3.1)]

    def fachada(m, s):
        f, L, y3 = pardo(n, m, [], vs, [(0.8, 3.6), (4.4, 8.2)])
        alto_blanco(m, f, 0, L, y3, ALTO_SE, [(3.6, 4.8), (8.2, 9.4)], (), [(0.6, 2.6)])
        for a, t, u in ((5.5, "3x2", (0.6, 0.08, 0.08)), (7.4, "30%", (0.7, 0.24, 0.05))):  # ofertas en el cristal
            lamina(m, f, a, a + 1.0, 1.2, 2.6, -0.14, "liso", (0.88, 0.86, 0.82))
            letras(m, f, t, a + 0.5, 2.15, 0.42, -0.134, u, "Arial Black.ttf", 0.85)
            letras(m, f, "SOLO HOY", a + 0.5, 1.5, 0.13, -0.134, (0.15, 0.15, 0.15), NEGRITA)
        lamina(m, f, 0.45, 2.3, n.piso + 0.55, 3.05, -0.14, "liso", (0.8, 0.78, 0.76))  # cristal tapado con papel
        cartel(m, f, 5.2, 9.0, 3.65, 4.6, (0.55, 0.07, 0.06), [("LA BARATA", 0.5, 0.6, 0.42, (0.95, 0.85, 0.3), "Arial Black.ttf", 3.2), ("todo para el hogar", 0.5, 0.2, 0.17, BLANCA, NEGRITA)], 0.9)
    n.exportar(fachada, ALTO_SE)


def farmacia_costado(c):
    """Costado de la farmacia de la esquina."""
    n = c.edificio("FarmaciaCostado")
    p = n.puerta(8.0, 9.6, 2.55, de_vidrio(cols=2))
    vs = [(0.4, 3.6, n.piso + 0.5, 3.1)]
    tinta, rosa = (0.14, 0.13, 0.5), (0.83, 0.3, 0.36)

    def fachada(m, s):
        f, L, y3 = pardo(n, m, [p], vs, [(0.8, 4.0), (5.4, 9.2)])
        alto_blanco(m, f, 0, L, y3, ALTO_SE + 0.15, [(2.0, 3.2), (6.6, 7.8)])
        for a, r, t in ((4.4, "cartel_a", (0.85, 0.95, 1.0)), (6.1, "cartel_b", (0.95, 0.9, 0.9))):
            lamina(m, f, a, a + 1.5, 0.65, 2.85, 0.02, r, t, (0.85, 0.85, 0.84))
        cartel(m, f, 4.2, L - 0.1, 3.4, 4.6, (0.88, 0.8, 0.82), [("farmacias", 0.3, 0.8, 0.19, rosa, "Arial Rounded Bold.ttf"), ("bienvivir", 0.5, 0.36, 0.62, tinta, "Arial Rounded Bold.ttf", 4.4)], 1.0, rosa)
    n.exportar(fachada, ALTO_SE + 0.15)


RECETAS = {"CasonaRojaPortal": casona_roja_portal, "CasonaRojaReja": casona_roja_reja, "CasonaRojaCaja": casona_roja_caja, "CasonaRojaFonda": casona_roja_fonda,
           "CasonaRojaInfantil": casona_roja_infantil, "Lenceria": lenceria, "CasaNacar": casa_nacar, "CasaPorton": casa_porton, "CasaVerdePatio": casa_verde_patio,
           "CasaVerdeMuro": casa_verde_muro, "CasaRosada": casa_rosada, "BancoAlborada": banco_alborada, "TiendaZaguan": tienda_zaguan,
           "TiendaVitrinas": tienda_vitrinas, "FarmaciaCostado": farmacia_costado, "Mobiliario": mobiliario}

if __name__ == "__main__":
    Calle("pedro_chavolla").construir(RECETAS)
