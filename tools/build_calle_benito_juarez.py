"""Calle benito_juarez: Benito Juárez, de Madero a Mariano Silva. Referencias: refs/calles/08_benito_juarez.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_benito_juarez.py [-- Caramelos ...]

Acera norte (Block_Centro_10) desde Melchor Ocampo: EsteticaPan … MuroPiedraPorton. Acera sur (Block_Centro_13) desde
Mariano Silva: CasaAbandonada … Caramelos; y (Block_Centro_12) tras el Santuario: EsquinaCultura … FarmaciaPepe.
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, GRISACEA = (0.98, 0.97, 0.94), (0.82, 0.74, 0.58), (0.62, 0.6, 0.56)
CANT, PIEDRA = (1.0, 0.86, 0.76), (1.0, 0.95, 0.86)
ROJO, AZUL, VERDE, AMARILLO = (0.6, 0.03, 0.03), (0.03, 0.09, 0.33), (0.04, 0.3, 0.13), (0.85, 0.5, 0.06)
VINO, LADRILLO, ROSADA = (0.4, 0.05, 0.04), (0.6, 0.24, 0.14), (0.78, 0.5, 0.42)
CLARA, TINTA, NOGAL, FIERRO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.36, 0.15, 0.07), (0.07, 0.07, 0.08)
abierto = lambda cols=3, baja=0.35: media_cortina(baja, CLARA, cols=cols)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)
oscura = de_vidrio((0.12, 0.12, 0.13), 4)
madera = de_tableros(NOGAL, 0.6, 4)
reja_negra = de_reja(FIERRO)


def garage(m, f, h, d):
    """Portón blanco de tableros con montante de abanicos."""
    de_tableros((0.82, 0.82, 0.8), 0.55, 5)(m, f, h, d)


def triplay(m, f, h, d):
    """Vano tapiado con hojas de triplay."""
    m.plano(lambda u, y: f(u, y, d + 0.2), *h[:4], f.dir(0, 0, 1), "liso", (0.6, 0.38, 0.13))
    if not lejos():
        for u in np.arange(h[0] + 1.2, h[1], 1.2):
            caja(m, f, u - 0.01, u + 0.01, h[2], h[3], d + 0.2, d + 0.21, "liso", (0.35, 0.2, 0.06), "uUD")


def corredor(us, y0, y1, alto_y, color):
    """Fila de ventanas corridas de un piso alto."""
    return [V(a, b, y0, y1, marco=0, hoja=de_vidrio((0.3, 0.3, 0.32), max(2, round((b - a) / 0.8)))) for a, b in us]


def grieta(u, y, alto, semilla):
    def f_(m, f, n):
        if lejos():
            return
        al = np.random.default_rng(semilla)
        p, q = (u, n.piso + y), []
        for i in range(9):
            q.append(p)
            p = (p[0] + al.uniform(-0.13, 0.13), p[1] - alto / 9)
        for a, b in zip(q, q[1:]):
            m.cara([f(a[0] - 0.012, a[1], 0.006), f(a[0] + 0.012, a[1], 0.006), f(b[0] + 0.012, b[1], 0.006), f(b[0] - 0.012, b[1], 0.006)], f.dir(0, 0, 1), "liso", (0.03, 0.03, 0.03), [(0.3, 0.3)] * 4)
    return X(f_)


def vientre(u, y, ancho=2.3):
    """Balcón curvo macizo del edificio Caramelos."""
    def f_(m, f, n):
        Y, k = n.piso + y, 4 if lejos() else 10
        q = [(u - ancho / 2 + ancho * i / k, 0.18 + 0.62 * math.sin(math.pi * i / k) ** 0.8) for i in range(k + 1)]
        for a, b in zip(q, q[1:]):
            m.cara([f(a[0], Y, a[1]), f(b[0], Y, b[1]), f(b[0], Y + 0.95, b[1]), f(a[0], Y + 0.95, a[1])], f.dir(0, 0, 1), "cantera", ROSADA)
            m.cara([f(a[0], Y + 0.95, a[1]), f(b[0], Y + 0.95, b[1]), f(b[0], Y + 0.95, 0), f(a[0], Y + 0.95, 0)], (0, 1, 0), "cantera", ROSADA)
            m.cara([f(a[0], Y, a[1]), f(b[0], Y, b[1]), f(b[0], Y - 0.25, 0), f(a[0], Y - 0.25, 0)], f.dir(0, -1, 0.3), "cantera", [0.8 * c for c in ROSADA])
    return X(f_)


def enredadera(u0, u1, y):
    """Macetas y guías que cuelgan del pretil."""
    def f_(m, f, n):
        if lejos():
            return
        al = np.random.default_rng(int(u0 * 10))
        for u in np.arange(u0, u1, 0.09):
            h, a = al.uniform(0.3, 1.0), al.uniform(0.06, 0.2)
            m.doble([f(u, n.piso + y, 0.1), f(u + 0.16, n.piso + y, 0.12), f(u + 0.1, n.piso + y - h, 0.05 + a), f(u - 0.04, n.piso + y - h * 0.9, 0.05)], f.dir(0, 0.3, 1), "hojas", (0.55, 0.85, 0.4))
    return X(f_)


RECETAS = {
    # ---- acera norte
    "EsteticaPan": casa("EsteticaPan", 9.8, (0.72, 0.55, 0.42), [Pu(0.4, 4.3, 2.8, abierto(4)), T(0.1, 4.6, 2.8, 1.2, (0.2, 0.24, 0.28), "TELAS Y MODA", 0.4), Pu(5.2, 8.0, 2.7, vitrina(cols=3, zocalo=0.6)), Pu(8.3, 9.3, 2.6, de_tablas(FIERRO)), R(4.9, 9.6, 3.0, 4.1, (0.7, 0.8, 0.82), ("NEFERTARI", 0.62, 0.42, (0.2, 0.15, 0.06), SERIF, 3.4), ("centro de estética", 0.22, 0.2, TINTA, FINA), d=0.35),
        *corredor(((0.6, 3.4), (4.4, 7.0), (7.6, 9.4)), 4.9, 6.3, 0, 0), *corredor(((0.6, 3.4), (4.4, 7.0), (7.6, 9.4)), 7.4, 8.8, 0, 0)], marco=0, faroles=((4.6, 4.5),)),
    "CasaRojaToldo": casa("CasaRojaToldo", 6.9, VINO, [Pu(0.6, 3.1, 2.65, corre(BLANCA)), Rayas(0.2, 3.6, 2.65, 0.8, ((0.1, 0.4, 0.28), (0.85, 0.84, 0.8), (0.7, 0.55, 0.15)), 0.6, 0.45), V(0.9, 2.5, 4.6, 5.8, marco=BLANCA, hoja=aluminio), R(1.1, 2.4, 3.5, 4.2, HUESO, ("costuras", 0.5, 0.24, TINTA, MANO)), Pu(4.1, 7.3, 3.0, garage, marco=BLANCA), V(4.4, 5.4, 4.2, 5.8, marco=BLANCA), V(6.1, 7.1, 4.2, 5.8, marco=BLANCA)], marco=BLANCA, cornisa_=0.6, c_cornisa=BLANCA, faroles=((3.8, 4.8),), medidores=((3.7, 1.6),)),
    "OpticaBalcon": casa("OpticaBalcon", 6.9, VINO, [Pu(0.8, 4.6, 2.75, corre(BLANCA)), R(0.2, 4.8, 2.9, 3.5, (0.55, 0.06, 0.06), ("ÓPTICA VISIÓN", 0.5, 0.34, BLANCA, NEGRITA, 3.4)), L("ÓPTICA VISIÓN", 2.7, 1.5, 0.26, TINTA, SERIF, 2.2, -0.2), Pu(5.4, 9.2, 2.75, corre(BLANCA)), R(5.1, 9.5, 2.9, 3.5, (0.78, 0.76, 0.7), ("Lucrecia", 0.6, 0.38, TINTA, MANO), d=0.06), Barandal(0, 9.6, 3.85, 0.9), V(0.9, 1.9, 3.9, 5.9, marco=BLANCA), V(2.6, 3.6, 3.9, 5.9, marco=BLANCA), V(6.4, 8.4, 4.8, 5.7, marco=BLANCA)], marco=0, bajo=(2.9, BLANCA), medidores=((0.35, 1.6), (0.6, 1.6)), cornisa_=0.5, c_cornisa=BLANCA),
    "CasaPiedraRejas": casa("CasaPiedraRejas", 6.1, PIEDRA, [V(2.4, 3.7, 1.0, 3.8, reja=True, hoja=oscura), Pu(4.6, 5.8, 3.7, reja_negra), V(6.7, 8.0, 1.0, 3.8, reja=True, hoja=oscura), Pu(8.9, 10.2, 3.5, reja_negra), Copete(2.0, 4.1, 4.15, CANT), Copete(4.3, 6.1, 4.1, CANT), Copete(6.3, 8.4, 4.15, CANT), Sillar(0.0, 0.5, -0.3, 5.8, CANT)], piedra="mamposteria", marco=CANT, g=0.24, cornisa_=1.0, faroles=((5.2, 5.0),)),
    "BoutiquePiedra": casa("BoutiquePiedra", 6.1, PIEDRA, [V(0.9, 2.2, 1.0, 3.8, reja=True, hoja=oscura), Copete(0.5, 2.6, 4.15, CANT), Pu(4.6, 7.2, 3.0, reja_negra), T(4.0, 8.2, 3.0, 1.1, BLANCA, "Boutique Marie", 1.0, curvo=True, tinta=TINTA), percha(8.0, 9.1, 2.4, 5)], piedra="mamposteria", marco=CANT, g=0.28, cornisa_=1.0),
    "NotariaPiedra": casa("NotariaPiedra", 6.3, PIEDRA, [Pu(0.6, 1.8, 2.7, reja_negra), V(3.0, 4.5, 0.95, 3.9, reja=True, hoja=oscura), Copete(2.6, 4.9, 4.25, CANT), Pu(6.6, 9.8, 3.8, de_tableros(FIERRO, 0.6, 4)), Copete(6.1, 10.3, 4.3, CANT), L("NOTARÍA 13", 3.2, 5.35, 0.55, (0.1, 0.09, 0.08), SERIF, 4.0, 0.08)], piedra="mamposteria", marco=CANT, g=0.34, cornisa_=1.0, medidores=((2.4, 1.9),)),
    "MuroPiedraPorton": casa("MuroPiedraPorton", 6.4, PIEDRA, [Pu(2.6, 5.9, 3.5, de_tablas(FIERRO)), Pu(14.2, 15.6, 3.6, de_tableros(NOGAL, 0.6, 5)), Fr(6.3, 13.6, 0.7, 0.85, 0.1, CANT), Fr(5.6, 17.2, 4.7, 4.85, 0.12, CANT)], piedra="mamposteria", marco=CANT, g=0.3, cornisa_=0.7),
    # ---- acera sur
    "CasaAbandonada": casa("CasaAbandonada", 6.2, GRISACEA, [Pu(2.2, 3.7, 3.3, reja_negra, arco=0.35), L("UZI", 0.9, 1.3, 1.0, (0.05, 0.3, 0.24), "Arial Rounded Bold.ttf", 1.9, 0.01), Graf(4.4, 2.5, "o-O", (0.25, 0.15, 0.4), 0.45), grieta(1.5, 5.8, 2.6, 4)],
        lados={3: [], 4: [], 5: [Pu(0.2, 2.6, 3.0, triplay)], 6: [Pu(0.15, 2.7, 3.0, triplay)]}, marco=(0.8, 0.72, 0.64), g=0.2, cornisa_=0.9, c_cornisa=(0.7, 0.62, 0.55), manchas=((0.8, 4.4, 0.8), (3.0, 5.0, 0.6), (4.6, 1.0, 0.5), (4.2, 3.9, 0.5), (1.2, 2.5, 0.4))),
    "Ferretero": casa("Ferretero", 9.6, HUESO, [Pu(0.7, 6.8, 2.8, abierto(5, 0.2)), R(0.0, 7.5, 3.05, 4.5, (0.05, 0.07, 0.16), ("CENTRO", 0.68, 0.46, BLANCA, NEGRITA, 2.2), ("FERRETERO", 0.3, 0.46, BLANCA, NEGRITA, 3.2), d=0.4), *corredor(((0.3, 7.2),), 4.8, 6.2, 0, 0), M(0, 7.5, 6.4, 7.3, 0.5, (1.1, 1.0, 0.85), "concreto"), *corredor(((0.6, 6.9),), 7.6, 8.9, 0, 0)], marco=0),
    "ImagenSalon": casa("ImagenSalon", 9.6, HUESO, [Pu(0.5, 5.8, 2.8, abierto(5, 0.1)), R(0.0, 6.3, 3.05, 4.4, (0.1, 0.09, 0.09), ("Imagina", 0.58, 0.6, (0.75, 0.75, 0.75), FINA, 3.0), ("salón y estudio", 0.2, 0.16, CLARA, FINA), d=0.4), *corredor(((0.3, 6.0),), 4.8, 6.2, 0, 0), M(0, 6.3, 6.4, 7.3, 0.5, (1.1, 1.0, 0.85), "concreto"), *corredor(((0.6, 5.7),), 7.6, 8.9, 0, 0)], marco=0),
    "MuebleriaAguila": casa("MuebleriaAguila", 9.4, HUESO, [Pu(0.5, 3.4, 2.7, corre((0.5, 0.12, 0.08))), Pu(4.1, 10.2, 2.8, vitrina(FIERRO, 6)), Pu(10.6, 16.9, 2.8, vitrina(FIERRO, 6)), R(0.0, 17.5, 2.95, 4.1, (0.09, 0.08, 0.08), ("MUEBLERÍA  ÁGUILA", 0.5, 0.56, (0.62, 0.6, 0.56), SERIF, 9.5), d=0.35), M(0, 17.5, 4.7, 4.95, 0.9, (1.1, 0.98, 0.8), "concreto"),
        *[V(u, u + 2.6, 5.5, 7.2, marco=0, hoja=aluminio) for u in (1.2, 5.6, 9.9, 13.8)], M(0, 17.5, 7.7, 7.95, 1.0, (1.1, 0.98, 0.8), "concreto"), *[Pil(u, 0.3, 4.95, 7.7, 0.5, HUESO) for u in (0.2, 4.7, 9.0, 13.2, 17.2)]], marco=0),
    "CasonaCuarteada": casa("CasonaCuarteada", 6.2, (0.72, 0.68, 0.6), [V(2.9, 4.7, 1.0, 3.9, hoja=de_tablas(NOGAL), reja=True), V(6.6, 8.0, 1.0, 3.9, hoja=de_tablas(NOGAL), reja=True), Pu(9.3, 10.8, 3.7, madera), Fr(0, 11.7, 4.9, 5.05, 0.08, (0.75, 0.68, 0.6)), grieta(5.7, 5.9, 2.0, 8), enredadera(5.0, 6.4, 5.9)], marco=(0.85, 0.74, 0.64), g=0.22, cornisa_=0.9, c_cornisa=(0.75, 0.66, 0.58), zocalo=(0.8, (0.5, 0.42, 0.36)), faroles=((1.4, 4.2),), manchas=((1.4, 5.5, 0.7), (5.5, 2.2, 0.8), (8.7, 5.4, 0.6), (2.0, 1.7, 0.5), (11.2, 2.8, 0.45), (6.8, 5.5, 0.5))),
    "LadrilloBufete": casa("LadrilloBufete", 10.3, LADRILLO, [Pu(2.2, 4.7, 2.8, corre(TINTA)), Pu(5.0, 7.4, 2.8, reja_negra), Pu(7.9, 11.3, 2.8, corre((0.5, 0.14, 0.08))), L(":)", 3.45, 1.5, 1.0, BLANCA, "Arial Rounded Bold.ttf", 0.9, -0.2), R(4.6, 8.2, 3.5, 4.3, (0.74, 0.7, 0.78), ("Buffet Clásico", 0.5, 0.36, (0.25, 0.1, 0.4), MANO, 2.8), d=0.06), R(5.0, 11.4, 3.0, 3.35, (0.3, 0.04, 0.03), ("NO ESTACIONARSE · SE USA GRÚA", 0.5, 0.18, AMARILLO, NEGRITA, 4.6), d=0.05),
        V(0.3, 11.5, 4.7, 6.8, marco=0, hoja=de_vidrio((0.2, 0.2, 0.22), 9)), M(0, 11.8, 7.0, 7.25, 0.3, LADRILLO), V(1.6, 3.0, 8.0, 9.4, marco=0, hoja=aluminio), V(5.2, 6.6, 8.0, 9.4, marco=0, hoja=aluminio), V(8.8, 10.2, 8.0, 9.4, marco=0, hoja=aluminio)], marco=0, medidores=((1.6, 1.6),)),
    "Caramelos": casa("Caramelos", 9.9, (0.86, 0.6, 0.5), [Pu(0.9, 4.2, 2.9, vitrina(cols=3, zocalo=0.5)), R(0.9, 3.0, 3.1, 3.6, BLANCA, ("Banco Lerma", 0.5, 0.2, (0.5, 0.08, 0.2), NEGRITA, 1.7)), Pu(5.0, 9.2, 2.9, abierto(4, 0.1)), Pu(9.9, 13.3, 2.9, vitrina(cols=3, zocalo=0.5)), R(10.0, 13.2, 3.0, 3.75, (0.75, 0.6, 0.3), ("Karamela's", 0.5, 0.4, (0.35, 0.06, 0.04), MANO, 2.4)), Pu(14.0, 17.6, 2.9, vitrina(cols=3, zocalo=0.5)), R(13.8, 18.2, 3.0, 3.7, BLANCA, ("FARMACIA DEL BARRIO", 0.5, 0.3, AZUL, NEGRITA, 3.7), d=0.2),
        M(0, 19.13, 4.0, 4.35, 0.4, ROSADA, "cantera"), *[vientre(u, 4.6) for u in (3.0, 7.6, 12.2, 16.8)], *[V(u - 0.8, u + 0.8, 5.5, 7.0, marco=0, hoja=aluminio, arco=0.5) for u in (3.0, 7.6, 12.2, 16.8)], M(0, 19.13, 7.8, 8.8, 0.5, ROSADA, "cantera")],
        lados={1: [], 2: [M(0, 1.97, 7.8, 8.8, 0.5, ROSADA, "cantera"), M(0, 1.97, 4.0, 4.35, 0.4, ROSADA, "cantera")], 3: [M(0, 1.98, 7.8, 8.8, 0.5, ROSADA, "cantera"), M(0, 1.98, 4.0, 4.35, 0.4, ROSADA, "cantera")], 4: [], 5: [], 6: []}, piedra="silleria", marco=0, pretil=0.6),
    # ---- acera sur, tras el Santuario
    "EsquinaCultura": casa("EsquinaCultura", 7.2, (0.82, 0.4, 0.12), [R(0.0, 2.3, 4.2, 5.4, (0.1, 0.25, 0.5), ("REGALOS", 0.5, 0.3, BLANCA, NEGRITA, 1.8))], lados={3: [Pu(0.8, 5.8, 2.9, abierto(4)), R(0.4, 6.2, 3.1, 3.7, AZUL, ("REGALOS · RECARGAS", 0.5, 0.34, BLANCA, NEGRITA, 4.8)), R(0.3, 6.4, 4.3, 5.8, BLANCA, ("PAPELERÍA", 0.72, 0.4, ROJO), ("LA CULTURA", 0.3, 0.6, AZUL, NEGRITA, 4.9), d=0.2)], 4: [], 5: [], 6: []}, marco=0, zocalo=(0.6, (0.4, 0.12, 0.04)), cornisa_=0.5, c_cornisa=HUESO),
    "CasaPiedraJardin": casa("CasaPiedraJardin", 5.9, PIEDRA, [Pu(0.8, 1.9, 3.4, de_tableros((0.12, 0.2, 0.17), 0.5, 4)), V(3.0, 4.1, 1.4, 3.8, reja=True, hoja=oscura), V(5.6, 6.7, 1.4, 3.8, reja=True, hoja=oscura), Copete(0.4, 2.3, 3.8, CANT), enredadera(0.4, 7.4, 5.9), X(lambda m, f, n: [caja(m, f, 0.1, 7.7, n.piso + 8.1, n.piso + 8.22, -3.2, 0.1, "hierro", (2.2, 1.4, 1.0), "uUyYDd")] + [caja(m, f, u - 0.06, u + 0.06, n.piso + 5.9, n.piso + 8.1, -0.15, -0.03, "concreto", caras="uUDd") for u in (0.3, 2.7, 5.1, 7.5)])], piedra="mamposteria", marco=CANT, g=0.2, cornisa_=0.8, faroles=((2.5, 4.4),)),
    "EdificioPersianas": casa("EdificioPersianas", 7.4, HUESO, [V(0.4, 5.6, 2.2, 3.7, marco=0, hoja=de_vidrio((0.1, 0.09, 0.09), 7), reja=True), V(0.3, 8.5, 5.2, 6.6, marco=0, hoja=de_vidrio((0.1, 0.09, 0.09), 10)), Pu(6.1, 8.4, 2.8, reja_negra), Fr(0, 8.8, 4.2, 4.4, 0.15, HUESO), M(0, 8.8, 6.9, 7.4, 0.4, (1.1, 1.0, 0.85), "concreto")], marco=0, zocalo=(1.6, (0.5, 0.32, 0.22))),
    "PapeleriaMetal": casa("PapeleriaMetal", 9.4, (0.55, 0.56, 0.56), [Pu(0.4, 4.4, 2.8, abierto(4, 0.1)), R(0.2, 4.6, 2.95, 3.5, (0.78, 0.78, 0.76), ("PAPELERÍA NUBE", 0.5, 0.32, (0.25, 0.1, 0.2), NEGRITA, 3.5)), V(0.3, 4.5, 4.0, 8.6, marco=0, hoja=de_vidrio((0.5, 0.52, 0.54), 5))], marco=0),
    "Dentalia": casa("Dentalia", 6.9, BLANCA, [Pu(0.4, 1.6, 2.8, vitrina(cols=1)), Pu(2.9, 5.5, 2.9, vitrina(cols=2)), R(1.4, 4.9, 3.5, 4.5, (0.85, 0.87, 0.88), ("DENTALIA", 0.64, 0.4, AZUL, NEGRITA, 2.7), ("laboratorio dental", 0.24, 0.17, TINTA, FINA))], marco=0, faroles=((3.9, 5.9),), cornisa_=0.3, c_cornisa=BLANCA),
    "EdificioPuente": casa("EdificioPuente", 9.4, GRISACEA, [Pu(0.5, 3.6, 2.75, abierto(3)), R(0.2, 3.9, 2.85, 3.35, HUESO, ("CERRAJERÍA Y REGALOS", 0.5, 0.2, (0.35, 0.2, 0.1), NEGRITA, 3.0), d=0.3), Pu(4.4, 9.0, 3.2, de_vidrio((0.3, 0.3, 0.3), 4)), M(0, 9.4, 3.7, 4.9, 0.5, (1.05, 1.03, 1.0), "concreto"), V(4.6, 9.0, 5.6, 7.4, marco=0, hoja=de_tablas((0.3, 0.2, 0.15))), V(1.0, 2.6, 5.6, 7.4, marco=0, arco=0.7), X(lambda m, f, n: reja(m, f, (4.5, 9.1, n.piso + 5.5, n.piso + 7.5), 0.05))], marco=0),
    "CasonaAmarilla": casa("CasonaAmarilla", 6.4, AMARILLO, [Pu(1.0, 3.0, 3.7, abierto(2, 0.1)), Pu(4.9, 6.9, 3.7, abierto(2, 0.1)), Pu(8.9, 10.8, 3.8, madera), *[Copete(a, b, 4.2, CANT) for a, b in ((0.5, 3.5), (4.4, 7.4), (8.4, 11.3))], R(3.2, 5.0, 4.95, 5.7, (0.45, 0.62, 0.78), ("BICICLETAS", 0.5, 0.24, AZUL, NEGRITA, 1.5), d=0.05), percha(1.1, 2.9, 2.6, 2, 1)], marco=CANT, g=0.28, cornisa_=0.9, zocalo=(0.45, (0.5, 0.2, 0.05)), faroles=((3.95, 3.7), (7.9, 3.7), (11.6, 3.7)), manchas=((7.8, 5.2, 0.3),)),
    "FarmaciaPepe": casa("FarmaciaPepe", 6.4, BLANCA, [Pu(0.9, 2.7, 3.8, madera), Copete(0.5, 3.1, 4.3, CANT), Pu(5.0, 6.5, 3.6, vitrina(cols=2)), Copete(4.6, 6.9, 4.1, CANT), L("DOCTOR PEPE", 3.75, 5.0, 0.36, (0.45, 0.46, 0.48), NEGRITA, 2.6, 0.08), L("FARMACIA", 3.75, 4.55, 0.3, (0.45, 0.46, 0.48), NEGRITA, 1.7, 0.08), Fr(0, 7.15, 5.5, 6.3, 0.02, (0.5, 0.12, 0.1))],
        lados={1: [Pil(1.4, 1.2, None, 5.6, 0.14, CANT)], 2: [], 3: [Pu(1.0, 4.0, 3.2, abierto(3)), L("FARMACIA DOCTOR PEPE", 2.5, 4.4, 0.34, (0.45, 0.46, 0.48), NEGRITA, 4.0, 0.08)]}, marco=CANT, g=0.26, cornisa_=0.8, zocalo=(1.2, (0.55, 0.13, 0.08)), fajas=((1.2, 1.28, 0.02, (0.5, 0.12, 0.1)),), faroles=((6.9, 4.9),), manchas=((4.0, 2.3, 0.3), (0.4, 3.0, 0.2))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("benito_juarez").construir(RECETAS)
