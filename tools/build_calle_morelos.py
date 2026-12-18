"""Calle morelos: andador comercial, de la plaza al boulevard. Referencias: refs/calles/06_morelos.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_morelos.py [-- CasonaTelas ...]

Acera norte (Block_Centro_03) desde la plaza: AntojitosRedondo … EsquinaSillar. Acera sur (Block_Centro_05) desde
Guillermo Prieto: EsquinaPrieto … CasaLlave, que llega a la ochava del portal noreste. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, ARENA = (0.98, 0.97, 0.94), (0.88, 0.84, 0.76), (0.8, 0.72, 0.6)
OCRE, GUINDA, CANT = (0.62, 0.46, 0.24), (0.42, 0.1, 0.1), (0.84, 0.7, 0.6)
ROJO, AZUL, VERDE, AMARILLO = (0.6, 0.03, 0.03), (0.03, 0.09, 0.33), (0.04, 0.3, 0.13), (0.9, 0.6, 0.07)
CLARA, ROSA, TINTA = (0.75, 0.75, 0.73), (0.7, 0.1, 0.32), (0.06, 0.06, 0.07)
PUERTA = (0.3, 0.16, 0.08)
abierto = lambda cols=3, baja=0.35: media_cortina(baja, CLARA, cols=cols)
vidrio = de_vidrio((0.55, 0.55, 0.55), 3)
balconera = de_vidrio(PUERTA, 2)


def redondo(m, f, n):
    """Anuncio redondo de concreto sobre la losa del local."""
    y, x = n.piso + 3.95, 3.5
    seg = 10 if lejos() else 24
    q = [(x + 1.35 * math.cos(2 * math.pi * i / seg), y + 0.95 * math.sin(2 * math.pi * i / seg)) for i in range(seg + 1)]
    for a, b in zip(q, q[1:]):
        m.cara([f(x, y, 0.5), f(*a, 0.5), f(*b, 0.5)], f.dir(0, 0, 1), "concreto", (1.15, 1.0, 0.8), [(0.4, 0.4), (0.5, 0.4), (0.5, 0.5)])
        m.cara([f(*a, 0.3), f(*b, 0.3), f(*b, 0.5), f(*a, 0.5)], f.dir((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0), "concreto", (1.0, 0.9, 0.72))
    letras(m, f, "Antojitos", x, y + 0.2, 0.36, 0.51, (0.35, 0.12, 0.05), MANO, 1.9)
    letras(m, f, "LA PLAZA", x, y - 0.3, 0.26, 0.51, (0.35, 0.12, 0.05), NEGRITA, 1.5)


def laja(m, f, n):
    """Muro alto de piedra laja sobre la farmacia."""
    muro(m, f, 0, n.ancho, n.piso + 3.3, n.piso + 5.25, color=(1.0, 0.92, 0.8), reg="aplanado", d=0.03)
    if lejos():
        return
    al = np.random.default_rng(6)
    for i in range(12):
        for k in range(4):
            u, y = 0.35 + i * 0.6 + al.uniform(-0.08, 0.08), n.piso + 3.52 + k * 0.47 + al.uniform(-0.05, 0.05)
            g = np.sort(al.uniform(0, 2 * math.pi, 6))
            p = [(min(n.ancho, max(0, u + 0.33 * math.cos(a))), y + 0.25 * math.sin(a)) for a in g]
            t = al.uniform(0.75, 1.1)
            m.cara([f(*q, 0.045) for q in p], f.dir(0, 0, 1), "cantera", (0.95 * t, 0.86 * t, 0.7 * t), [(0.3 + (a - u), 0.3 + (b - y)) for a, b in p])


def ojo(x, y, r=0.36):
    """Óculo de cantera."""
    def f_(m, f, n):
        seg = 8 if lejos() else 18
        q = [(math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg)) for i in range(seg + 1)]
        c = lambda k, p, d: f(x + k * r * p[0], n.piso + y + k * r * p[1], d)
        for a, b in zip(q, q[1:]):
            m.cara([c(0, a, 0.012), c(1, a, 0.012), c(1, b, 0.012)], f.dir(0, 0, 1), "vidrio", VIDRIO, [(0.4, 0.4), (0.5, 0.4), (0.5, 0.5)])
            m.cara([c(0.95, a, 0.08), c(0.95, b, 0.08), c(1.6, b, 0.06), c(1.6, a, 0.06)], f.dir(0, 0, 1), "cantera", CANT)
            m.cara([c(1.6, a, 0), c(1.6, b, 0), c(1.6, b, 0.06), c(1.6, a, 0.06)], f.dir(a[0], a[1], 0), "cantera", CANT)
    return X(f_)


def llave(m, f, n):
    """Anuncio con una llave: placa azul y silueta."""
    y = n.piso + 4.6
    cartel(m, f, 1.1, 2.6, y - 0.5, y + 0.5, AZUL, (), 0.08)
    oro = (0.9, 0.62, 0.15)
    seg = 14
    q = [(1.5 + 0.2 * math.cos(2 * math.pi * i / seg), y + 0.2 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    m.cara([f(*p, 0.09) for p in q], f.dir(0, 0, 1), "liso", oro, [(0.3, 0.3)] * seg)
    for a, b, c, d in ((1.65, 2.35, y - 0.05, y + 0.05), (2.2, 2.3, y - 0.2, y), (2.02, 2.1, y - 0.15, y)):
        m.plano(lambda u, v: f(u, v, 0.092), a, b, c, d, f.dir(0, 0, 1), "liso", oro)


RECETAS = {
    # ---- acera norte
    "AntojitosRedondo": casa("AntojitosRedondo", 5.8, HUESO, [Pu(1.4, 5.9, 2.7, abierto(4, 0.3)), T(1.1, 6.3, 2.6, 1.2, (0.2, 0.2, 0.21), None, 0.35), M(1.3, 6.0, 3.15, 3.35, 0.7, HUESO, "concreto"), X(redondo), Sillar(0.0, 1.1, -0.6, 2.6, CANT)], marco=0, cornisa_=0.7, c_cornisa=CANT, dentellon=True, manchas=((0.6, 4.4, 0.4), (5.9, 4.9, 0.35))),
    "MuroGrafiti": casa("MuroGrafiti", 5.7, (0.9, 0.91, 0.9), [Graf(1.2, 1.95, "Maze", alto=0.5), Graf(1.3, 1.3, "De!", alto=0.5), V(2.45, 3.1, 2.7, 3.5, marco=0)], marco=0, manchas=((2.6, 1.0, 0.45), (0.6, 3.2, 0.5), (1.7, 4.6, 0.35)), medidores=((0.4, 1.6),), cornisa_=0.5, c_cornisa=CANT),
    "CasaOcre": casa("CasaOcre", 6.9, OCRE, [Pu(0.7, 3.8, 2.75, abierto()), T(0.2, 4.1, 2.6, 1.1, (0.78, 0.76, 0.7), "LA PIZZA DE LA ESQUINA", 0.55, tinta=TINTA), V(0.7, 1.6, 4.1, 5.6, reja=True), V(2.7, 3.6, 4.1, 5.6, reja=True)], marco=(0.7, 0.55, 0.34), cornisa_=0.8, c_cornisa=(0.7, 0.55, 0.34), manchas=((2.1, 3.7, 0.25),)),
    "ModaMelodia": casa("ModaMelodia", 7.4, (0.92, 0.9, 0.88), [Pu(0.8, 4.1, 2.85, abierto(4, 0.2)), L("Melodía", 2.4, 3.95, 0.95, ROJO, MANO, 3.2, 0.09), V(0.9, 4.0, 5.1, 5.75, hoja=lambda m, f, h, d: m.plano(lambda u, y: f(u, y, d), *h, f.dir(0, 0, 1), "celosia", (0.8, 0.75, 0.7)), marco=0), Fr(0, 4.5, 3.2, 3.32, 0.05, (0.75, 0.6, 0.55)), percha(0.1, 0.75, 2.3, 3)], marco=(0.75, 0.6, 0.55)),
    "FarmaciaLaja": casa("FarmaciaLaja", 5.4, (0.9, 0.86, 0.78), [Pu(1.9, 5.7, 2.75, abierto(4, 0.2)), X(laja), Rayas(1.5, 6.0, 2.75, 0.9, ((0.03, 0.12, 0.42), BLANCA), 0.4, 0.45), R(5.85, 6.5, 0.4, 2.75, (0.9, 0.9, 0.88), *[(c, 0.93 - i * 0.12, 0.22, ROJO) for i, c in enumerate("FARMACIA")], d=0.05), L("MARÍA DE LA SALUD", 3.8, 3.0, 0.22, TINTA, ancho=3.3), Pu(0.5, 1.3, 2.3, de_tablas((0.35, 0.36, 0.36)))], marco=0),
    "CasaArena": casa("CasaArena", 6.2, ARENA, [Pu(0.6, 1.7, 2.6, de_tablas(PUERTA)), Pu(2.6, 5.3, 2.7, corre(CLARA)), V(0.8, 1.7, 3.9, 5.4, hoja=balconera, balcon=True), V(3.5, 4.4, 3.9, 5.4, hoja=balconera, balcon=True)], cornisa_=0.8, faroles=((2.2, 3.4),), manchas=((5.4, 4.6, 0.3), (2.2, 1.2, 0.2)), zocalo=(0.8, (0.45, 0.3, 0.2))),
    "CasaVerdeMenta": casa("CasaVerdeMenta", 6.0, (0.66, 0.78, 0.6), [Pu(0.5, 2.8, 2.6, vitrina(cols=3)), Pu(3.2, 5.4, 2.6, abierto(2)), R(0.4, 5.5, 2.95, 3.65, (0.02, 0.22, 0.14), ("SERVICIOS FUNERARIOS", 0.5, 0.3, BLANCA, NEGRITA, 4.4)), V(0.9, 2.3, 4.2, 5.2, marco=0), V(3.5, 4.9, 4.2, 5.2, marco=0)], marco=0, manchas=((2.9, 5.5, 0.25),)),
    "CafeContorno": casa("CafeContorno", 6.1, BLANCA, [Pu(0.35, 3.2, 2.6, abierto(3, 0.15)), R(0.3, 3.3, 2.85, 3.65, (0.82, 0.84, 0.86), ("Contorno", 0.6, 0.3, (0.12, 0.25, 0.4), FINA), ("salón de belleza", 0.22, 0.14, TINTA, FINA)), V(0.5, 3.0, 3.95, 5.1, marco=0)], marco=(0.8, 0.68, 0.6), medidores=((3.45, 1.6),)),
    "PrestamosCelosia": casa("PrestamosCelosia", 6.3, BLANCA, [Pu(0.4, 1.5, 2.45, corre((0.8, 0.8, 0.8)), marco=(0.06, 0.2, 0.42)), Pu(2.0, 4.3, 2.75, vitrina(cols=3)), R(0.15, 1.75, 2.55, 2.9, AZUL, ("BLUSAS DE MODA", 0.5, 0.17, BLANCA)), R(1.2, 3.9, 3.35, 4.25, BLANCA, ("PRESTA YA", 0.65, 0.3, (0.8, 0.25, 0.05)), ("empeños y préstamos", 0.25, 0.17, VERDE, FINA), d=0.04), V(0.9, 3.5, 4.5, 5.4, hoja=lambda m, f, h, d: m.plano(lambda u, y: f(u, y, d), *h, f.dir(0, 0, 1), "celosia", BLANCA), marco=0)], marco=0, bajo=(1.0, (0.1, 0.3, 0.55)), faroles=((1.5, 3.6),), cornisa_=0.4, c_cornisa=BLANCA),
    "AbarrotesExpres": casa("AbarrotesExpres", 6.3, (0.86, 0.8, 0.72), [Pu(1.6, 5.4, 2.7, abierto(4)), Pu(6.0, 11.0, 2.7, abierto(5)), Rayas(0.9, 11.6, 2.75, 1.3, ((0.85, 0.84, 0.78), (0.85, 0.84, 0.78), (0.6, 0.06, 0.05), (0.85, 0.84, 0.78), (0.08, 0.4, 0.28)), 0.5, 0.6),
        R(2.9, 9.9, 3.35, 4.75, (0.88, 0.85, 0.74), ("Walter's", 0.68, 0.5, (0.06, 0.36, 0.28), MANO, 2.2), d=0.12), L("EXPRÉS", 4.0, 4.2, 0.34, ROJO, "Arial Bold Italic.ttf", d=0.13), L("EXPRÉS", 8.8, 4.2, 0.34, ROJO, "Arial Bold Italic.ttf", d=0.13), V(1.6, 5.4, 4.9, 5.7, hoja=de_vidrio((0.4, 0.35, 0.3), 4), marco=0), V(6.4, 10.6, 4.9, 5.7, hoja=de_vidrio((0.4, 0.35, 0.3), 4), marco=0), percha(11.1, 11.9, 2.3, 4)], marco=0, manchas=((0.7, 4.0, 0.4), (11.2, 4.4, 0.35))),
    "CasaBarandal": casa("CasaBarandal", 6.6, (0.82, 0.74, 0.62), [Pu(0.5, 4.2, 2.7, abierto(4)), Pu(4.7, 5.7, 2.4, de_reja((0.6, 0.6, 0.6))), T(0.3, 4.4, 2.35, 1.3, (0.07, 0.33, 0.2), None, 0.85), Barandal(0.2, 6.2, 3.75), V(0.9, 2.9, 3.9, 5.5, marco=0), V(3.4, 5.4, 3.9, 5.5, marco=0), M(0, 6.3, 6.15, 6.6, 1.0, (0.8, 0.74, 0.66), "concreto"), percha(4.22, 4.66, 2.3, 1)], marco=0, manchas=((5.9, 2.9, 0.3),)),
    "RopaRosa": casa("RopaRosa", 6.5, (0.78, 0.74, 0.68), [Pu(0.5, 4.9, 2.7, abierto(5, 0.15)), R(0.1, 5.3, 2.95, 4.0, ROSA, ("LA CREMA DE REBECA", 0.6, 0.42, BLANCA, SERIF, 4.5), ("almacenes de ropa al menudeo", 0.2, 0.16, BLANCA, FINA), d=0.06), V(0.6, 3.3, 4.3, 5.9, marco=0, hoja=de_vidrio((0.15, 0.15, 0.15), 2)), Clima(4.4, 4.1), percha(0.02, 0.48, 2.5, 3, 3), percha(4.95, 5.6, 2.5, 6, 3)], marco=0, medidores=((5.4, 1.4),)),
    "CasonaTelas": casa("CasonaTelas", 7.6, (0.8, 0.75, 0.66), [Pu(2.3, 3.5, 2.8, abierto(2)), V(5.2, 6.5, 0.95, 2.9, reja=True, hoja=vidrio), V(8.4, 9.7, 0.95, 2.9, reja=True, hoja=vidrio), Pu(11.2, 12.4, 2.8, abierto(2)), Pu(14.2, 15.4, 2.8, de_tableros((0.12, 0.2, 0.34), 0.5)),
        *[V(u, u + 0.95, 4.35, 6.1, hoja=balconera, balcon=True) for u in (2.5, 6.0, 9.2, 12.4, 15.2)], R(5.0, 14.6, 3.2, 4.0, (0.5, 0.05, 0.05), ("MODATELA   ·   MODATELA   ·   MODATELA", 0.5, 0.42, (0.95, 0.88, 0.8), SERIF, 9.0), d=0.2), ojo(17.2, 4.7), Sillar(0.0, 0.5, -0.6, 7.2, (0.7, 0.66, 0.58))], marco=(0.72, 0.66, 0.56), zocalo=(0.9, (0.75, 0.7, 0.62), "cantera"), cornisa_=1.0, faroles=((1.2, 3.8), (17.2, 3.6)), g=0.2, manchas=((4.2, 2.2, 0.35), (16.6, 2.4, 0.4), (7.8, 5.6, 0.35))),
    "EsquinaSillar": casa("EsquinaSillar", 7.6, (0.92, 0.8, 0.66), [Sillar(0.0, 0.4, -0.5, 7.3)], lados={1: [V(1.0, 1.9, 4.35, 6.1, hoja=balconera, balcon=True)], 2: [], 3: [], 4: [], 5: [Pu(1.2, 2.5, 2.8, abierto(2)), R(1.0, 2.7, 3.1, 3.6, (0.5, 0.05, 0.05), ("MODATELA", 0.5, 0.22, BLANCA)), V(1.3, 2.3, 4.35, 6.1, hoja=balconera, balcon=True)]}, piedra="silleria", marco=CANT, cornisa_=1.0),
    # ---- acera sur
    "EsquinaPrieto": casa("EsquinaPrieto", 5.2, BLANCA, [Pu(0.5, 2.7, 2.7, abierto(2)), R(0.2, 3.1, 3.0, 4.1, (0.75, 0.78, 0.82), ("FARMACIA", 0.62, 0.34, AZUL, NEGRITA, 2.4), ("DEL ANDADOR", 0.25, 0.22, ROJO, NEGRITA, 2.0), d=0.3)], lados={4: [Pu(0.15, 1.6, 2.6, abierto(1))], 3: [Pu(0.5, 2.3, 2.6, corre(CLARA))], 5: [X(lambda m, f, n: pilastra(m, f, f.largo / 2, 0.9, n.bajo, n.piso + 3.4, 0.1, CANT))], 6: [X(lambda m, f, n: medidor(m, f, 0.9, n.piso + 1.6))], 7: []}, marco=CANT, cornisa_=0.8, zocalo=(0.9, (0.1, 0.18, 0.4)), fajas=((0.9, 1.15, 0.02, (0.55, 0.07, 0.06)),), manchas=((2.9, 4.5, 0.2),)),
    "BazarMochilas": casa("BazarMochilas", 6.6, (0.88, 0.84, 0.76), [Pu(0.4, 3.6, 2.65, abierto(3)), T(0.1, 3.9, 2.6, 1.3, (0.82, 0.8, 0.72), "BAZAR NAVARRETE", 0.55, tinta=TINTA), R(2.4, 3.8, 3.25, 3.7, (0.16, 0.22, 0.36), ("PILAS", 0.5, 0.26, BLANCA)), V(0.7, 1.6, 4.1, 5.7), V(2.5, 3.4, 4.1, 5.7), percha(0.02, 0.4, 2.4, 1, 3)], cornisa_=0.7),
    "CasaTurquesa": casa("CasaTurquesa", 6.3, (0.16, 0.45, 0.46), [Pu(0.6, 3.2, 2.65, abierto(3)), T(0.1, 3.7, 2.7, 1.1, (0.16, 0.24, 0.4), None, 0.5), Copete(0.3, 3.5, 3.45, CANT), V(1.4, 2.4, 4.3, 5.6, hoja=de_tablas(PUERTA), balcon=True), percha(0.05, 0.55, 2.4, 4, 3)], marco=CANT, cornisa_=0.8, c_cornisa=CANT, g=0.22),
    "PortadaGuinda": casa("PortadaGuinda", 5.9, (0.62, 0.06, 0.09), [Pu(1.1, 3.1, 3.2, de_tableros(PUERTA, 0.5, 4)), Copete(0.7, 3.5, 3.6, CANT), L("CAJA DEL CENTRO", 2.1, 4.85, 0.42, (0.9, 0.84, 0.72), SERIF, 3.6), Fr(0, 4.3, 4.45, 4.5, 0.03, BLANCA)], marco=CANT, g=0.28, bajo=(4.45, (0.62, 0.06, 0.09)), cornisa_=0.6, c_cornisa=CANT),
    "CasaCanario": casa("CasaCanario", 5.5, (0.9, 0.62, 0.07), [Pu(0.8, 4.2, 2.7, abierto(3)), T(0.5, 4.5, 2.65, 1.2, (0.12, 0.4, 0.4), "NOVEDADES Y JUEGOS", 0.6), percha(0.1, 0.75, 2.4, 2, 2), R(0.05, 0.6, 2.9, 4.6, (0.06, 0.08, 0.06), ("$", 0.8, 0.36, AMARILLO), ("ORO", 0.45, 0.2, AMARILLO), ("PLATA", 0.2, 0.15, AMARILLO), d=0.5)], marco=0, manchas=((3.4, 4.6, 0.3),)),
    "ModaCantera": casa("ModaCantera", 5.9, (0.9, 0.86, 0.78), [Pu(0.9, 6.4, 3.0, vitrina((0.7, 0.7, 0.68), 4)), L("Santorino", 3.7, 4.55, 0.95, (0.2, 0.13, 0.1), SERIF, 5.0, 0.08), Copete(0.5, 6.8, 3.4, CANT), Pu(7.4, 8.8, 2.9, abierto(2)), Pu(9.4, 10.6, 2.9, vitrina(cols=2)), R(9.3, 10.7, 3.35, 4.1, (0.45, 0.35, 0.25), ("CARGO", 0.5, 0.26, BLANCA))], marco=CANT, g=0.3, cornisa_=0.8),
    "CelularesCantera": casa("CelularesCantera", 5.7, BLANCA, [Pu(2.0, 4.0, 2.75, abierto(2)), Pu(4.7, 6.2, 2.75, abierto(2)), R(0.8, 1.75, 0.5, 2.3, (0.1, 0.08, 0.25), ("CelMóvil", 0.88, 0.18, BLANCA), ("Celulares", 0.7, 0.15, BLANCA, FINA), ("accesorios", 0.52, 0.13, BLANCA, FINA), ("reparación", 0.38, 0.13, BLANCA, FINA), d=0.03), Sillar(0.0, 0.55, -0.5, 5.2, CANT), V(2.6, 3.4, 3.9, 4.9, reja=True)], marco=CANT, zocalo=(0.8, (0.06, 0.12, 0.4)), cornisa_=0.8, manchas=((1.2, 3.6, 0.35),)),
    "CasonaGuinda": casa("CasonaGuinda", 6.9, GUINDA, [Pu(1.3, 2.7, 3.0, de_tableros(PUERTA, 0.0, 4)), Copete(0.8, 3.2, 3.45, CANT), V(1.6, 2.4, 4.3, 5.7, reja=True, hoja=de_tablas(PUERTA)), R(1.25, 2.75, 3.05, 3.45, BLANCA, ("OCHO", 0.5, 0.3, TINTA), d=0.3), Pil(0.9, 0.5, None, 3.4, 0.1, CANT), Pil(3.1, 0.5, None, 3.4, 0.1, CANT)], marco=CANT, g=0.22, cornisa_=0.9, medidores=((4.1, 1.6),), faroles=((4.9, 3.6),), manchas=((4.8, 1.9, 0.4), (5.3, 4.4, 0.35))),
    "BolsasTejadillo": casa("BolsasTejadillo", 5.6, (0.75, 0.7, 0.62), [Pu(0.8, 3.1, 2.6, abierto(2)), Pu(3.7, 6.4, 2.6, abierto(3)), X(lambda m, f, n: tejadillo(m, f, 0.5, 6.7, n.piso + 2.9, 0.8)), percha(3.12, 3.68, 2.4, 5, 3), percha(6.42, 6.95, 2.4, 1, 3), V(1.2, 2.6, 4.0, 5.0, hoja=de_reja(), marco=CANT)], marco=0, manchas=((4.6, 4.2, 0.4),)),
    "ZapateriaCantera": casa("ZapateriaCantera", 6.1, BLANCA, [Pu(0.9, 3.6, 2.9, abierto(3)), Pu(4.9, 7.6, 2.9, abierto(3)), Copete(0.4, 4.1, 3.4, CANT), Copete(4.4, 8.1, 3.4, CANT), T(0.6, 4.0, 2.75, 1.1, BLANCA, "Santillán", 0.4, tinta=(0.1, 0.16, 0.36)), T(4.6, 8.0, 2.75, 1.1, BLANCA, "Santillán", 0.4, tinta=(0.1, 0.16, 0.36)), L("Santillán", 4.3, 4.9, 0.95, (0.06, 0.26, 0.5), SERIF, 5.2, 0.1)], marco=CANT, g=0.3, cornisa_=0.8),
    "CasaReja": casa("CasaReja", 5.4, (0.78, 0.6, 0.5), [Pu(0.7, 3.3, 2.75, de_reja((0.12, 0.1, 0.1))), R(0.6, 3.4, 3.2, 3.8, (0.2, 0.3, 0.2), ("ESTACIONAMIENTO", 0.5, 0.22, BLANCA, NEGRITA, 2.4))], marco=CANT, cornisa_=0.5, manchas=((3.6, 2.0, 0.25),)),
    "JugueteriaToldo": casa("JugueteriaToldo", 5.6, (0.66, 0.44, 0.34), [Pu(0.8, 4.6, 2.7, abierto(4)), Pu(5.4, 9.2, 2.7, abierto(4)), Rayas(0.3, 9.7, 2.7, 1.2, ((0.05, 0.12, 0.4), (0.14, 0.2, 0.3)), 0.5, 0.8), percha(4.65, 5.35, 2.4, 3, 2), Pil(0.35, 0.45, None, 3.2, 0.08, CANT), V(4.4, 5.6, 4.2, 5.0, marco=CANT)], marco=0, cornisa_=0.6, c_cornisa=CANT, manchas=((2.4, 4.3, 0.4), (8.2, 4.5, 0.35))),
    "LentesEncalada": casa("LentesEncalada", 5.5, (0.86, 0.82, 0.74), [Pu(0.6, 3.4, 2.65, abierto(3)), Pu(6.0, 8.6, 2.65, corre(CLARA)), T(0.3, 3.8, 2.6, 1.1, (0.7, 0.66, 0.55), None, 0.5), V(4.2, 5.4, 1.0, 2.7, marco=0, hoja=vidrio), R(6.2, 8.4, 2.95, 3.6, (0.12, 0.35, 0.3), ("ÓPTICA CLARA", 0.5, 0.24, BLANCA, NEGRITA, 1.9)), percha(3.45, 4.1, 2.3, 6, 2)], marco=0, cornisa_=0.5, c_cornisa=GRIS, medidores=((5.7, 1.6),)),
    "CasaLlave": casa("CasaLlave", 6.4, (0.92, 0.91, 0.87), [X(llave), L("Copelia", 5.0, 4.6, 0.75, (0.03, 0.12, 0.4), "Arial Rounded Bold.ttf", 3.8, 0.1), Pu(3.2, 7.4, 2.9, vitrina((0.2, 0.25, 0.4), 4)), M(2.8, 7.9, 3.15, 3.45, 0.9, (0.1, 0.2, 0.42))], lados={1: [Pu(1.4, 3.8, 2.8, abierto(3)), R(1.3, 3.9, 3.1, 3.7, (0.85, 0.86, 0.84), ("ANDADOR MORELOS", 0.5, 0.22, AZUL, NEGRITA, 2.2), d=0.04)]}, marco=0, bajo=(3.0, (0.9, 0.9, 0.86)), cornisa_=0.4, c_cornisa=BLANCA, manchas=((1.4, 1.4, 0.35),)),
}

if __name__ == "__main__":
    Calle("morelos").construir(RECETAS)
