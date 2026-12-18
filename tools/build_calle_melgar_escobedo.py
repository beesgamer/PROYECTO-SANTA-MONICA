"""Calle melgar_escobedo: Agustín Melgar y Mariano Escobedo, de Nicolás Bravo al Eje. Referencias: refs/calles/26_melgar_escobedo.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_melgar_escobedo.py [-- LilaRuina ...]

Block_Cuestas_04, 06 y 08. Los retratos del mural de la barbería no se copian. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *

AMAR, OCRE_R, LILA, MORADO = (0.85, 0.72, 0.28), (0.62, 0.5, 0.3), (0.62, 0.4, 0.52), (0.26, 0.1, 0.4)
VERDE_B, CAFE_P, LIMA, CREMA_B = (0.35, 0.58, 0.38), (0.36, 0.22, 0.14), (0.72, 0.72, 0.42), (0.84, 0.76, 0.64)
tubo, arcos = corre((0.4, 0.28, 0.22)), de_reja((0.8, 0.76, 0.66))
SPRAY = [(0.2, 0.35, 0.6), TINTA, (0.2, 0.45, 0.35), (0.5, 0.5, 0.55)]


def pintas(u0, u1, semilla, n_=6, y=0.5):
    """Grafitis sueltos en la parte baja del muro."""
    al = np.random.default_rng(semilla)
    P = ("SNEK", "DUX", "MAK", "RAZO", "ONIX", "KLE", "TOR", "VIKO")
    return Grafos([(P[int(al.integers(8))], al.uniform(u0 + 0.6, u1 - 0.6), y + al.uniform(0.2, 1.2), al.uniform(0.35, 0.8), SPRAY[int(al.integers(4))], MANO) for _ in range(n_)])


RECETAS = {
    # ---------------------------------------------- Agustín Melgar, acera norte
    "PiedraHerreria": casa("PiedraHerreria", 7.0, (0.56, 0.54, 0.52), [Laja(0.1, 9.4, -0.3, 3.2, (0.66, 0.46, 0.36), 6), V(1.2, 5.0, 0.6, 2.6, marco=0, hoja=oscura, reja=True), Pu(7.0, 8.4, 2.6, cancel), volado(0, 9.5, 3.3, 0.35, 0.8, (0.6, 0.58, 0.56)), Barandal(0.1, 9.4, 3.65, 1.1), corrida(1.0, 4.0, 3.8, 6.0), corrida(4.6, 8.6, 3.8, 6.0), volado(0, 9.5, 6.3, 0.4, 0.8, (0.6, 0.58, 0.56))], marco=0, reg="concreto"),
    "RojizaPortonBlanco": casa("RojizaPortonBlanco", 4.6, (0.42, 0.15, 0.1), [Pu(5.0, 9.6, 2.9, cuadros), Pu(1.6, 2.7, 2.6, parda), RejaAlta(0.1, 9.8, 4.5, 1.3, (0.1, 0.09, 0.09)), *Grafos([("OXEAK", 7.4, 0.9, 0.5, (0.6, 0.66, 0.3), MANO)])], marco=0, pretil=0.1),
    "AmarillaPortonCafe": casa("AmarillaPortonCafe", 4.4, AMAR, [Pu(0.6, 5.2, 2.9, tubo), Pu(5.6, 6.8, 2.5, tubo), V(9.4, 12.2, 1.0, 2.5, marco=0, hoja=aluminio, reja=True), volado(0, 14.2, 3.4, 0.2, 0.4, AMAR), RejaAlta(0.1, 14.2, 4.3, 1.4, (0.1, 0.09, 0.09))], marco=0, zocalo=(0.9, CAFE_P), pretil=0.1),
    "CremaPersianas": casa("CremaPersianas", 9.0, (0.86, 0.8, 0.5), [Pu(0.3, 1.3, 2.4, lamina), V(1.8, 2.8, 1.3, 2.7, marco=0, hoja=blanca_v), V(0.8, 2.4, 4.2, 5.4, marco=0, hoja=blanca_v), V(0.8, 2.4, 6.8, 8.0, marco=0, hoja=blanca_v)], marco=0),
    "AmarillaRemetida": casa("AmarillaRemetida", 4.6, (0.86, 0.7, 0.24), [Pu(6.4, 10.0, 2.7, garage), volado(0.2, 15.0, 3.1, 0.5, 0.7, (0.88, 0.75, 0.34)), M(0, 15.5, 3.8, 4.3, 0.05, GRIS_C), V(1.4, 4.0, 1.6, 2.6, marco=0, hoja=aluminio), Pu(12.2, 13.2, 2.5, parda)], marco=0, zocalo=(1.2, CAFE_P), medidores=((11.2, 1.6),)),
    "OcreRugosa": casa("OcreRugosa", 7.4, OCRE_R, [Pu(1.0, 2.1, 2.7, negra), V(4.6, 6.0, 1.2, 3.2, marco=0, hoja=oscura, reja=True), Fr(4.5, 6.1, 4.2, 6.4, 0.04, (0.68, 0.56, 0.36))], marco=0, reg="concreto", manchas=((3.2, 1.0, 0.6), (8.0, 4.4, 0.6))),
    "RosaDescarapelada": casa("RosaDescarapelada", 5.4, (0.78, 0.58, 0.44), [V(2.0, 3.8, 1.2, 2.3, marco=(0.55, 0.16, 0.12), hoja=oscura, reja=True), Pu(5.8, 6.8, 2.6, de_tableros((0.04, 0.12, 0.08), 0.5, 3), marco=(0.6, 0.2, 0.15))], marco=0, g=0.18, reg="concreto", faroles=((5.4, 3.0),), cornisa_=0.15, c_cornisa=(0.42, 0.28, 0.2), manchas=((0.9, 2.4, 0.6), (4.6, 3.6, 0.7), (2.8, 0.6, 0.6), (7.3, 1.0, 0.4))),
    "GrisVentanaAzul": casa("GrisVentanaAzul", 6.0, (0.6, 0.57, 0.53), [V(1.4, 2.8, 1.0, 2.4, marco=(0.08, 0.28, 0.6), hoja=oscura, reja=True), Pu(4.4, 5.6, 2.7, de_reja((0.06, 0.22, 0.5)), marco=(0.08, 0.28, 0.6)), Pu(6.7, 7.6, 2.8, de_tablas((0.14, 0.07, 0.05)), marco=(0.6, 0.34, 0.28)), Pil(0.15, 0.3, None, 5.9, 0.12, (0.5, 0.38, 0.28))], marco=0, g=0.18, reg="concreto", cornisa_=0.2, c_cornisa=(0.42, 0.3, 0.22), manchas=((3.6, 3.6, 0.9), (6.1, 1.0, 0.5), (0.8, 1.6, 0.4))),
    # ---------------------------------------------- Agustín Melgar, acera sur
    "CremaCocheras": casa("CremaCocheras", 6.8, CREMA_B, [Pu(0.2, 1.9, 2.8, garage), Pu(2.2, 3.9, 2.8, cuadros), volado(0, 4.1, 3.3, 0.3, 0.4, CREMA_B), V(2.2, 3.6, 4.4, 5.8, marco=0, hoja=oscura, balcon=True)], marco=0),
    "RojaToldillos": casa("RojaToldillos", 7.0, (0.56, 0.07, 0.07), [Pu(0.3, 2.6, 2.6, corre((0.45, 0.46, 0.5))), Pu(3.1, 4.2, 2.5, corre((0.45, 0.46, 0.5))), T(0.2, 4.2, 2.65, 0.6, (0.85, 0.84, 0.82), faldon=0.2), V(0.4, 2.2, 4.0, 5.6, marco=BLANCA, hoja=blanca_v), V(2.9, 4.1, 4.0, 5.6, marco=BLANCA, hoja=blanca_v)], marco=0, g=0.1),
    "SolarLaminaBlanca": casa("SolarLaminaBlanca", 3.8, (0.7, 0.69, 0.67), [Pu(0.4, 3.2, 2.9, corre((0.5, 0.55, 0.6))), M(3.2, 5.2, -0.2, 3.2, 0.03, (0.5, 0.55, 0.6), "liso"), E_(4.2, 1.3), Ladrillo(5.4, 11.1, -0.2, 3.7, (0.74, 0.73, 0.71))], marco=0, reg="concreto", pretil=0.1),
    "SalmonAzul": casa("SalmonAzul", 7.0, (0.86, 0.52, 0.36), [Pu(0.4, 2.9, 2.7, cancel), Pu(4.0, 5.0, 2.6, cancel), M(3.3, 6.4, -0.3, 1.4, 0.025, (0.1, 0.36, 0.58)), volado(0, 6.5, 3.2, 1.0, 0.45, (0.86, 0.52, 0.36)), V(0.8, 2.6, 4.4, 5.6, marco=0, hoja=aluminio), V(4.0, 5.4, 4.4, 5.6, marco=0, hoja=aluminio)], marco=0, medidores=((3.1, 1.7),)),
    "VerdeVentanal": casa("VerdeVentanal", 7.0, (0.46, 0.58, 0.34), [V(0.9, 4.2, 1.0, 2.6, marco=(0.52, 0.64, 0.4), hoja=oscura, reja=True), Pu(4.7, 5.6, 2.6, cancel), volado(0, 5.8, 3.3, 0.3, 0.8), Barandal(0.05, 5.7, 3.6, 1.1), V(1.0, 3.0, 4.0, 5.8, marco=0, hoja=oscura), V(3.8, 5.0, 3.7, 5.8, marco=0, hoja=oscura)], marco=0, g=0.1),
    "AmarillaPuertaAzul": casa("AmarillaPuertaAzul", 5.4, (0.82, 0.72, 0.34), [Ladrillo(0.1, 6.8, 1.0, 5.2, (0.82, 0.73, 0.38)), Pu(3.8, 5.2, 2.7, de_reja((0.05, 0.07, 0.2)))], marco=(0.7, 0.56, 0.36), g=0.16, zocalo=(1.0, (0.4, 0.3, 0.24)), medidores=((3.0, 1.6), (6.0, 2.4))),
    "LilaRuina": casa("LilaRuina", 6.2, LILA, [Pu(0.6, 2.6, 2.6, corre((0.08, 0.16, 0.42))), Laja(4.0, 7.6, 2.6, 5.6, (0.75, 0.56, 0.48), 4), Pu(5.6, 6.6, 2.6, de_tablas((0.24, 0.14, 0.1)), marco=(0.5, 0.2, 0.18)), Seto(3.8, 7.4, 5.0, 6.4, 0.5, 9), Seto(7.0, 7.5, 3.4, 5.4, 0.2, 4)], marco=0, g=0.14, reg="concreto", manchas=((3.4, 3.4, 0.6), (4.6, 1.2, 0.5))),
    "GrisPuertaRoja": casa("GrisPuertaRoja", 6.4, (0.56, 0.56, 0.58), [Pu(1.0, 2.4, 2.8, de_reja((0.5, 0.1, 0.06))), Copete(0.5, 2.9, 3.15, CANT), V(1.2, 2.2, 4.0, 5.2, marco=CANT, hoja=blanca_v), Pu(3.5, 5.2, 2.7, blanca_l)], marco=CANT, g=0.26, reg="concreto", manchas=((3.1, 2.6, 0.5), (0.5, 4.2, 0.4))),
    "MuroGrafiti": casa("MuroGrafiti", 7.6, (0.52, 0.46, 0.38), [V(2.0, 2.9, 3.4, 4.1, marco=BLANCA, hoja=oscura), V(4.6, 7.0, 1.6, 3.3, marco=BLANCA, hoja=cancel), V(8.0, 9.2, 3.4, 4.1, marco=BLANCA, hoja=oscura), V(11.6, 12.8, 3.6, 4.3, marco=BLANCA, hoja=oscura), *pintas(0.4, 16.0, 5, 9)], marco=0, g=0.1, reg="concreto", zocalo=(0.8, (0.45, 0.44, 0.42))),
    # ---------------------------------------------- Mariano Escobedo, acera norte
    "BeigeReja": casa("BeigeReja", 5.0, (0.78, 0.75, 0.7), [V(1.6, 3.6, 0.9, 2.5, marco=(0.7, 0.54, 0.36), hoja=arcos), Fr(1.0, 4.4, 2.7, 4.3, 0.03, (0.7, 0.54, 0.36)), Pu(4.8, 5.7, 2.5, de_reja((0.5, 0.42, 0.24)))], marco=0, g=0.14, reg="concreto"),
    "BlancaRuinosa": casa("BlancaRuinosa", 4.8, (0.78, 0.74, 0.68), [V(1.2, 2.8, 1.0, 2.4, marco=0, hoja=oscura, reja=True), Pu(6.4, 7.6, 2.5, de_reja((0.2, 0.12, 0.08)))], marco=(0.6, 0.5, 0.42), g=0.1, reg="concreto", cornisa_=0.15, c_cornisa=(0.4, 0.3, 0.24), manchas=((4.2, 1.2, 0.9), (3.8, 3.4, 0.7), (5.6, 3.8, 0.6), (0.6, 3.6, 0.6), (0.6, 0.8, 0.5))),
    "BardaLadrilloBlanca": casa("BardaLadrilloBlanca", 4.2, (0.74, 0.68, 0.6), [Ladrillo(0.1, 6.9, 1.6, 4.1, (0.78, 0.72, 0.66)), Pu(2.0, 5.2, 2.7, corre((0.3, 0.2, 0.15)))], marco=0, reg="concreto", pretil=0.1, manchas=((1.0, 0.9, 0.5),)),
    "LadrilloRejaRosa": casa("LadrilloRejaRosa", 7.4, (0.52, 0.36, 0.28), [Ladrillo(0.1, 5.4, -0.3, 7.2, (0.62, 0.36, 0.26)), Pu(0.4, 4.9, 2.8, de_reja((0.66, 0.44, 0.38))), M(0, 5.5, 3.0, 3.3, 0.2, (0.6, 0.54, 0.46), "concreto"), V(1.6, 3.8, 4.0, 5.6, marco=0, hoja=de_vidrio((0.66, 0.44, 0.38), 3)), V(4.2, 5.0, 3.8, 5.6, marco=0, hoja=blanca_v)], marco=0),
    "AmarillaTejas": casa("AmarillaTejas", 4.9, (0.82, 0.5, 0.06), [Pu(4.8, 6.0, 2.8, cancel), V(1.4, 2.4, 1.0, 2.7, hoja=madera), Tejas(0, 9.7, 4.7, 0.35, 0.2, (0.4, 0.18, 0.1))], marco=CANT, g=0.24, medidores=((6.6, 1.8),), manchas=((7.8, 3.6, 0.5), (3.4, 0.7, 0.4))),
    "VerdeBalconTendido": casa("VerdeBalconTendido", 7.0, (0.06, 0.26, 0.14), [Pu(0.5, 1.6, 2.6, blanca_p), Pu(2.1, 5.2, 2.8, parda), M(1.9, 7.2, -0.3, 3.1, 0.02, (0.82, 0.48, 0.34)), Pu(5.7, 6.8, 2.6, parda), L("75A", 5.45, 2.4, 0.24, TINTA, MANO, None, 0.04), volado(0, 5.6, 3.3, 0.3, 0.8, (0.5, 0.56, 0.52)), Barandal(0.05, 5.5, 3.6, 1.0, BLANCA), R(1.6, 2.4, 3.7, 4.7, (0.6, 0.08, 0.14), d=0.72), V(2.0, 4.6, 3.9, 5.7, marco=0, hoja=blanca_v), V(6.0, 6.9, 4.2, 5.4, marco=0, hoja=oscura)], marco=0),
    "BeigeChica": casa("BeigeChica", 5.6, (0.76, 0.62, 0.48), [V(0.2, 1.0, 1.2, 2.3, marco=0, hoja=blanca_v, reja=True), Pu(1.5, 2.6, 2.5, cuadros), L("83", 1.3, 2.6, 0.2, TINTA, MANO, None, 0.02), volado(0, 3.0, 3.1, 0.2, 0.5, (0.68, 0.56, 0.46))], marco=0),
    "SalmonBalaustre": casa("SalmonBalaustre", 7.0, (0.88, 0.52, 0.36), [Pu(0.2, 2.2, 2.7, parda), Pu(2.4, 3.2, 2.7, parda), V(3.4, 4.1, 1.6, 2.6, marco=0, hoja=oscura), volado(0, 4.2, 3.2, 0.3, 0.6, (0.86, 0.76, 0.68)), Balaustrada(2.4, 4.2, 3.5, (0.78, 0.62, 0.48)), V(0.6, 2.0, 4.0, 5.6, marco=0, hoja=oscura), V(2.7, 3.7, 3.6, 5.6, marco=0, hoja=oscura)], marco=0),
    # ---------------------------------------------- Mariano Escobedo, acera sur
    "MoradaArcos": casa("MoradaArcos", 7.0, MORADO, [Pu(0.3, 1.5, 2.6, arcos, arco=0.4), Pu(2.1, 5.2, 2.8, arcos), volado(1.4, 6.0, 3.2, 0.6, 0.6, (0.3, 0.12, 0.45)), Tejas(1.3, 6.1, 4.3, 0.6, 0.35, TERRACOTA), Pu(5.6, 8.8, 2.7, arcos), V(1.8, 3.2, 4.8, 6.2, marco=0, hoja=blanca_v, reja=True), V(6.4, 8.0, 4.6, 6.2, marco=0, hoja=blanca_v, reja=True)], marco=BLANCA, g=0.12),
    "CremaVentanaForja": casa("CremaVentanaForja", 6.0, (0.8, 0.64, 0.42), [V(0.5, 2.5, 0.9, 2.7, marco=0, hoja=blanca_v, reja=True), Pu(3.3, 4.4, 2.5, arcos), Laja(0.1, 2.9, 4.4, 5.5, (0.8, 0.66, 0.52), 4), M(0, 5.0, 3.7, 4.0, 0.3, (0.75, 0.6, 0.42))], marco=0, manchas=((2.9, 3.2, 0.4),)),
    "LimaPortonBlanco": casa("LimaPortonBlanco", 6.8, LIMA, [V(0.6, 3.4, 1.0, 2.6, marco=BLANCA, hoja=blanca_v), Pu(3.7, 4.2, 2.5, blanca_p), Pu(4.6, 7.8, 2.8, blanca_l), Tejas(1.0, 3.6, 3.0, 0.5, 0.3, TERRACOTA), volado(0, 8.5, 3.3, 1.0, 0.7, (0.7, 0.7, 0.46)), V(3.6, 5.8, 4.5, 5.8, marco=0, hoja=blanca_v)], marco=0, g=0.12),
    "GrisPersiana": casa("GrisPersiana", 6.8, (0.62, 0.6, 0.62), [Pu(0.4, 1.6, 2.7, de_reja((0.3, 0.16, 0.12))), Pu(2.4, 4.8, 2.7, corre((0.36, 0.28, 0.25))), V(2.6, 4.2, 4.2, 5.6, marco=0, hoja=aluminio)], marco=0, medidores=((2.0, 1.7),)),
    "AdobeLarga": casa("AdobeLarga", 4.8, (0.66, 0.56, 0.46), [Ladrillo(0.6, 3.2, 2.2, 4.2, (0.6, 0.34, 0.24)), Pu(3.6, 4.6, 2.5, parda)], marco=0, reg="concreto", cornisa_=0.15, c_cornisa=(0.34, 0.26, 0.2), manchas=((1.6, 1.4, 0.7), (4.6, 3.6, 0.5))),
    "BlancaRejasCuadros": casa("BlancaRejasCuadros", 7.0, (0.88, 0.84, 0.76), [V(0.6, 2.0, 1.1, 2.6, marco=0, hoja=aluminio, reja=True), Pu(2.8, 6.8, 2.6, blanca_l), L("88", 2.5, 2.7, 0.22, TINTA, MANO, None, 0.02), V(8.0, 10.0, 1.4, 2.5, marco=0, hoja=blanca_v, reja=True), Pu(11.4, 13.0, 2.7, parda), V(3.8, 6.0, 4.2, 5.2, marco=BLANCA, hoja=aluminio), V(7.8, 9.6, 4.2, 5.2, marco=0, hoja=blanca_v, reja=True), V(11.4, 13.0, 4.4, 5.4, marco=0, hoja=blanca_v, reja=True)], marco=0, g=0.1, medidores=((2.3, 1.5), (10.8, 1.7))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("melgar_escobedo").construir(RECETAS)
