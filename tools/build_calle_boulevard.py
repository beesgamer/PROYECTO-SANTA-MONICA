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
    "MercadoArcada": casa("MercadoArcada", 6.0, PIEDRA_CLARA, [*[q for i in range(12) for u in (0.75 + 3.9 * i,) for q in (Pu(u, u + 2.8, 4.1, cancel if i % 3 else abierto(3, 0.05), arco=1.4), Arquivolta(u + 1.4, 2.85, 2.7, CANTERA, 0.3))], *[Urna(0.3 + 3.9 * i, 6.0) for i in range(0, 13, 3)], M(0, 47.5, 5.5, 5.75, 0.2, CANTERA, "cantera"), L("MERCADO MUNICIPAL", 23.7, 4.95, 0.5, TINTA, NEGRITA, 8.0, 0.04)], marco=0, piedra="silleria", cornisa_=0.6, pretil=0.2),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard").construir(RECETAS)
