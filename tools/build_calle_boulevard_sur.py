"""Calle boulevard_sur: Blvd. Lázaro Cárdenas, acera poniente, de Zaragoza a Riva Palacio. Referencias: refs/calles/27_boulevard_2.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_sur.py [-- TorreBlanca ...]

Block_Cuestas_03. Los árboles del camellón tapan parte de las fachadas en las fotos: los vanos de esos paños son aproximados.
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *

NAR, AMAR, VINO, GRAZ = (0.82, 0.36, 0.2), (0.82, 0.56, 0.16), (0.42, 0.12, 0.1), (0.42, 0.52, 0.62)
tabla_c = de_tableros((0.28, 0.14, 0.08), 0.0, 4)

RECETAS = {
    "MuroDelHule": casa("MuroDelHule", 4.4, (0.62, 0.54, 0.44), [Pu(0.8, 1.8, 2.5, de_tablas((0.28, 0.15, 0.09))), Ladrillo(2.2, 3.4, 0.2, 2.6, (0.6, 0.36, 0.28)), R(4.2, 6.4, 1.0, 2.6, (0.82, 0.8, 0.76), ("UNIDAD SIN", 0.78, 0.24, TINTA, NEGRITA, 1.9), ("RUIDO", 0.45, 0.44, ROJA, NEGRITA, 1.9), ("no tire basura", 0.14, 0.16, TINTA, NEGRITA, 1.7), d=0.012)], marco=0, reg="concreto", manchas=((3.6, 3.2, 0.7), (1.2, 3.4, 0.5), (6.6, 0.7, 0.4)), cornisa_=0.1, c_cornisa=(0.4, 0.3, 0.24)),
    "CremaRejaAzul": casa("CremaRejaAzul", 6.8, (0.86, 0.78, 0.64), [Pu(0.8, 3.0, 2.7, de_reja((0.2, 0.28, 0.42))), V(3.8, 5.2, 0.9, 2.6, marco=BLANCA, hoja=blanca_v, reja=True), V(6.4, 7.8, 0.9, 2.6, marco=BLANCA, hoja=blanca_v, reja=True), volado(0, 9.0, 3.3, 0.25, 0.6), Barandal(0.2, 5.0, 3.55, 0.9), V(1.0, 2.6, 3.8, 5.6, marco=BLANCA, hoja=oscura), V(5.8, 7.6, 4.1, 5.6, marco=BLANCA, hoja=oscura)], marco=0, g=0.12, zocalo=(0.7, (0.7, 0.6, 0.48))),
    "TorreBlanca": casa("TorreBlanca", 13.8, (0.88, 0.88, 0.88), [V(0.6, 5.4, 0.3, 2.8, marco=0, hoja=aluminio), Pu(6.0, 7.4, 2.8, aluminio), V(8.0, 11.4, 0.3, 2.8, marco=0, hoja=aluminio), volado(0, 12.0, 3.2, 0.4, 0.5), corrida(1.0, 11.0, 4.6, 6.4), V(1.0, 4.2, 8.0, 10.0, marco=0, hoja=oscura), V(7.6, 11.0, 8.0, 10.0, marco=0, hoja=oscura), V(1.0, 4.2, 11.2, 12.8, marco=0, hoja=oscura), V(7.6, 11.0, 11.2, 12.8, marco=0, hoja=oscura)], marco=0),
    "PortonCafeGrande": casa("PortonCafeGrande", 6.6, (0.76, 0.6, 0.42), [Pu(0.6, 5.6, 3.1, tabla_c), E_(3.1, 1.6), Pu(6.2, 9.8, 3.1, tabla_c), M(0, 10.5, 3.3, 3.8, 0.4, (0.66, 0.5, 0.34)), V(1.4, 3.6, 4.4, 5.8, marco=0, hoja=oscura), V(6.8, 9.0, 4.4, 5.8, marco=0, hoja=oscura), Balaustrada(4.2, 6.2, 4.0, (0.8, 0.66, 0.5))], marco=0),
    "VerdeMusgo": casa("VerdeMusgo", 6.8, (0.26, 0.34, 0.16), [Pu(0.6, 3.6, 2.7, parda), Pu(4.2, 5.2, 2.6, negra), V(6.0, 8.6, 1.1, 2.6, marco=0, hoja=oscura, reja=True), volado(0, 9.5, 3.2, 0.3, 0.8, (0.3, 0.4, 0.18)), Barandal(0.05, 9.4, 3.5, 1.0), corrida(0.8, 4.0, 4.0, 5.8), corrida(5.0, 8.8, 4.0, 5.8)], marco=0),
    "LadrilloRosa": casa("LadrilloRosa", 7.6, (0.72, 0.42, 0.36), [Pu(0.5, 2.8, 2.7, lamina), Pu(3.4, 4.4, 2.6, parda), Ladrillo(0.1, 4.9, 3.4, 7.4), V(0.8, 2.2, 4.4, 5.8, marco=0, hoja=aluminio), V(2.9, 4.3, 4.4, 5.8, marco=0, hoja=aluminio), volado(0, 5.0, 3.1, 0.3, 0.4, (0.6, 0.52, 0.46))], marco=0),
    "CremaArbolada": casa("CremaArbolada", 4.8, (0.84, 0.72, 0.52), [copa(3.4, 14, 2.6, 1.9), V(0.8, 2.2, 1.0, 2.6, marco=BLANCA, hoja=blanca_v, reja=True), Pu(3.0, 4.0, 2.6, madera), Pu(4.6, 6.6, 2.7, garage)], marco=0, g=0.1, zocalo=(0.8, MARRON), cornisa_=0.15, c_cornisa=CREMITA),
    "TapiceriaLona": casa("TapiceriaLona", 5.0, (0.8, 0.78, 0.78), [Pu(0.6, 4.4, 2.8, abierto(3)), L("TAPICERÍA", 2.5, 3.8, 0.5, (0.5, 0.06, 0.2), NEGRITA, 3.4, 0.03), L("EL COSTURÓN", 2.5, 3.2, 0.42, (0.5, 0.06, 0.2), NEGRITA, 3.4, 0.03), Pu(5.4, 7.4, 2.7, lamina)], marco=0, zocalo=(0.8, VINO)),
    "AguaMarinaChica": casa("AguaMarinaChica", 4.6, (0.5, 0.7, 0.66), [Pu(0.5, 1.5, 2.6, blanca_p), V(2.2, 3.4, 1.1, 2.4, marco=BLANCA, hoja=blanca_v, reja=True)], marco=0, g=0.1, zocalo=(0.8, (0.2, 0.42, 0.4))),
    "TiendaEscalones": casa("TiendaEscalones", 6.6, (0.76, 0.7, 0.62), [Pu(0.6, 3.8, 2.8, abierto(3, 0.2)), percha(0.9, 3.6, 2.3, 5), Pu(4.6, 8.4, 2.8, cuadros), T(0.4, 4.0, 2.9, 1.0, (0.36, 0.1, 0.3), "NOVEDADES MIMÍ", 0.6, faldon=0.3), volado(0, 9.6, 3.6, 0.4, 0.4, (0.82, 0.76, 0.68)), corrida(0.8, 4.2, 4.4, 5.8), corrida(5.2, 8.8, 4.4, 5.8)], marco=0, zocalo=(0.3, NAR)),
    "RojaTerraza": casa("RojaTerraza", 8.2, (0.68, 0.2, 0.14), [copa(5.4, 6, 2.2, 1.4), Pu(0.6, 3.4, 2.7, lamina), Pu(4.0, 5.0, 2.6, madera), V(5.8, 7.2, 1.1, 2.5, marco=0, hoja=oscura, reja=True), volado(0, 7.9, 3.3, 0.35, 0.6, (0.76, 0.3, 0.2)), V(1.0, 3.2, 4.2, 5.8, marco=0, hoja=oscura), V(4.6, 6.8, 4.2, 5.8, marco=0, hoja=oscura), RejaAlta(0.2, 7.7, 8.2, 0.9)], marco=0),
    "BlancaVidrios": casa("BlancaVidrios", 9.6, (0.88, 0.9, 0.9), [copa(2.2, 16, 2.2, 1.4), Pu(0.6, 4.2, 2.7, blanca_l), Pu(5.0, 6.2, 2.7, aluminio), *[q for y in (3.6, 6.6) for q in (volado(0, 8.0, y - 0.4, 0.3, 0.6), corrida(0.8, 4.4, y + 0.6, y + 2.2), V(5.0, 7.2, y + 0.2, y + 2.2, marco=0, hoja=de_vidrio((0.3, 0.5, 0.5), 3)), R(4.8, 7.6, y, y + 0.9, (0.35, 0.5, 0.5), d=0.6))]], marco=0),
    "LadrilloRojizo": casa("LadrilloRojizo", 6.4, (0.45, 0.16, 0.12), [Pu(0.4, 1.4, 2.6, negra), V(2.0, 3.6, 1.1, 2.6, marco=BLANCA, hoja=blanca_v, reja=True), V(0.5, 1.7, 3.8, 5.4, marco=BLANCA, hoja=blanca_v), V(2.4, 3.6, 3.8, 5.4, marco=BLANCA, hoja=blanca_v), M(0, 4.1, 6.0, 6.4, 0.15, BLANCA)], marco=0, g=0.12),
    "PortonEmpresa": casa("PortonEmpresa", 5.0, (0.46, 0.2, 0.13), [Pu(0.4, 5.0, 3.6, de_tableros((0.42, 0.18, 0.12), 0.0, 3)), L("EMPRESA SEGURA", 2.7, 2.9, 0.24, BLANCA, NEGRITA, 2.6, -0.12), E_(2.7, 1.5), L("USO DE GRÚA", 2.7, 1.1, 0.2, BLANCA, NEGRITA, 1.8, -0.12), Ladrillo(0.1, 5.3, 3.8, 4.9)], marco=0, pretil=0.1),
    "RosaMirador": casa("RosaMirador", 9.4, (0.82, 0.74, 0.68), [Pu(0.4, 1.5, 2.6, parda), X(lambda m, f, n: (disco(m, f, n, 3.0, 1.6, 0.6, (0.3, 0.45, 0.2), 0.015), disco(m, f, n, 3.0, 1.6, 0.35, AMAR, 0.02))), *[q for y in (3.4, 6.4) for q in (M(0.2, 4.6, y - 0.2, y + 0.6, 0.6, (0.74, 0.28, 0.3)), M(0.2, 4.6, y + 0.6, y + 2.1, 0.5, (0.5, 0.6, 0.64), "vidrio"), *[M(u - 0.05, u + 0.05, y + 0.6, y + 2.1, 0.56, (0.74, 0.28, 0.3)) for u in (0.25, 1.35, 2.4, 3.45, 4.55)])], M(0.2, 4.6, 8.5, 8.9, 0.6, (0.74, 0.28, 0.3))], marco=0),
    "NaranjaAngosta": casa("NaranjaAngosta", 8.6, (0.8, 0.36, 0.16), [Pu(0.4, 1.4, 2.6, negra), Pu(1.9, 3.5, 2.7, corre(GRIS_C)), V(0.8, 3.0, 4.0, 5.2, marco=0, hoja=aluminio), V(0.8, 1.8, 6.6, 7.6, marco=0, hoja=aluminio), V(2.2, 3.2, 6.6, 7.6, marco=0, hoja=aluminio), Fr(0, 3.9, 5.9, 6.1, 0.05, (0.6, 0.24, 0.1))], marco=0, zocalo=(0.9, (0.3, 0.4, 0.46))),
    "AmarillaCelosia": casa("AmarillaCelosia", 7.8, AMAR, [Pu(0.6, 4.0, 2.8, corre((0.85, 0.66, 0.34))), Pu(4.4, 5.2, 2.6, negra), volado(0, 5.6, 3.2, 0.3, 0.8, (0.86, 0.62, 0.2)), Barandal(0.1, 5.5, 3.5, 0.9, (0.9, 0.7, 0.3)), corrida(0.6, 5.0, 4.0, 5.6), Celosia(0.2, 5.4, 6.4, 7.4), *Grafos([("REFACCIONES", 2.3, 2.95, 0.22, ROJA, NEGRITA)])], marco=0, zocalo=(0.9, (0.75, 0.3, 0.08))),
    "GrisBalaustres": casa("GrisBalaustres", 7.2, GRAZ, [Pu(0.4, 3.0, 2.7, corre((0.22, 0.34, 0.42))), Pu(3.6, 4.6, 2.6, cuadros), volado(0, 5.2, 3.2, 0.3, 0.7, (0.6, 0.66, 0.7)), Balaustrada(0.1, 5.1, 3.5, (0.7, 0.74, 0.76)), V(0.8, 2.2, 3.8, 5.6, marco=0, hoja=blanca_v), V(3.0, 4.4, 3.8, 5.6, marco=0, hoja=blanca_v)], marco=0),
    "VinoBaja": casa("VinoBaja", 6.6, VINO, [Pu(0.5, 3.0, 2.7, abierto(2)), R(0.3, 4.0, 2.9, 3.7, (0.14, 0.22, 0.4), ("PAPELERÍA TINTA", 0.5, 0.32, BLANCA, NEGRITA, 3.2), d=0.1), V(1.0, 3.2, 4.4, 5.8, marco=0, hoja=aluminio)], marco=0),
    "AzulMostrador": casa("AzulMostrador", 8.8, (0.12, 0.34, 0.5), [Pu(0.5, 2.4, 2.7, corre((0.2, 0.22, 0.24))), Pu(2.9, 5.0, 2.7, corre((0.2, 0.22, 0.24))), M(0, 5.48, 3.2, 3.5, 0.7, (0.1, 0.3, 0.46)), Barandal(0.05, 5.4, 3.5, 0.9, (0.6, 0.72, 0.8)), corrida(0.5, 5.0, 4.0, 5.6), M(0, 5.48, 6.2, 6.5, 0.7, (0.1, 0.3, 0.46)), Barandal(0.05, 5.4, 6.5, 0.9, (0.6, 0.72, 0.8)), corrida(0.5, 5.0, 7.0, 8.4)], marco=0, zocalo=(0.9, (0.2, 0.42, 0.3))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard_sur").construir(RECETAS)
