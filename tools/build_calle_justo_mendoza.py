"""Calle justo_mendoza: Mariano Silva entre 20 de Noviembre y Justo Mendoza. Referencias: refs/calles/16_justo_mendoza.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_justo_mendoza.py [-- CoralCochera ...]

Acera oriente (Block_Centro_15): CoralCochera y BardaGrafiti. Acera poniente (Block_Centro_13): ColegioCeleste … CasonaDeslavada.
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

AZULETE, MUY_CLARA = (0.2, 0.4, 0.7), (0.92, 0.84, 0.74)
RECETAS = {
    "CoralCochera": casa("CoralCochera", 5.8, CORAL, [V(2.4, 4.6, 0.9, 2.9, hoja=oscura), V(5.6, 7.8, 0.9, 2.9, hoja=oscura), Pu(13.2, 18.6, 3.0, cancel), M(13.0, 18.8, 3.05, 3.2, 0.06, VINO), *Grafos([("hug", 3.5, 1.2, 1.1, NARANJA, MANO), ("Anita", 10.2, 1.8, 0.5, BLANCA, MANO), ("muk", 11.2, 0.8, 0.7, TINTA, MANO), ("FIP", 8.9, 1.0, 0.5, ROSA, MANO)])], marco=CANTERA, g=0.22, medidores=((12.4, 1.8),), manchas=((11.8, 0.6, 0.7), (1.2, 0.5, 0.5))),
    "BardaGrafiti": casa("BardaGrafiti", 5.2, ARENA, [R(0.2, 1.2, 1.6, 2.5, (0.02, 0.3, 0.12), ("PENSIÓN", 0.6, 0.2, BLANCA, NEGRITA, 0.85), ("8 a 20 h", 0.25, 0.16, BLANCA, FINA), d=0.04)],
        lados={1: [], 2: [], 3: [], 4: [], 5: [*Grafos([("SMOKER", 3.0, 1.2, 0.7, TINTA, MANO), ("23", 5.6, 1.3, 0.6, (0.02, 0.35, 0.3), MANO), ("murex", 9.4, 1.0, 1.0, (0.02, 0.35, 0.3), MANO), ("ones", 14.0, 1.1, 1.0, TINTA, MANO)]), M(0, 17.9, -0.2, 0.85, 0.015, (0.4, 0.06, 0.04))]}, marco=0, manchas=((1.6, 0.7, 0.4),)),
    "ColegioCeleste": casa("ColegioCeleste", 6.6, (0.28, 0.48, 0.78), [V(0.9, 4.3, 1.3, 3.0, hoja=aluminio, reja=True), V(6.0, 9.9, 1.3, 3.0, hoja=aluminio, reja=True), Pu(13.0, 14.6, 3.0, de_reja(BLANCA)), Copete(12.6, 15.0, 3.3), R(3.0, 9.2, 3.5, 4.8, BLANCA, ("Colegio del Lerma", 0.62, 0.62, (0.15, 0.3, 0.5), MANO, 5.0), ("PREESCOLAR · PRIMARIA", 0.22, 0.26, (0.15, 0.3, 0.5), NEGRITA, 4.6), d=0.12), *[V(u, u + 2.2, 5.0, 6.1, marco=0, hoja=aluminio, reja=True) for u in (1.0, 7.0)]], marco=CANTERA, g=0.2, bajo=(1.1, (0.06, 0.14, 0.4)), medidores=((12.0, 1.7),)),
    "CasaBlancaCantera": casa("CasaBlancaCantera", 5.0, BLANCA, [V(0.9, 2.0, 0.8, 2.8, hoja=oscura, reja=True), Pu(3.4, 4.6, 2.8, de_tablas((0.3, 0.3, 0.3)))], lados={1: [V(1.0, 2.1, 0.8, 2.8, hoja=oscura, reja=True), Pu(3.7, 7.2, 2.9, de_tablas((0.4, 0.36, 0.32)))]}, marco=CANTERA, g=0.22, medidores=((0.5, 1.6),)),
    "MuroPortonAzul": casa("MuroPortonAzul", 4.2, (0.75, 0.6, 0.46), [Pu(5.6, 10.9, 3.0, de_tablas((0.15, 0.42, 0.65))), V(4.3, 5.2, 0.0, 2.9, marco=0, hoja=de_tablas((0.35, 0.28, 0.22)))], marco=0, manchas=((1.2, 1.6, 0.9), (2.8, 2.4, 0.7), (2.2, 0.7, 0.8), (3.6, 1.2, 0.5))),
    "CasonaDeslavada": casa("CasonaDeslavada", 5.6, MUY_CLARA, [V(3.0, 4.7, 0.2, 3.2, hoja=madera, reja=True, arco=0.3), V(9.4, 11.1, 0.2, 3.2, hoja=madera, reja=True, arco=0.3), Copete(2.6, 5.1, 3.5), Copete(9.0, 11.5, 3.5), *Grafos([("Luje", 6.9, 1.4, 0.8, CELESTE, MANO), ("JERE", 12.4, 1.3, 0.7, TINTA, MANO)])], marco=CANTERA, g=0.26, cornisa_=0.7, bajo=(1.0, (0.85, 0.72, 0.55)), manchas=((1.2, 4.6, 0.6), (5.6, 0.8, 0.6), (7.8, 4.7, 0.8), (1.0, 1.6, 0.4))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("justo_mendoza").construir(RECETAS)
