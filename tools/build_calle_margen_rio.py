"""Calle margen_rio: Margen del Río Lerma, orilla norte, de Abasolo a la manzana 11. Referencias: refs/calles/29_ribera (series a y d).

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_margen_rio.py [-- VidrieriaTaller ...]

Casas de autoconstrucción: tabique sin enjarrar, muros de colores, ropa tendida y puestos junto al puente. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_ribera import *

AZUL_P = de_tableros((0.3, 0.5, 0.7), 0.3, 2)
MAR, ABA, SIL, YUR = "MARGEN DEL RÍO", "ABASOLO", "SILAO", "YURIRIA"


def dos(nombre, L_, top, color, planta, alta, **k):
    """Casa de dos plantas: piezas de abajo y vanos de arriba (u0, u1)."""
    return casa(nombre, top, color, [*planta, *[V(a, b, 3.9, 5.2, marco=0, hoja=aluminio) for a, b in alta]], **{"marco": 0, "pretil": 0.2, **k})


def escuela(u0, u1):
    q = []
    for y in (4.2, 7.4):
        q += [M(u0, u1, y - 0.7, y - 0.35, 0.5, (0.5, 0.1, 0.07)), *[V(a, a + 2.4, y + 0.6, y + 2.0, marco=0, hoja=aluminio) for a in np.arange(u0 + 0.7, u1 - 2.6, 3.4)]]
    return q + [M(u0, u1, 9.9, 10.6, 0.6, (0.5, 0.1, 0.07))]


RECETAS = {
    "EscuelaAmarilla": casa("EscuelaAmarilla", 10.6, (0.84, 0.58, 0.2), [*escuela(0, 16.9), *[Pu(a, a + 3.6, 2.8, lamina) for a in (1.0, 5.4, 9.8)], R(14.0, 16.4, 1.4, 2.6, PARED, ("INGLÉS", 0.6, 0.4, AZ, NEGRITA, 1.9), ("y computación", 0.25, 0.2, AZ, FINA, 2.0), d=0.05)],
        lados={1: [], 2: [], 3: [Placa(0.6, 3.0, ABA)], 4: [*escuela(0, 20), Pu(8.0, 11.0, 2.8, lamina), v_(2.0, 5.0), v_(13.5, 17.0)]}, marco=0, zocalo=(0.9, (0.5, 0.1, 0.07))),
    "LadrilloEsquina": tabicada("LadrilloEsquina", 8.3, 6.4, [Pu(4.6, 5.6, 2.2, blanca_p), v_(3.6, 4.6, 4.4, 5.6), M(0.0, 8.3, 3.2, 3.5, 0.6, CONC, "concreto")], losas=(3.2, 6.1), pie=3.3,
        lados={3: [Pu(1.0, 2.0, 2.2, blanca_p), v_(4.0, 5.4, 4.4, 5.6), Ladrillo(0.0, 3.8, 3.5, 6.3, TAB), Ladrillo(5.6, 8.0, 3.5, 6.3, TAB)], 4: [], 5: [Placa(0.9, 2.8, MAR)], 6: [], 7: []}),
    "LaminaBlanca": casa("LaminaBlanca", 3.6, (0.7, 0.7, 0.68), [Pu(0.6, 2.6, 2.4, reja_n), *tejado(0.1, 3.1, 2.7, 1.2, (0.8, 0.81, 0.82)), Seto(0.2, 3.0, 3.5, 4.2, 0.1, 5)], marco=0, reg="concreto", pretil=0.1),
    "MentaChica": casa("MentaChica", 3.3, (0.56, 0.74, 0.66), [Pu(2.2, 3.2, 2.2, oscura), v_(0.6, 1.7, 1.1, 2.0), M(0, 3.7, 2.7, 2.9, 0.3, PARED), Seto(0.1, 3.5, 3.1, 3.7, 0.1, 8)], marco=0, pretil=0.1),
    "PortonVerde": tabicada("PortonVerde", 3.8, 3.2, [Pu(0.4, 3.4, 2.5, corre((0.02, 0.4, 0.12)))], losas=(2.7,)),
    "GrisBarda": casa("GrisBarda", 3.0, (0.46, 0.45, 0.44), [Pu(0.4, 1.4, 2.2, parda), v_(2.4, 3.1, 1.1, 2.0), copa(3.6, 51, 2.0, 1.6)], marco=0, reg="concreto", pretil=0.1, manchas=((2.0, 2.4, 0.3),)),
    "LadrilloAmarillo": tabicada("LadrilloAmarillo", 3.5, 2.9, [Pu(0.3, 1.4, 2.2, de_reja((0.6, 0.5, 0.1))), Pu(1.8, 3.2, 2.3, de_tablas((0.4, 0.2, 0.1)))]),
    "PortonArboles": casa("PortonArboles", 3.4, (0.5, 0.42, 0.34), [Pu(2.6, 5.6, 2.6, de_reja((0.16, 0.16, 0.15))), copa(1.2, 53, 3.0, 2.6), copa(6.0, 54, 3.2, 2.6)], marco=0, reg="concreto", pretil=0.1),
    "AmarillaCastillo": casa("AmarillaCastillo", 7.2, (0.8, 0.62, 0.36), [Pu(7.8, 9.0, 2.5, tablas_n), v_(1.4, 3.2, 1.1, 2.3), v_(5.4, 7.0, 4.4, 5.8, hoja=aluminio), volado(4.6, 9.6, 3.5, 0.5, 0.9, (0.3, 0.38, 0.26)), Tejas(4.6, 9.5, 3.9, 0.9, 0.3, TERRACOTA), copa(2.2, 55, 2.6, 2.2), *Grafos([("Se hacen trabajos", 5.0, 2.4, 0.2, (0.4, 0.14, 0.1), FINA), ("de albañilería", 5.0, 2.1, 0.2, (0.4, 0.14, 0.1), FINA)]), *[M(a, a + 0.5, 7.2, 7.7, 0.05, (0.8, 0.62, 0.36)) for a in (4.8, 6.2, 7.6, 9.0)]], marco=0, zocalo=(0.9, (0.5, 0.36, 0.2)), pretil=0.1),
    "BardaPiedra": casa("BardaPiedra", 1.3, (0.4, 0.34, 0.3), [Piedra(0.0, 7.9, 1.4, 5), Seto(0.4, 4.0, 1.2, 2.6, 0.1, 22)], marco=0, reg="concreto", pretil=0.0),
    "CocheraBaja": casa("CocheraBaja", 3.0, (0.8, 0.74, 0.5), [Pu(2.8, 5.8, 2.3, abierto(1, 1.6)), v_(0.8, 2.0, 1.1, 2.0), *tejado(2.4, 6.1, 2.4, 1.3, (0.3, 0.32, 0.34))], marco=0, pretil=0.1),
    "PalidaArcos": casa("PalidaArcos", 7.4, (0.82, 0.72, 0.62), [V(0.4, 1.3, 0.2, 2.7, marco=0, hoja=aluminio, arco=0.45), Pu(1.8, 4.9, 2.5, garage), Pu(5.6, 6.6, 2.4, blanca_l), V(6.9, 7.7, 0.9, 2.3, marco=0, hoja=aluminio), volado(0, 5.2, 3.1, 0.4, 0.8, (0.86, 0.78, 0.68)), *[V(a, a + 1.0, 4.2, 5.7, marco=0, hoja=aluminio, arco=0.5) for a in (0.7, 2.2, 3.7)], volado(0, 5.2, 6.6, 0.8, 0.5, (0.86, 0.8, 0.72)), volado(5.2, 8.2, 3.3, 0.2, 0.8, PARED), Barras(5.3, 8.1, 3.5, 0.8), V(5.8, 7.6, 3.7, 5.5, marco=0, hoja=aluminio)], marco=0),
    "PorcheGris": casa("PorcheGris", 3.4, (0.5, 0.5, 0.48), [Pu(0.6, 3.0, 2.5, abierto(1, 1.2)), v_(3.5, 4.6, 1.1, 2.1)], marco=0, reg="concreto", pretil=0.1),
    "RuinaTabique": casa("RuinaTabique", 3.0, (0.56, 0.5, 0.45), [Pu(6.6, 7.7, 2.2, abierto(1, 0.8)), V(1.0, 2.2, 1.0, 2.1, marco=0, hoja=abierto(1, 0.6)), V(3.4, 4.6, 1.0, 2.1, marco=0, hoja=abierto(1, 0.6)), Ladrillo(8.0, 9.9, -0.2, 2.8, TAB_O), Ladrillo(4.8, 6.4, 0.6, 2.8, TAB), Piedra(0.2, 6.0, 0.4, 9)], marco=0, reg="concreto", pretil=0.0, manchas=((2.8, 2.5, 0.35), (5.6, 2.4, 0.3))),
    "VidrieriaTaller": casa("VidrieriaTaller", 7.6, (0.62, 0.55, 0.46), [Pu(1.2, 4.1, 2.7, corre((0.36, 0.56, 0.44))), R(0.1, 5.2, 3.4, 4.4, PARED, ("VIDRIERÍA BAHÍA", 0.5, 0.46, NARJ, NEGRITA, 4.6), d=0.2), L("VIDRIERÍA", 2.65, 1.9, 0.34, TINTA, MANO, 2.2, 0.03), T(1.0, 4.3, 2.7, 0.9, (0.12, 0.14, 0.32), faldon=0.3), *[L(t, 0.55, y, 0.13, TINTA, NEGRITA, 0.85) for t, y in (("ALUMINIO", 2.2), ("ESPEJOS", 1.95), ("CANCELES", 1.7), ("DOMOS", 1.45))], V(0.6, 3.4, 5.0, 6.4, marco=0, hoja=cuadros), M(0, 5.3, 4.5, 4.7, 0.3, CONC, "concreto")], marco=0, reg="concreto", zocalo=(0.5, PARED)),
    "NaranjaTejadillo": casa("NaranjaTejadillo", 3.6, (0.82, 0.48, 0.18), [Pu(0.8, 1.7, 2.2, oscura), V(2.4, 4.0, 0.2, 2.3, marco=0, hoja=aluminio, arco=0.7), Tejas(0.0, 5.2, 2.6, 1.3, 0.5, (0.5, 0.48, 0.4)), tubo(0.2, 1.2, 2.6), tubo(4.8, 1.2, 2.6), RejaAlta(0.2, 5.0, 3.6, 0.8)], marco=0, zocalo=(0.8, (0.74, 0.72, 0.68)), pretil=0.1),
    "VerduleriaToldo": casa("VerduleriaToldo", 3.2, (0.4, 0.28, 0.2), [Pu(0.3, 6.0, 2.5, abierto(1, 1.0)), Puesto(0.1, 3.1, (0.7, 0.71, 0.72), 15, 1.5, 2.5), Puesto(3.1, 6.2, (0.7, 0.71, 0.72), 16, 1.5, 2.5)], marco=0, reg="concreto", pretil=0.1),
    "CortinasVerdes": casa("CortinasVerdes", 4.0, (0.66, 0.64, 0.58), [Pu(0.3, 3.3, 2.5, abierto(1, 0.8)), Puesto(0.2, 3.4, (0.7, 0.71, 0.72), 17, 1.5, 2.5), Pu(4.2, 5.0, 2.3, blanca_p), Pu(5.4, 7.6, 2.5, corre((0.1, 0.5, 0.42))), Pu(8.0, 10.2, 2.5, corre((0.1, 0.5, 0.42))), R(6.8, 8.8, 2.8, 3.7, (0.7, 0.8, 0.86), ("FERRETERÍA", 0.5, 0.28, AZ, NEGRITA, 1.8), d=0.15), M(4.0, 10.6, 3.7, 3.9, 0.1, CONC, "concreto")], marco=0, pretil=0.1),
    "PuestoNaranja": casa("PuestoNaranja", 3.4, (0.8, 0.44, 0.14), [Pu(0.6, 5.8, 2.4, abierto(2, 0.6)), Puesto(0.2, 3.2, (0.1, 0.2, 0.5), 19), Puesto(3.3, 6.2, (0.1, 0.2, 0.5), 20), copa(5.8, 57, 3.0, 2.6)], marco=0, pretil=0.1),
    "CasetaBlanca": casa("CasetaBlanca", 4.0, (0.8, 0.79, 0.76), [Pu(4.4, 5.3, 2.4, de_tablas((0.42, 0.36, 0.2))), volado(0, 10, 3.2, 0.14, 0.5, (0.7, 0.68, 0.64)), R(3.4, 3.95, 2.3, 2.85, AZ, d=0.03), M(3.8, 6.4, 3.4, 4.5, 0.02, (0.42, 0.34, 0.28), "concreto")], marco=0, pretil=0.1, manchas=((1.6, 1.6, 0.3), (7.4, 1.0, 0.35), (8.6, 2.4, 0.2))),
    "FarmaciasEscalinata": casa("FarmaciasEscalinata", 8.0, (0.5, 0.46, 0.36), [Escalones(0.2, 6.0, 3), Pu(0.6, 5.6, 2.6, abierto(2, 0.6)), Puesto(0.6, 5.6, (0.12, 0.3, 0.5), 23, 1.2), V(0.8, 2.6, 4.4, 5.8, marco=0, hoja=oscura), V(3.4, 5.4, 4.4, 5.8, marco=0, hoja=oscura), R(0.4, 3.0, 6.4, 7.8, PARED, ("ÓPTICA", 0.6, 0.5, AZ, NEGRITA, 2.0), ("y oftalmología", 0.24, 0.22, AZ, FINA, 2.2), d=0.2), R(3.2, 6.0, 6.4, 7.8, (0.75, 0.2, 0.26), ("Farmacia", 0.6, 0.5, BLANCA, NEGRITA, 2.4), ("del Río", 0.24, 0.34, BLANCA, MANO, 1.8), d=0.2)], marco=0),
    "MuroPuestos": casa("MuroPuestos", 3.4, (0.46, 0.4, 0.34), [Laja(0.0, 15.4, -0.2, 2.2, (0.48, 0.42, 0.36), 31), *[M(a, a + 3.2, 2.3, 3.4, 0.1, c, "tablas") for a, c in ((0.4, (0.7, 0.3, 0.1)), (4.2, (0.7, 0.3, 0.1)), (8.0, (0.74, 0.54, 0.1)), (11.8, (0.74, 0.54, 0.1)))], RejaAlta(0.0, 15.4, 3.4, 0.7, (0.7, 0.5, 0.1)), copa(3.4, 59, 2.6, 2.2)],
        lados={1: [], 2: [Laja(0.0, 1.9, -0.2, 2.2, (0.48, 0.42, 0.36), 32)], 3: [Laja(0.0, 4.6, -0.2, 2.2, (0.48, 0.42, 0.36), 33)], 4: [], 5: [M(0.2, 3.8, 2.3, 3.2, 0.1, (0.7, 0.3, 0.1), "tablas")]}, marco=0, reg="concreto", pretil=0.1),
    "LadrilloCocheras": tabicada("LadrilloCocheras", 7.2, 9.4, [Pu(0.4, 2.9, 2.6, reja_n), Pu(3.4, 5.7, 2.6, reja_n), Pu(6.0, 6.9, 2.3, de_tableros((0.12, 0.14, 0.18), 0.3, 2)), *[v_(a, a + 1.1, y, y + 1.2, reja=False, hoja=aluminio) for y in (4.2, 7.0) for a in (0.7, 3.0, 5.4)]], losas=(2.9, 6.0, 9.0), castillos=(0.0, 3.05, 5.8, 7.0)),
    "BodegaLadrillo": tabicada("BodegaLadrillo", 5.2, 6.6, [v_(0.6, 3.6, 1.4, 2.6, hoja=cuadros), Pu(4.1, 5.0, 2.4, de_tablas((0.3, 0.16, 0.12)))], losas=(3.1, 6.2), castillos=(0.0, 3.7)),
    "BodegaPorton": tabicada("BodegaPorton", 16.9, 6.6, [Pu(2.2, 6.6, 3.2, garage), v_(8.6, 13.4, 1.4, 2.8, hoja=cuadros), M(1.2, 7.6, 3.5, 3.9, 0.7, CONC, "concreto")], losas=(3.1, 6.2), castillos=(0.0, 1.6, 7.2, 10.4, 13.6, 16.7)),
    "JardinBarda": casa("JardinBarda", 1.5, AZ_C, [RejaAlta(0.1, 5.9, 1.5, 0.9), copa(1.6, 61, 3.0, 2.6), copa(4.8, 62, 3.4, 2.6), Seto(0.2, 5.8, 0.9, 2.2, 0.1, 17)], marco=0, pretil=0.0),
    "VerdeLima": dos("VerdeLima", 3.5, 6.0, LIMA, [Pu(0.6, 1.6, 2.3, blanca_p), v_(2.0, 3.0)], [(0.8, 2.6)]),
    "AzulGrisPorche": casa("AzulGrisPorche", 6.0, (0.4, 0.5, 0.6), [Pu(2.6, 3.6, 2.3, oscura), v_(0.5, 2.0), v_(4.2, 6.0), volado(0, 6.5, 3.0, 0.2, 1.3, (0.46, 0.55, 0.64)), tubo(0.1, 1.2, 3.0), tubo(6.3, 1.2, 3.0), RejaAlta(0.1, 2.4, 0.0, 0.9, AZ_C), V(0.8, 5.6, 3.9, 5.2, marco=0, hoja=oscura)], marco=0, pretil=0.2),
    "BlancaPatio": casa("BlancaPatio", 3.4, (0.8, 0.8, 0.8), [Pu(3.2, 4.1, 2.2, AZUL_P), v_(1.0, 2.2, 1.0, 1.9), v_(5.0, 6.2, 1.0, 1.9), copa(2.6, 64, 2.4, 2.0), Escalones(2.8, 4.6, 2)], marco=0, pretil=0.1),
    "NaranjaDosPisos": casa("NaranjaDosPisos", 6.8, NARJ, [Pu(3.0, 3.9, 2.2, oscura), v_(0.8, 2.0), v_(4.9, 6.2), volado(2.6, 6.9, 2.8, 0.2, 0.9, (0.7, 0.28, 0.1)), V(0.8, 1.8, 4.2, 5.4, marco=0, hoja=cuadros), V(4.0, 6.0, 4.0, 5.3, marco=0, hoja=cuadros), copa(0.6, 66, 3.0, 2.2)], marco=0, pretil=0.2),
    "LimaTabique": tabicada("LimaTabique", 4.3, 6.0, [v_(1.0, 3.0, 1.1, 2.2, hoja=cuadros), v_(1.2, 2.8, 4.0, 5.1, reja=False, hoja=aluminio)], losas=(2.9,), pie=3.1, bajo=(2.9, LIMA),
        lados={1: [], 2: [], 3: [Placa(0.9, 2.8, SIL)], 4: [], 5: [], 6: [], 7: [Pu(1.4, 2.4, 2.3, blanca_p), v_(3.4, 5.0), Ladrillo(0.0, 5.8, 3.2, 5.8, TAB)]}),
    "RosaTerraza": casa("RosaTerraza", 6.2, (0.74, 0.62, 0.56), [Pu(0.8, 1.7, 2.2, blanca_p), v_(2.6, 4.4), *terraza(0.0, 7.0, 3.2, (0.78, 0.68, 0.62)), Pu(5.2, 6.4, 2.4, reja_n), V(1.0, 3.0, 3.9, 5.2, marco=0, hoja=oscura), Tendedero(0.6, 6.4, 1.9, 4, 1.2)],
        lados={3: [v_(2.0, 3.6), V(2.0, 4.6, 3.9, 5.2, marco=0, hoja=oscura)], 4: [], 5: [Placa(0.9, 2.6, MAR)], 6: [], 7: []}, marco=0, pretil=0.2),
    "AzulTendedero": casa("AzulTendedero", 3.4, (0.06, 0.24, 0.6), [Pu(3.6, 4.6, 2.2, oscura), v_(0.8, 2.2), Tendedero(0.2, 5.5, 2.0, 11, 1.1), copa(0.2, 68, 3.0, 2.4)], marco=0, pretil=0.1),
    "BardaRoja": casa("BardaRoja", 2.9, (0.42, 0.14, 0.1), [Pu(0.6, 1.5, 2.1, oscura), Tendedero(1.8, 6.8, 2.0, 12, 1.0)], marco=0, reg="concreto", pretil=0.1),
    "LimaBaja": casa("LimaBaja", 3.1, LIMA, [Pu(2.4, 3.3, 2.1, parda), v_(0.5, 1.7, 1.0, 1.9), M(0, 4.0, 2.8, 3.1, 0.4, (0.6, 0.6, 0.56), "cortina"), copa(0.8, 70, 2.2, 1.8)], marco=0, pretil=0.1),
    "AzulPortezuela": casa("AzulPortezuela", 3.0, (0.1, 0.34, 0.66), [Pu(2.2, 3.3, 2.3, de_tableros((0.6, 0.74, 0.84), 0.2, 2)), v_(0.5, 1.5, 1.0, 1.9)], marco=0, pretil=0.1, manchas=((1.6, 2.5, 0.2),)),
    "MentaArco": casa("MentaArco", 4.2, (0.56, 0.68, 0.6), [Pu(3.2, 4.2, 2.5, blanca_p, arco=0.5), v_(1.0, 2.2), V(4.8, 5.6, 1.0, 2.2, marco=0, hoja=aluminio), Escalones(2.6, 4.8, 3), Ladrillo(0.0, 2.8, 3.0, 4.1, TAB_O), copa(1.2, 72, 2.0, 1.5), copa(6.6, 73, 3.0, 2.2)], marco=0, pretil=0.1),
    "NaranjaPatio": casa("NaranjaPatio", 3.4, (0.82, 0.5, 0.26), [Pu(2.4, 3.3, 2.2, abierto(1, 0.6)), v_(0.6, 1.8, 1.0, 2.0), M(3.6, 7.0, 2.3, 2.5, 0.05, (0.7, 0.4, 0.2)), tubo(0.05, 0.3, 3.8, -0.2, PARED)], marco=0, pretil=0.1),
    "VerdeLimon": casa("VerdeLimon", 3.4, (0.44, 0.66, 0.08), [Pu(2.6, 3.5, 2.2, blanca_p), v_(0.6, 1.8, 1.0, 2.0), copa(0.4, 75, 3.0, 2.4)], marco=0, pretil=0.1),
    "DuraznoReja": casa("DuraznoReja", 6.0, (0.82, 0.6, 0.46), [Pu(5.6, 6.6, 2.3, blanca_p), v_(1.0, 3.8, 1.0, 2.3, hoja=cuadros), V(7.2, 8.2, 1.0, 2.2, marco=0, hoja=aluminio), volado(0, 9.0, 2.9, 0.25, 0.8, (0.8, 0.44, 0.2)), Barandal(4.4, 8.9, 3.15, 0.8, (0.8, 0.44, 0.2), 0.5), V(5.6, 7.6, 3.6, 5.2, marco=0, hoja=oscura), Tendedero(0.2, 4.8, 1.9, 13, 1.2), copa(1.4, 77, 3.4, 2.6)], marco=0, pretil=0.2),
    "GrisVentanal": casa("GrisVentanal", 6.0, (0.56, 0.5, 0.44), [v_(2.0, 5.0, 0.9, 2.3, hoja=cuadros), Pu(0.6, 1.5, 2.3, blanca_p), V(1.0, 5.0, 3.6, 5.3, marco=0, hoja=aluminio), V(5.8, 6.6, 3.6, 5.3, marco=0, hoja=aluminio), volado(0, 7.0, 2.9, 0.2, 0.3, CONC)], marco=0, bajo=(2.9, (0.78, 0.6, 0.52)), pretil=0.2),
    "NaranjaChica": casa("NaranjaChica", 5.2, (0.82, 0.52, 0.2), [v_(0.8, 2.2, 1.0, 2.0, hoja=cuadros), Pu(3.2, 4.1, 2.2, oscura), volado(0, 5.0, 2.8, 0.2, 0.5, (0.7, 0.42, 0.16)), V(0.6, 3.0, 3.4, 4.4, marco=0, hoja=oscura), Lamina(0.1, 4.9, 4.6, 5.2)], marco=0, pretil=0.1),
    "TabiqueBajo": tabicada("TabiqueBajo", 8.2, 2.9, [Pu(2.4, 3.2, 2.0, AZUL_P), Pu(5.4, 6.6, 2.0, abierto(1, 0.8)), v_(0.8, 1.6, 1.0, 1.8)], castillos=(0.0, 4.0, 8.0), pie=1.1, zocalo=(0.9, (0.7, 0.68, 0.66)), manchas=((4.6, 1.2, 0.3),)),
    "NaranjaAzulTerraza": casa("NaranjaAzulTerraza", 6.2, (0.12, 0.3, 0.66), [v_(0.8, 2.2, 1.0, 2.1), Pu(3.2, 4.2, 2.3, oscura), v_(5.2, 6.6, 1.0, 2.1), volado(0, 7.4, 2.9, 0.3, 1.0, (0.8, 0.52, 0.12)), Barandal(0.1, 7.3, 3.2, 1.0, (0.8, 0.52, 0.12), 0.35), V(1.0, 2.8, 3.6, 5.0, marco=0, hoja=oscura), V(4.2, 6.2, 3.6, 5.0, marco=0, hoja=oscura), volado(0, 7.4, 5.7, 0.4, 0.9, (0.12, 0.3, 0.66)), *[Seto(a, a + 0.5, -0.1, 0.6, 0.5, i) for i, a in enumerate((0.3, 2.4, 4.5, 6.8))], Tendedero(0.2, 2.6, 1.8, 14, 1.3)], marco=0, bajo=(2.9, (0.8, 0.52, 0.12))),
    "TurquesaReja": casa("TurquesaReja", 3.6, (0.14, 0.56, 0.46), [Pu(0.6, 3.2, 2.5, reja_n), v_(4.0, 5.6, 1.0, 2.1, hoja=de_vidrio((0.4, 0.1, 0.14), 2)), *[Seto(a, a + 0.55, -0.1, 0.5, 0.5, i + 5) for i, a in enumerate((3.6, 4.8, 5.9))]], marco=0, pretil=0.1),
    "ConcretoCerveza": casa("ConcretoCerveza", 8.8, (0.76, 0.74, 0.7), [Pu(0.6, 1.9, 2.4, reja_n), volado(0, 6.3, 3.1, 0.7, 1.0, (0.76, 0.74, 0.7)), V(2.4, 5.4, 4.2, 5.6, marco=0, hoja=abierto(1, 1.0)), volado(0, 6.3, 6.1, 0.4, 0.9, (0.6, 0.5, 0.36)), V(1.0, 3.8, 6.9, 8.0, marco=0, hoja=aluminio), R(4.4, 6.1, 0.9, 2.4, (0.08, 0.12, 0.26), ("Lerma", 0.6, 0.46, (0.85, 0.8, 0.6), SERIF, 1.4), ("extra", 0.3, 0.24, (0.85, 0.8, 0.6), SERIF, 0.8), d=0.04)],
        lados={1: [], 2: [], 3: [], 4: [Placa(0.8, 2.8, YUR)], 5: [Pu(1.2, 3.4, 2.5, abierto(2)), v_(4.4, 6.0), V(1.4, 5.6, 4.2, 5.6, marco=0, hoja=oscura), volado(0, 8.0, 3.1, 0.7, 0.8, (0.76, 0.74, 0.7))]}, marco=0, reg="concreto", zocalo=(0.9, (0.1, 0.2, 0.46)), manchas=((2.8, 1.6, 0.5), (3.6, 2.4, 0.3))),
    "TabiqueGrisEsquina": tabicada("TabiqueGrisEsquina", 8.0, 6.4, [v_(1.4, 2.2, 1.5, 2.5), v_(2.9, 3.7, 1.5, 2.5), v_(5.0, 6.6, 1.2, 2.4, hoja=cuadros), V(2.4, 4.6, 4.2, 5.6, marco=0, hoja=aluminio, arco=0.6), Piedra(0.4, 5.0, 0.5, 41, (0.4, 0.4, 0.4))], losas=(2.9,), color=(0.5, 0.36, 0.28),
        lados={3: [Pu(1.2, 3.6, 2.5, lamina), V(1.2, 3.6, 4.0, 5.4, marco=0, hoja=aluminio), Ladrillo(4.0, 8.0, 0.0, 6.2, TAB_O)], 4: [], 5: [], 6: [Placa(0.8, 2.8, MAR)], 7: []}),
    "CremaVentanaArco": casa("CremaVentanaArco", 6.2, (0.8, 0.72, 0.5), [Pu(3.4, 4.4, 2.3, blanca_p), v_(0.6, 2.6, 1.0, 2.2, hoja=cuadros), V(0.8, 3.6, 3.8, 5.4, marco=0, hoja=cuadros, arco=0.8), Seto(2.6, 4.8, 0.0, 2.6, 0.3, 25)], marco=0),
    "MentaDosPisos": casa("MentaDosPisos", 5.6, (0.44, 0.72, 0.6), [Pu(0.4, 1.3, 2.3, blanca_p), v_(2.0, 3.3, 1.0, 2.1, hoja=aluminio), volado(0, 3.8, 2.9, 0.15, 0.2, (0.7, 0.66, 0.5)), V(0.8, 1.9, 3.6, 5.0, marco=0, hoja=aluminio, arco=0.55), V(2.5, 3.3, 3.2, 5.0, marco=0, hoja=aluminio), Lamina(0, 3.8, 5.35, 5.6, (0.7, 0.66, 0.4)), Piedra(0.2, 3.4, 0.5, 43)], marco=0, pretil=0.1),
    "LilaBalcon": casa("LilaBalcon", 6.6, (0.58, 0.56, 0.66), [Pu(0.6, 1.5, 2.3, blanca_p), v_(2.4, 3.7, 1.0, 2.2, hoja=cuadros), volado(0, 4.4, 2.9, 0.2, 1.0, (0.7, 0.66, 0.6)), Barandal(0.1, 4.3, 3.1, 1.0, (0.7, 0.66, 0.6), 0.75), V(1.4, 3.6, 3.4, 5.3, marco=0, hoja=aluminio), volado(0, 4.4, 5.9, 0.7, 0.9, (0.74, 0.64, 0.5)), RejaAlta(0.2, 4.2, 0.0, 1.0, (0.8, 0.8, 0.78))], marco=0),
    "DuraznoBalcon": casa("DuraznoBalcon", 5.6, (0.82, 0.6, 0.42), [Pu(1.2, 2.1, 2.3, blanca_p), v_(2.9, 4.1, 1.0, 2.1), *terraza(0, 4.7, 3.0, (0.7, 0.46, 0.34)), V(0.6, 1.6, 3.6, 4.8, marco=0, hoja=aluminio), V(2.4, 3.4, 3.6, 4.8, marco=0, hoja=aluminio), Lamina(0, 4.7, 5.3, 5.6, (0.76, 0.7, 0.5))], marco=0, pretil=0.1, zocalo=(2.6, (0.7, 0.36, 0.24))),
    "LadrilloRojoBajo": tabicada("LadrilloRojoBajo", 9.9, 3.4, [v_(1.4, 2.8, 1.1, 2.1, hoja=cuadros), v_(4.6, 5.7, 1.1, 2.1, hoja=cuadros), v_(7.4, 9.0, 1.1, 2.1, hoja=cuadros)], color=(0.62, 0.26, 0.14), castillos=()),
    "RejaPatioTabique": tabicada("RejaPatioTabique", 7.6, 2.8, [Pu(0.3, 2.8, 2.5, cuadros)], color=TAB_O, castillos=(2.9, 7.4)),
    "BaldioVerde": casa("BaldioVerde", 1.4, (0.4, 0.34, 0.28), [Seto(0.1, 9.8, -0.1, 1.5, 0.2, 27), Seto(2.0, 4.4, 1.4, 2.8, 0.1, 28), copa(3.2, 79, 3.6, 2.2)], marco=0, reg="concreto", pretil=0.0),
    "TejabanLamina": casa("TejabanLamina", 2.8, (0.36, 0.38, 0.42), [Pu(2.6, 3.8, 2.1, cuadros), v_(0.6, 1.8, 1.0, 1.9), Lamina(0, 4.4, 2.4, 2.8), M(0, 4.4, 2.5, 2.6, 0.8, (0.6, 0.6, 0.6), "cortina"), Seto(0.1, 2.4, 2.7, 3.3, 0.1, 29)], marco=0, reg="concreto", pretil=0.1),
    "BeigeDosPisos": casa("BeigeDosPisos", 5.8, (0.64, 0.52, 0.42), [v_(1.4, 3.2, 1.0, 2.1, hoja=cuadros), Pu(0.3, 1.1, 2.2, blanca_p), *terraza(0.0, 4.2, 3.0, (0.6, 0.48, 0.38), 0.8), V(1.0, 2.9, 3.5, 5.0, marco=0, hoja=cuadros), Lamina(0, 4.2, 5.5, 5.8)], marco=0, reg="concreto", pretil=0.1),
    "AzulLadrilloAlto": casa("AzulLadrilloAlto", 7.4, (0.06, 0.34, 0.72), [Pu(0.5, 1.4, 2.3, de_tablas((0.26, 0.14, 0.1))), v_(2.0, 3.8, 1.0, 2.2), *terraza(0, 4.4, 3.0, (0.1, 0.4, 0.76), 0.8), V(0.6, 1.5, 3.2, 5.0, marco=0, hoja=oscura), V(2.2, 3.8, 3.6, 5.0, marco=0, hoja=oscura), Ladrillo(0, 4.4, 5.7, 7.3, TAB), *[Seto(a, a + 0.55, 3.9, 4.4, 0.7, i + 40) for i, a in enumerate((0.4, 1.6, 2.8, 3.8))]], marco=0, pretil=0.1),
    "TabiquePintas": tabicada("TabiquePintas", 6.7, 4.6, [v_(0.8, 2.4, 1.2, 2.2, hoja=cuadros), v_(4.2, 5.6, 1.2, 2.2, hoja=cuadros), R(2.6, 3.8, 2.8, 3.5, PARED, ("SE VENDE", 0.5, 0.2, AZ, NEGRITA, 1.0), d=0.03), Graf(3.4, 1.0, "norte", (0.1, 0.1, 0.12), 0.6)], color=TAB_O, castillos=(0.0, 3.3, 6.5)),
    "PapasPorton": casa("PapasPorton", 3.3, (0.74, 0.73, 0.7), [Pu(0.5, 1.4, 2.2, blanca_p), Pu(1.7, 4.1, 2.4, cuadros), L("PAPAS LA RIBEREÑA", 2.2, 2.7, 0.26, TINTA, NEGRITA, 3.6)], marco=0, pretil=0.1),
    "CoralLamina": casa("CoralLamina", 6.4, (0.84, 0.36, 0.26), [Pu(0.6, 1.5, 2.3, blanca_p), v_(2.8, 5.8, 0.5, 2.3, hoja=cuadros), *terraza(0, 6.6, 3.0, (0.8, 0.5, 0.36), 0.8), V(0.6, 1.4, 3.2, 5.0, marco=0, hoja=aluminio), V(2.4, 4.4, 3.7, 5.0, marco=0, hoja=cuadros), Lamina(0, 6.6, 6.1, 6.4, (0.74, 0.7, 0.56))], marco=0, pretil=0.1),
    "TurquesaBarandal": casa("TurquesaBarandal", 4.0, (0.24, 0.6, 0.66), [Pu(1.0, 2.0, 2.3, blanca_p), V(4.0, 6.0, 1.0, 2.1, marco=0, hoja=aluminio), volado(0, 6.7, 2.9, 0.15, 0.4, PARED), RejaAlta(0.1, 6.6, 3.1, 0.9, (0.4, 0.66, 0.76)), Seto(2.6, 3.4, -0.1, 0.7, 0.4, 33)], marco=0, pretil=0.9),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("margen_rio").construir(RECETAS)
