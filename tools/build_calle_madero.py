"""Calle madero: Francisco I. Madero y Mariano Jiménez. Referencias: refs/calles/18_madero.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_madero.py [-- CentroMedico ...]

Madero: AmarillaCortina … CoralCantera (Block_Centro_12) y PiedraPorton … CentroMedico (Block_Centro_09).
Mariano Jiménez: LocalesMarquesina … SilleriaPortada (Block_Centro_07) y TerrazaBlanca … RopaRosa (Block_Centro_02).
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

AMARILLA, MARFIL = (0.92, 0.6, 0.08), (0.88, 0.84, 0.76)
tienda = lambda u0, u1, alto=2.8: Pu(u0, u1, alto, abierto(max(2, round((u1 - u0) / 1.2)), 0.05))


def Aleta(u, y0, y1, sale=0.6, ancho=0.2, color=(0.85, 0.78, 0.66)):
    return X(lambda m, f, n: caja(m, f, u - ancho / 2, u + ancho / 2, n.piso + y0, n.piso + y1, 0, sale, "concreto", color, "uUyYD"))


def franja(u1):
    """Bandas grises, loseta y ventanas del centro médico."""
    vs = [u for u in np.arange(0.9, u1 - 1.4, 3.1)]
    return [Loseta_(0, u1), M(0, u1, 3.35, 3.5, 0.08, MARFIL), M(0, u1, 4.4, 6.3, 0.02, (0.25, 0.28, 0.28)), M(0, u1, 8.2, 10.0, 0.02, (0.25, 0.28, 0.28)),
            *[q for u in vs for q in (V(u, u + 1.4, 1.9, 2.9, marco=0, hoja=oscura, reja=True), V(u, u + 1.5, 4.8, 6.0, marco=0, hoja=aluminio), V(u, u + 1.5, 7.2, 8.0, marco=0, hoja=aluminio))]]


def Loseta_(u0, u1):
    return Azulejo(u0, u1, 0.0, 1.8, (0.82, 0.76, 0.66), (0.86, 0.8, 0.7))


RECETAS = {
    # ------------------------------------------------ Madero, B12
    "AmarillaCortina": casa("AmarillaCortina", 6.4, AMARILLA, [tienda(0.9, 3.1), Pu(3.9, 5.9, 2.8, corre(AMARILLA)), V(1.3, 2.7, 4.0, 5.1, marco=AMARILLA, hoja=de_tablas(AMARILLA)), V(4.2, 5.6, 4.0, 5.1, marco=AMARILLA, hoja=de_tablas(AMARILLA)), Copete(1.0, 3.0, 5.3, AMARILLA), Copete(3.9, 5.9, 5.3, AMARILLA), L("MODA 17", 3.5, 3.1, 0.4, ROJO, NEGRITA, 2.4, 0.04)], marco=0, g=0.14, manchas=((0.5, 1.4, 0.3),)),
    "RojaVestidos": casa("RojaVestidos", 6.6, (0.6, 0.02, 0.04), [tienda(0.7, 2.6, 3.0), *[V(u, u + 0.4, 4.6, 6.0, marco=0, hoja=oscura) for u in (0.6, 1.45, 2.3)], Pil(0.2, 0.35, None, 6.5, 0.12, (0.6, 0.02, 0.04)), Pil(3.1, 0.35, None, 6.5, 0.12, (0.6, 0.02, 0.04))], marco=0),
    "NoviasVerde": casa("NoviasVerde", 4.2, (0.45, 0.45, 0.22), [tienda(0.45, 3.65, 2.8), Rayas(0.2, 3.9, 3.0, 0.8, [(0.2, 0.35, 0.45), BLANCA], 0.3, 0.24), M(0, 4.1, 3.6, 3.95, 0.25, GRISACEA, "concreto")], marco=0),
    "LocalNegroMadero": casa("LocalNegroMadero", 4.4, (0.1, 0.1, 0.1), [tienda(0.9, 4.1), M(0, 5.0, 3.4, 4.0, 0.2, CLARA, "concreto")], marco=0),
    "CasaPortonGrisMadero": casa("CasaPortonGrisMadero", 5.8, (0.75, 0.68, 0.6), [Pu(1.0, 4.4, 2.9, de_tablas((0.36, 0.38, 0.42))), V(5.0, 6.1, 1.0, 2.8, hoja=oscura, reja=True), Sillar(6.65, 6.95, 0, 5.6)], marco=CANTERA, g=0.16, cornisa_=0.5),
    "BoticaBlanca": casa("BoticaBlanca", 6.6, BLANCA, [*[q for u in (1.9, 5.2, 8.6) for q in (Pu(u, u + 1.2, 3.0, de_tableros((0.1, 0.07, 0.05), 0.7, 4)), Copete(u - 0.35, u + 1.55, 3.3))], R(3.4, 6.6, 4.0, 4.8, (0.75, 0.82, 0.88), ("BOTICA MADERO", 0.5, 0.34, (0.1, 0.3, 0.4), NEGRITA, 2.8), d=0.2), R(6.7, 8.2, 2.0, 3.3, (0.85, 0.88, 0.86), ("B+", 0.6, 0.6, (0.1, 0.4, 0.5), NEGRITA), ("homeopatía", 0.2, 0.18, NARANJA, NEGRITA, 1.2), d=0.1), R(0.5, 1.6, 0.9, 2.0, CLARA, ("HORARIO", 0.7, 0.2, TINTA, NEGRITA, 0.8), ("9 a 20 h", 0.35, 0.18, TINTA, FINA), d=0.03), Sillar(11.35, 11.65, 0, 6.4)], marco=CANTERA, g=0.2, cornisa_=0.8),
    "CoralCantera": casa("CoralCantera", 5.6, (0.72, 0.28, 0.12), [Pu(0.9, 2.2, 2.9, de_tableros(TINTA, 0.6, 4)), Copete(0.4, 2.7, 3.5), Dintel(0.6, 2.5, 3.1, CANTERA, 0.4), tienda(4.6, 6.6, 2.5), R(4.2, 7.0, 2.9, 3.7, (0.65, 0.78, 0.85), ("ANÁLISIS CLÍNICOS", 0.5, 0.26, AZUL, NEGRITA, 2.5), d=0.16)], marco=CANTERA, g=0.22, medidores=((3.2, 1.6), (3.6, 1.6))),
    # ------------------------------------------------ Madero, B09
    "PiedraPorton": casa("PiedraPorton", 5.4, PIEDRA, [Pu(0.95, 3.3, 3.0, de_tablas((0.42, 0.22, 0.1))), Copete(0.5, 3.7, 3.25)], marco=CANTERA, g=0.22, piedra="mamposteria", cornisa_=0.4),
    "LadrilloToldoNegro": casa("LadrilloToldoNegro", 6.8, (0.52, 0.24, 0.15), [Pu(0.5, 1.5, 2.7, de_tablas(TINTA)), tienda(2.9, 5.3), V(2.5, 5.7, 4.2, 6.2, marco=0, hoja=oscura), T(2.2, 6.2, 2.9, 1.2, TINTA, "YULIA", 0.5), R(0.6, 1.5, 3.3, 3.9, CLARA, ("N.º 98", 0.5, 0.2, TINTA, FINA, 0.8), d=0.03)], marco=0),
    "PiedraDeslavada": casa("PiedraDeslavada", 5.4, (0.95, 0.85, 0.78), [Pu(1.6, 3.4, 3.0, de_tablas((0.4, 0.22, 0.13))), Pu(7.6, 8.8, 2.8, de_tableros((0.55, 0.28, 0.1), 0, 4)), V(11.2, 12.4, 0.8, 2.8, hoja=madera), *[Copete(a, b, 3.2) for a, b in ((1.2, 3.8), (7.2, 9.2), (10.8, 12.8))]], marco=CANTERA, g=0.22, piedra="silleria", cornisa_=0.4, manchas=((5.4, 4.6, 0.7), (4.6, 0.8, 0.5), (13.6, 4.4, 0.5))),
    "CocheraTerraza": casa("CocheraTerraza", 3.6, (0.92, 0.72, 0.62), [Pu(0.95, 4.4, 2.6, de_tablas((0.4, 0.27, 0.14))), Pu(5.3, 6.5, 2.6, madera), Pu(7.3, 9.4, 2.6, de_tablas((0.4, 0.27, 0.14))), M(0, 10.2, 3.0, 3.6, 0.5, (0.92, 0.75, 0.65)), RejaAlta(0.1, 10.1, 3.6, 1.1, (0.8, 0.65, 0.6))], marco=0),
    "CapillaAmarilla": casa("CapillaAmarilla", 10.6, (0.85, 0.5, 0.03), [V(1.9, 2.8, 3.0, 8.6, marco=CANTERA, hoja=de_vidrio((0.3, 0.36, 0.42), 1), arco=0.45)], marco=CANTERA, g=0.16),
    "CentroMedico": casa("CentroMedico", 11.2, MARFIL, [*franja(12.6)], lados={1: [M(0, 2.56, 3.35, 3.5, 0.08, MARFIL), M(0, 2.56, 4.4, 6.3, 0.02, (0.25, 0.28, 0.28)), M(0, 2.56, 8.2, 10.0, 0.02, (0.25, 0.28, 0.28)), Loseta_(0, 2.56)], 2: [M(0, 2.02, 3.35, 3.5, 0.08, MARFIL), M(0, 2.02, 4.4, 6.3, 0.02, (0.25, 0.28, 0.28)), M(0, 2.02, 8.2, 10.0, 0.02, (0.25, 0.28, 0.28)), Loseta_(0, 2.02)], 3: [M(0, 3.4, 3.35, 3.5, 0.08, MARFIL), M(0, 3.4, 4.4, 6.3, 0.02, (0.25, 0.28, 0.28)), M(0, 3.4, 8.2, 10.0, 0.02, (0.25, 0.28, 0.28)), Loseta_(0, 3.4), Pu(0.95, 2.4, 2.8, oscura), L("CENTRO MÉDICO", 1.7, 7.0, 0.42, TINTA, NEGRITA, 3.0, 0.05)], 4: [M(0, 4.6, 3.35, 3.5, 0.08, MARFIL), M(0, 4.6, 4.4, 6.3, 0.02, (0.25, 0.28, 0.28)), M(0, 4.6, 8.2, 10.0, 0.02, (0.25, 0.28, 0.28)), Loseta_(0, 4.6)]}, marco=0),
    # ------------------------------------------------ Mariano Jiménez, B07
    "LocalesMarquesina": casa("LocalesMarquesina", 6.0, (0.88, 0.8, 0.68), [tienda(2.9, 6.5), tienda(8.4, 11.6), M(0, 12.5, 3.3, 3.55, 1.0, (0.86, 0.78, 0.66), "concreto"), Laja(2.0, 12.4, 3.9, 5.0, (0.65, 0.36, 0.22)), L("ESENCIA", 4.8, 4.2, 0.5, (0.2, 0.55, 0.6), FINA, 3.0, 0.06), L("La Platera", 10.0, 4.2, 0.5, TINTA, MANO, 3.0, 0.06)], marco=ACERO, g=0.2),
    "TorresBlancas": casa("TorresBlancas", 10.6, BLANCA, [tienda(0.9, 3.4), tienda(4.0, 6.6), M(0, 7.4, 3.3, 3.55, 1.0, (0.86, 0.78, 0.66), "concreto"), *[V(u, u + 0.7, y, y + 2.2, marco=0, hoja=oscura) for u in (1.6, 5.0) for y in (4.2, 7.4)], *[Aleta(u, 3.6, 10.5, 0.35, 0.5, BLANCA) for u in (0.6, 3.3, 6.8)]], marco=ACERO, g=0.18),
    "PiedraRejasJimenez": casa("PiedraRejasJimenez", 6.2, PIEDRA, [*[V(u, u + 1.1, 0.9, 3.4, hoja=madera, reja=True) for u in (1.6, 4.4, 11.3)], Pu(8.0, 9.2, 3.2, madera), *[Copete(u - 0.3, u + 1.4, 3.65) for u in (1.6, 4.4, 11.3)], Copete(7.7, 9.5, 3.4)], marco=CANTERA, g=0.2, piedra="mamposteria", cornisa_=0.5),
    "SilleriaPortada": casa("SilleriaPortada", 6.6, (0.95, 0.85, 0.72), [tienda(1.2, 4.4, 3.0), Pu(6.2, 7.6, 3.2, madera), Fronton(5.7, 8.1, 3.6, CANTERA), *[q for u in (10.2, 13.4) for q in (V(u, u + 1.2, 0.6, 3.0, hoja=madera, balcon=True), Copete(u - 0.3, u + 1.5, 3.25))]], marco=CANTERA, g=0.22, piedra="silleria", cornisa_=0.6, faroles=((5.2, 3.4), (8.7, 3.4))),
    # ------------------------------------------------ Mariano Jiménez, B02
    "TerrazaBlanca": casa("TerrazaBlanca", 3.6, BLANCA, [Pu(1.0, 2.8, 2.7, oscura), Pu(4.0, 5.8, 2.7, de_tablas(MARFIL)), Pu(6.8, 8.0, 2.7, de_tablas((0.6, 0.48, 0.36))), M(0, 9.0, 3.0, 3.6, 0.3, BLANCA, "concreto"), RejaAlta(0.1, 8.9, 3.6, 0.9, BLANCA)], marco=0),
    "EdificioAletas": casa("EdificioAletas", 9.0, (0.8, 0.7, 0.56), [*[Aleta(u, 0.0, 7.6) for u in (0.4, 1.5, 2.6, 3.7)], tienda(4.4, 8.6), tienda(9.4, 14.6), tienda(15.4, 20.5), T(4.2, 8.8, 2.9, 1.1, AZUL, "TURISMO RÍO", 0.5), T(9.2, 14.8, 2.9, 1.1, (0.2, 0.3, 0.45), None, 0.4), T(15.2, 20.8, 2.9, 1.1, CLARA, None, 0.4), M(4.2, 21.5, 3.6, 5.0, 0.45, (0.85, 0.8, 0.7), "concreto"), L("JOYERÍA CENTRAL", 18.0, 4.1, 0.42, TINTA, NEGRITA, 4.0, 0.48), corrida(4.4, 21.1, 5.2, 7.0), M(0, 21.5, 7.4, 8.8, 0.7, (0.85, 0.75, 0.6), "concreto"), RejaAlta(0.2, 21.3, 9.0, 0.9, AZUL)], marco=0),
    "ToldoTurquesa": casa("ToldoTurquesa", 5.0, BLANCA, [tienda(1.8, 5.6), T(1.2, 6.8, 2.9, 1.2, (0.05, 0.5, 0.5), None, 0.6, curvo=True), R(2.4, 5.2, 3.7, 4.6, (0.6, 0.82, 0.82), ("BRILLO", 0.5, 0.44, TINTA, SERIF, 2.0), d=0.06)], marco=0),
    "ToldoBlanco": casa("ToldoBlanco", 5.0, MARFIL, [tienda(0.9, 4.3), T(0.4, 4.8, 2.9, 1.1, BLANCA, None, 0.6, curvo=True), M(0, 5.2, 4.7, 5.0, 0.1, BLANCA)], marco=0),
    "PuertaVieja": casa("PuertaVieja", 4.8, BLANCA, [Pu(0.55, 1.95, 2.8, de_tableros((0.2, 0.13, 0.08), 0.5, 4))], marco=CANTERA, g=0.18, cornisa_=0.3, manchas=((0.5, 3.8, 0.3),)),
    "RopaRosa": casa("RopaRosa", 4.8, (0.6, 0.04, 0.25), [tienda(0.9, 3.9), T(0.3, 4.5, 2.9, 1.3, (0.1, 0.25, 0.55), None, 0.5), percha(1.0, 3.8, 2.4, 2), percha(1.0, 3.8, 1.5, 3), M(0, 4.8, 4.3, 4.6, 0.6, GRISACEA, "concreto")], marco=0),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("madero").construir(RECETAS)
