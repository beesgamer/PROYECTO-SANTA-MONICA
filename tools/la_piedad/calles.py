"""Calles vestidas una a una: planta de los negocios, recorte de la manzana y despiece del suelo.

Lo usa preparar_mapa.py. Cada calle añade una entrada a CALLES y su archivo datos/calle_<nombre>.json,
que después leen tools/build_calle_<nombre>.py (Blender) y tools/place_calle.gd (Godot).
Plano del mapa: (x, n) con n = norte. En cada frente: u = a lo largo de la fachada (izquierda a
derecha de quien la mira) y d = hacia dentro del predio.
"""
import json
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union


class Frente:
    """Línea de fachada recta de a hasta b."""

    def __init__(self, a, b):
        self.a, self.b = np.array(a, float), np.array(b, float)
        self.largo = float(np.hypot(*(self.b - self.a)))
        self.t = (self.b - self.a) / self.largo
        self.dentro = np.array([-self.t[1], self.t[0]])

    def p(self, u, d=0.0):
        return tuple(self.a + self.t * u + self.dentro * d)

    def planta(self, uds):
        return Polygon([self.p(*q) for q in uds])

    def uw(self, p):
        """(u, w) de un punto del mapa; w = metros hacia la calle."""
        v = np.asarray(p, float) - self.a
        return float(v @ self.t), float(-(v @ self.dentro))

    def ud(self, p):
        """(u, d) de un punto del mapa; d = metros hacia dentro."""
        u, w = self.uw(p)
        return u, -w


# ---------------------------------------------------------------- plaza_1: calle Melchor Ocampo
# Del portal sur a la fuente, junto al costado del Santuario. Frente A, quiebro y frente B.
A = Frente((-199.8, -23.8), (-217.39, -62.27))
B = Frente((-214.86, -63.43), (-219.5, -76.0))
FONDO_A, FONDO_B = 7.0, 8.0


def _rect(u0, u1, d):
    return [(u0, 0), (u1, 0), (u1, d), (u0, d)]


# Orden y anchos según refs/plaza_1. (nombre, frente, planta en (u, d)); el origen es (u0, 0).
NEGOCIOS = [
    ("Esquina", A, [(0, 0), (2.4, 0), (2.4, 7), (-4.1, 7), (-4.3, 4.85)]),
    ("Fonda", A, _rect(2.4, 9.0, FONDO_A)),
    ("MuroEncalado", A, _rect(9.0, 12.2, FONDO_A)),
    ("Colonizarte", A, _rect(12.2, 17.4, FONDO_A)),
    ("Fragola", A, _rect(17.4, 27.6, FONDO_A)),
    ("ElRegalo", A, _rect(27.6, 31.2, FONDO_A)),
    ("ToldoVerde", A, _rect(31.2, 36.0, FONDO_A)),
    ("Paleteria", A, _rect(36.0, A.largo, FONDO_A)),
    ("Cortina", B, [(0, 0), (3.5, 0), (3.5, FONDO_B), (0.6, FONDO_B)]),
    ("Dulceria", B, _rect(3.5, 8.3, FONDO_B)),
    ("OFY", B, [(8.3, 0), (B.largo, 0), (17.04, 3.58), (17.67, 8), (8.3, 8)]),
]
PREDIOS = unary_union([f.planta(q).buffer(0.01, join_style="mitre") for _, f, q in NEGOCIOS]).buffer(0.05, join_style="mitre").buffer(-0.05, join_style="mitre")
FUENTE = np.array((-227.6, -71.8))
# Arreglos en (u, w) del frente A.
JARDINERAS = [("gordo", 15.6, 3.3, 1.5, 1.5), ("tabachin", 25.0, 3.3, 2.7, 1.7), ("laurel", 30.6, 3.3, 3.2, 2.0), ("laurel", 36.4, 3.3, 1.7, 1.7)]
BOTES = [(10.2, 3.0), (39.6, 3.2)]
GABINETE = (27.5, 3.3)
TELEFONO_B = (8.9, 2.35)
CALLE = Polygon([A.p(0), A.p(0, -11), (-236.6, -74.2), (-235.0, -78.0), (-218.4, -84.0), B.p(17.04, 3.58), B.p(B.largo), B.p(0), A.p(A.largo)])


# ---------------------------------------------------------------- calles de fachadas (sin suelo propio)
# Una entrada por calle: {manzana: (frente, [(nombre, planta en (u, d))])}. Los lados van en el orden de la
# planta, empezando por el de la calle. El suelo es el de la zona: aquí solo se pintan las guarniciones.
CALLES_FACHADAS = {}

# hidalgo: Av. Hidalgo, de la plaza a Riva Palacio. Anchos medidos en Street View (refs/calles/01_hidalgo) y
# encogidos en las esquinas, porque la manzana del mapa es más corta que la real.
HA = Frente((-95.8, -56.1), (-57.8, -101.1))
HB = Frente((-64.7, -109.4), (-96.8, -71.5))
CALLES_FACHADAS["hidalgo"] = {
    "Block_Centro_11": (HA, [
        ("FarmaciaPlaza", [(0, 0), (9, 0), (9, 8.03), (-5.79, 8.03), (-4.71, 3.72)]),
        ("CasaDelSiglo", _rect(9, 21.6, 9)),
        ("CanteraFarmacia", _rect(21.6, 30.6, 9)),
        ("CanteraLibreria", _rect(30.6, 40.2, 9)),
        ("CanteraHelados", _rect(40.2, 50, 9)),
        ("FarmaciaTapatia", [(50, 0), (HA.largo, 0), (63.2, 2.6), (63.75, 11), (50, 11)])]),
    "Block_Centro_14": (HB, [
        ("EsquinaCristal", [(0, 0), (5, 0), (5, 8), (-5.35, 8), (-4.98, 4.48)]),
        ("OpticaMedica", _rect(5, 10, 8)),
        ("LocalGris", _rect(10, 13.6, 8)),
        ("LocalRosa", _rect(13.6, 17, 8)),
        ("ArticulosReligiosos", _rect(17, 23, 8)),
        ("TorreAmarilla", _rect(23, 27, 8)),
        ("CasonaDelBanco", [(27, 0), (HB.largo, 0), (53.5, 4.2), (50.9, 12), (27, 12)])]),
}

# mariano_silva: Mariano Silva y Aceves, de la plaza a Benito Juárez (refs/calles/02_mariano_silva), a escala 1:1.
MSA = Frente((-104.0, -72.4), (-128.8, -125.0))  # acera oriente; u = 0 en la plaza
MSB = Frente((-136.5, -119.2), (-111.3, -65.8))  # acera poniente; u = 0 en Juárez
CALLES_FACHADAS["mariano_silva"] = {
    "Block_Centro_14": (MSA, [
        ("CasonaCostado", [(6.55, 0), (19, 0), (19, 9), (10.65, 9)]),  # continúa CasonaDelBanco, de la calle hidalgo
        ("EdificioBlancoMuro", _rect(19, 32, 9)),
        ("EdificioBlancoVitrina", _rect(32, 45, 9)),
        ("RestauranteVerde", [(45, 0), (58.1, 0), (63.0, 4.25), (63.6, 9), (45, 9)])]),
    "Block_Centro_10": (MSB, [
        ("CasonaDePiedra", [(0, 0), (10.8, 0), (10.8, 9), (-4.7, 9), (-4.95, 5.29), (-2.72, 0.78)]),
        ("CasaNaranja", _rect(10.8, 15.1, 9)),
        ("CasaRoja", _rect(15.1, 24, 9)),
        ("Financiera", _rect(24, 36.7, 9)),
        ("LocalOcre", _rect(36.7, 40.7, 9)),
        ("LocalMarquesina", _rect(40.7, 50, 9)),
        ("MuroDelPortal", [(50, 0), (55.3, 0), (59.95, 4.65), (50, 4.65)])]),  # su ochava termina en el portal sur
}

# pedro_chavolla: Pedro Chavolla, de la plaza a Guillermo Prieto (refs/calles/03_pedro_chavolla), casi a escala 1:1.
# La acera noroeste se quiebra 4°: dos tramos de la misma manzana ("Manzana/2").
PCA = Frente((-98.7, -37.0), (-61.7, -4.6))  # acera noroeste; u = 0 junto al portal
PCB = Frente((-61.7, -4.6), (-29.8, 19.5))  # sigue hasta Guillermo Prieto
PCC = Frente((-62.8, -19.6), (-93.4, -46.5))  # acera sureste; u = 0 en Nicolás Bravo
CALLES_FACHADAS["pedro_chavolla"] = {
    "Block_Centro_05": (PCA, [
        ("CasonaRojaPortal", [(3.3, 0), (14.6, 0), (14.6, 4.05), (-0.9, 4.05)]),  # su ochava termina en el portal
        ("CasonaRojaReja", _rect(14.6, 25, 9)),
        ("CasonaRojaCaja", _rect(25, 35.4, 9)),
        ("CasonaRojaFonda", _rect(35.4, 43.3, 9)),
        ("CasonaRojaInfantil", [(43.3, 0), (49.18, 0), (49.82, 8.97), (43.3, 8.97)])]),
    "Block_Centro_05/2": (PCB, [
        ("Lenceria", _rect(0, 3.9, 9)),
        ("CasaNacar", _rect(3.9, 12.25, 9)),
        ("CasaPorton", _rect(12.25, 21.4, 9)),
        ("CasaVerdePatio", [(21.4, 2.2), (29.9, 2.2), (29.9, 9), (21.4, 9)]),
        ("CasaVerdeMuro", _rect(29.9, 35.4, 9)),
        ("CasaRosada", [(35.4, 0), (41.5, 0), (44.6, 3.15), (44.95, 9), (35.4, 9)])]),
    "Block_Centro_11": (PCC, [
        ("BancoAlborada", [(0, 0), (12, 0), (12, 9), (-4.7, 9), (-4.95, 5.4), (-2.74, 0.9)]),
        ("TiendaZaguan", _rect(12, 20.6, 9)),
        ("TiendaVitrinas", _rect(20.6, 30.4, 9)),
        ("FarmaciaCostado", [(30.4, 0), (40.74, 0), (40.91, 8.9), (30.4, 8.9)])]),  # sigue a FarmaciaPlaza, de hidalgo
}

# presidencia: Palacio Municipal, dos alas con portal (refs/calles/04_presidencia). Las plantas son los locales del
# fondo; el corredor, las gradas y la planta alta los pone cada edificio.
PMS = Frente((-278.7, 51.2), (-222.7, 28.6))  # ala sur, frente al teatro; u = 0 en 25 de Julio
PME = Frente((-222.7, 28.6), (-197.2, 52.9))  # ala oriente, frente a la fuente
CALLES_FACHADAS["presidencia"] = {
    "Block_Centro_Presidencia": (PMS, [
        ("PalacioPoniente", [(0, 4), (15.5, 4), (15.5, 8.4), (0, 8.4)]),
        ("PalacioAntiguo", [(15.5, 4), (31, 4), (31, 8.4), (15.5, 8.4)]),
        ("PalacioSur", [(31, 4), (45.7, 4), (45.7, 11.4), (31, 11.4)]),
        ("PalacioEsquina", [(45.7, 4), (57.8, 4), (53, 11.4), (45.7, 11.4)])]),
    "Block_Centro_Presidencia/2": (PME, [
        ("PalacioReloj", [(2.54, 4), (13.4, 4), (13.4, 11.4), (7.3, 11.4)]),
        ("PalacioOriente", [(13.4, 4), (PME.largo, 4), (PME.largo, 10.1), (13.4, 10.1)])]),
}
# aquiles_serdan: andador comercial de la plaza a la Plazuela Cabadas (refs/calles/05_aquiles_serdan).
ASW = Frente((-198.3, 56.9), (-257.1, 130.6))  # acera poniente; u = 0 en la plaza
ASE = Frente((-256, 141.9), (-185, 53.2))  # acera oriente; u = 0 en la plazuela
ASN = Frente((-262.4, 137.3), (-256, 141.9))  # quiebro de la plazuela
CALLES_FACHADAS["aquiles_serdan"] = {
    "Block_Centro_04": (ASW, [
        ("AnexoNaranja", [(0, 0), (6.3, 0), (6.3, 2.2), (-3.6, 1.6), (-2.63, 1.36)]),  # delante de la punta del palacio
        ("Merceria", [(6.3, 0), (18.6, 0), (18.6, 9), (7.6, 9)]),
        ("CasaOctogono", _rect(18.6, 31.5, 9)),
        ("CasaZocalo", _rect(31.5, 45.3, 9)),
        ("ZapatosMarquesina", _rect(45.3, 50.6, 9)),
        ("Celulares", _rect(50.6, 56.4, 9)),
        ("RopaRosticeria", _rect(56.4, 62.3, 9)),
        ("PapeleriaOficina", _rect(62.3, 71.3, 9)),
        ("BazarSombrillas", _rect(71.3, 78.8, 9)),
        ("ModasVertice", _rect(78.8, 87.5, 9)),
        ("EsquinaBandas", [(87.5, 0), (94.27, 0.06), (97.6, 1.4), (99.2, 4.6), (98.4, 7.8), (97.2, 9.2), (87.5, 9.2)])]),
    "Block_Centro_03": (ASE, [
        ("FarmaciaSalud", _rect(0, 5.2, 9)),
        ("AbarrotesVerde", _rect(5.2, 13.7, 9)),
        ("CasaGuinda", _rect(13.7, 18.9, 9)),
        ("CasaBalcones", _rect(18.9, 32.3, 9)),
        ("Taqueria", _rect(32.3, 42.2, 9)),
        ("HermanosLona", _rect(42.2, 51.7, 9)),
        ("PiedraToldos", _rect(51.7, 62.5, 9)),
        ("PiedraPuertasVerdes", _rect(62.5, 80.5, 9)),
        ("PortalGarcia", [(80.5, 3.2), (98, 3.2), (98, 9.5), (80.5, 9.5)]),
        ("EdificioRosa", [(98, 3.2), (106.8, 3.2), (106.8, 9.5), (98, 9.5)]),
        ("PortalBalaustrada", [(106.8, 3.2), (115.4, 3.2), (115.4, 9.5), (106.8, 9.5)])]),
    "Block_Centro_03/2": (ASN, [
        ("ZapateriaEsquina", [(0, 0), (7.9, 0), (7.9, 8), (-2.4, 8), (-2.88, 6.76), (-3.25, 4.33), (-2.22, 1.65)])]),
}
# morelos: andador comercial de la plaza al boulevard (refs/calles/06_morelos).
MON = Frente((-177.8, 52.5), (-105.7, 114.2))  # acera norte; u = 0 en la plaza, tras PortalBalaustrada
MOS = Frente((-101.2, 107.5), (-173.6, 45.3))  # acera sur; u = 0 en Guillermo Prieto
CALLES_FACHADAS["morelos"] = {
    "Block_Centro_03": (MON, [
        ("AntojitosRedondo", _rect(4.45, 11.2, 9)),
        ("MuroGrafiti", _rect(11.2, 14.6, 9)),
        ("CasaOcre", _rect(14.6, 18.8, 9)),
        ("ModaMelodia", _rect(18.8, 23.3, 9)),
        ("FarmaciaLaja", _rect(23.3, 30.4, 9)),
        ("CasaArena", _rect(30.4, 36.4, 9)),
        ("CasaVerdeMenta", _rect(36.4, 42.2, 9)),
        ("CafeContorno", _rect(42.2, 45.8, 9)),
        ("PrestamosCelosia", _rect(45.8, 50.4, 9)),
        ("AbarrotesExpres", _rect(50.4, 62.4, 9)),
        ("CasaBarandal", _rect(62.4, 68.7, 9)),
        ("RopaRosa", _rect(68.7, 74.4, 9)),
        ("CasonaTelas", _rect(74.4, 92.6, 9)),
        ("EsquinaSillar", [(92.6, 0), (94.9, 0), (97.63, 0.82), (99.0, 2.16), (99.64, 3.45), (99.86, 5.35), (99.0, 9), (92.6, 9)])]),
    "Block_Centro_05/3": (MOS, [
        ("EsquinaPrieto", [(0.03, 0), (3.2, 0), (3.2, 8), (-4.96, 8), (-4.96, 5.12), (-4.42, 2.71), (-3.18, 1.16), (-1.45, 0.21)]),
        ("BazarMochilas", _rect(3.2, 7.2, 8)),
        ("CasaTurquesa", _rect(7.2, 11, 8)),
        ("PortadaGuinda", _rect(11, 15.3, 8)),
        ("CasaCanario", _rect(15.3, 20, 8)),
        ("ModaCantera", _rect(20, 31, 8)),
        ("CelularesCantera", _rect(31, 37.8, 8)),
        ("CasonaGuinda", _rect(37.8, 43.8, 8)),
        ("BolsasTejadillo", _rect(43.8, 50.8, 8)),
        ("ZapateriaCantera", _rect(50.8, 59.4, 8)),
        ("CasaReja", _rect(59.4, 63.4, 8)),
        ("JugueteriaToldo", _rect(63.4, 73.4, 8)),
        ("LentesEncalada", _rect(73.4, 82.8, 8)),
        ("CasaLlave", [(82.8, 0), (91.2, 0), (94.9, 3.72), (94.9, 8), (82.8, 8)])]),
}
# 25_de_julio: de la Plazuela Cabadas al jardín, y costado poniente de la plaza (refs/calles/07_25_de_julio).
JE = Frente((-266.4, 114.2), (-278, 55.3))  # acera oriente; u = 0 al norte
JB = Frente((-288.3, 57.7), (-277, 115))  # acera poniente; u = 0 en Mariano Jiménez
JO = Frente((-296.3, -21.7), (-291.2, 38.3))  # casonas frente al jardín; u = 0 en Madero
JEN = Frente(JE.p(-6.2, -1.0), JE.p(0, 0.04))  # quiebro del extremo norte


JBE = Frente(JB.p(58.4, 0), JB.p(70.17, 2))  # vuelta hacia la plazuela


def _pasa(de, a, puntos):
    """Puntos (u, d) de un frente, escritos en otro."""
    return [(float(u), float(-w)) for u, w in (a.uw(de.p(*p)) for p in puntos)]


CALLES_FACHADAS["25_de_julio"] = {
    "Block_Centro_04/3": (JEN, [("JoyeriaQuiebro", _pasa(JE, JEN, [(-6.2, -1.0), (0, 0.04), (0, 8), (-6.2, 5.1)]))]),
    "Block_Centro_04/2": (JE, [
        ("JoyeriaCarmen", _rect(0, 6.3, 8)),
        ("CasaCambio", _rect(6.3, 19.8, 8)),
        ("NaturistaOptica", _rect(19.8, 28.2, 8)),
        ("JoyeriaPozo", _rect(28.2, 38.8, 8)),
        ("PuertaForja", _rect(38.8, 43.2, 8)),
        ("PalacioCostado", [(43.2, 0), (55.6, 0), (57.1, 8), (43.2, 8)])]),
    "Block_Centro_02": (JB, [
        ("JoyeriaVerde", [(0, 0), (4.5, 0), (4.5, 9), (-4.7, 9), (-4.84, 3.62), (-3.24, 1.17), (-1.5, 0.23)]),
        ("CasaAbogado", _rect(4.5, 12, 9)),
        ("AgenciaViajes", _rect(12, 17.5, 9)),
        ("ZapateriaCrema", _rect(17.5, 29.3, 9)),
        ("BalconJoyas", _rect(29.3, 37.8, 9)),
        ("BalconOptica", _rect(37.8, 47, 9)),
        ("BalconJugos", _rect(47, 58.4, 9))]),
    "Block_Centro_02/2": (JBE, [("EsquinaCasual", _pasa(JB, JBE, [(58.4, 0), (70.17, 2), (72.67, 3.61), (76.4, 8.1), (72, 11.5), (58.4, 9)]))]),
    "Block_Centro_07": (JO, [
        ("CasonaPilastras", [(0, 0), (20.5, 0), (20.5, 9), (-4.9, 9), (-5.01, 5.41), (-4.61, 3.05), (-3.16, 1.15), (-1.92, 0.41)]),
        ("CasonaCantera", _rect(20.5, 34.4, 9)),
        ("CasaLaja", _rect(34.4, 50.5, 9)),
        ("EsquinaFarmacias", [(50.5, 0), (60.17, 0), (62.01, 0.53), (63.18, 1.37), (64.06, 2.51), (64.66, 4.33), (65.1, 9), (50.5, 9)])]),
}
# benito_juarez: detrás del Santuario, de Madero a Mariano Silva (refs/calles/08_benito_juarez).
BJN = Frente((-217.4, -80.7), (-143.4, -121.5))  # acera norte; u = 0 en Melchor Ocampo
BJS = Frente((-148.6, -130.7), (-217.9, -92.5))  # acera sur; u = 0 en Mariano Silva
BJO = Frente((-236.4, -82), (-287.4, -53.3))  # acera sur, tras el Santuario; u = 0 en Melchor Ocampo
CALLES_FACHADAS["benito_juarez"] = {
    "Block_Centro_10/3": (BJN, [
        ("EsteticaPan", _rect(4.5, 14.3, 9)),
        ("CasaRojaToldo", _rect(14.3, 22, 9)),
        ("OpticaBalcon", _rect(22, 31.6, 9)),
        ("CasaPiedraRejas", _rect(31.6, 42.5, 9)),
        ("BoutiquePiedra", _rect(42.5, 52, 9)),
        ("NotariaPiedra", _rect(52, 63.5, 9)),
        ("MuroPiedraPorton", [(63.5, 0), (80.7, 0), (80.1, 9), (63.5, 9)])]),
    "Block_Centro_13": (BJS, [
        ("CasaAbandonada", [(0, 0), (5.2, 0), (5.2, 9), (-4.7, 9), (-5.04, 5.33), (-4.62, 2.98), (-2.78, 0.81)]),
        ("Ferretero", _rect(5.2, 12.7, 9)),
        ("ImagenSalon", _rect(12.7, 19, 9)),
        ("MuebleriaAguila", _rect(19, 36.5, 9)),
        ("CasonaCuarteada", _rect(36.5, 48.2, 9)),
        ("LadrilloBufete", _rect(48.2, 60, 9)),
        ("Caramelos", [(60, 0), (79.13, 0.02), (81.07, 0.42), (82.7, 1.53), (83.78, 3.19), (84.11, 4.64), (83.87, 6.6), (82.8, 9), (60, 9)])]),
    "Block_Centro_12": (BJO, [
        ("EsquinaCultura", [(0.06, 0), (2.4, 0), (2.4, 9), (-7.2, 9), (-4.47, 2.9), (-3.71, 1.7), (-2.22, 0.54)]),
        ("CasaPiedraJardin", _rect(2.4, 10.2, 9)),
        ("EdificioPersianas", _rect(10.2, 19, 9)),
        ("PapeleriaMetal", _rect(19, 23.8, 9)),
        ("Dentalia", _rect(23.8, 30, 9)),
        ("EdificioPuente", _rect(30, 39.4, 9)),
        ("CasonaAmarilla", _rect(39.4, 51.4, 9)),
        ("FarmaciaPepe", [(51.4, 0), (58.55, 0.03), (60.92, 1.55), (62.1, 4.12), (61.8, 9), (51.4, 9)])]),
}
# melchor_ocampo_sur: al sur de Juárez, hasta el límite del mapa (refs/calles/09_melchor_ocampo_sur).
MOE = Frente((-225.2, -96), (-230.2, -155.7))  # acera oriente; u = 0 en Juárez
MOW = Frente((-239.2, -149.8), (-234.7, -83.6))  # acera poniente; u = 0 en el límite sur
MOC = Frente(tuple(MOW.p(46.4, 0)), tuple(MOW.p(56.55, -0.8)))  # el frente sale hasta la línea de EsquinaCultura
_esq = _pasa(BJS, MOE, [(82.8, 9.03), (74, 9.03)])  # trasera de Caramelos
CALLES_FACHADAS["melchor_ocampo_sur"] = {
    "Block_Centro_13/2": (MOE, [
        ("CafeConsultorio", [(_esq[0][0] + 0.02, 0.0), (20.8, 0), (20.8, 9), (_esq[1][0], _esq[1][1])]),
        ("CasaAlmagre", _rect(20.8, 32.4, 9)),
        ("CasaPiedraRoja", _rect(32.4, 44.4, 9)),
        ("MueblesModerna", _rect(44.4, 59.5, 9))]),
    "Block_Centro_12/2": (MOW, [
        ("Estacionamiento", _rect(0.3, 16.3, 7)),
        ("ObraGris", _rect(16.3, 25.2, 8)),
        ("CasaLuz", _rect(25.2, 32.8, 8)),
        ("BoutiqueCanal", _rect(32.8, 46.4, 8))]),
    "Block_Centro_12/3": (MOC, [("ConsultorioAzul", [(0.02, 0), (MOC.largo - 0.02, 0), (MOC.largo + 3.2, 7.4), (0.6, 7.4)])]),
}
# riva_palacio: de Hidalgo a Nicolás Bravo (refs/calles/10_riva_palacio); al oriente ya es la zona 2.
RPN = Frente((-50.8, -101.7), (-20, -75.5))  # acera norte; u = 0 en Hidalgo
RPS = Frente((-14.2, -83), (-45.4, -109.5))  # acera sur; u = 0 en Nicolás Bravo
NBO = Frente((-19.2, -68.7), (-55.5, -20.4))  # Nicolás Bravo, acera poniente; u = 0 en Riva Palacio
NBE = Frente((10, -106.5), (-8.1, -83.4))  # Nicolás Bravo, acera oriente; termina en Riva Palacio
HDE = Frente((-46, -115.7), (27.6, -210.8))  # Hidalgo al sur de Riva Palacio, acera oriente
CALLES_FACHADAS["riva_palacio"] = {
    "Block_Centro_11/2": (RPN, [
        ("CineMuro", _rect(6.1, 23.0, 9)),
        ("CineEsquina", [(23.0, 0), (40.44, -0.06), (43.28, 0.83), (44.67, 2.27), (45.44, 4.64), *_pasa(NBO, RPN, [(8, 0)]), (23.0, 9)])]),
    "Block_Centro_17": (RPS, [
        ("CiberEsquina", [(0.05, 0.01), (6.9, 0), (6.9, 9), *_pasa(NBE, RPS, [(NBE.largo - 6, 0)]), (-4.39, 4.19), (-3.06, 1.52), (-1.41, 0.39)]),
        ("CasaQuince", _rect(6.9, 17.6, 9)),
        ("CasaGuardapolvo", _rect(17.6, 27.0, 9)),
        ("CasaPuertaTurquesa", [(27.0, 0), (40.93, 0.02), (42.75, 0.56), (44.53, 2.11), (45.4, 4.3), *_pasa(HDE, RPS, [(3, 0)]), (27.0, 9)])]),
}
# hidalgo_2: Hidalgo al sur de Riva Palacio, hasta el límite del mapa (refs/calles/11_hidalgo_2).
HDW = Frente((13.1, -209.4), (-53.2, -123.8))  # acera poniente; u = 0 en Zaragoza
HDU = Frente((27.6, -210.8), (31.7, -218.8))  # chaflán oriente de Zaragoza
HZ = Frente((38.5, -220.5), (72.9, -195.5))  # Zaragoza, acera norte
HSE = Frente((43.6, -243.6), (72.9, -278.7))  # al sur de Zaragoza, acera oriente
HSC = Frente((39.6, -235), (43.6, -243.6))  # su esquina
HSN = Frente((77.6, -203.9), (40.9, -230.5))  # Zaragoza, acera sur; termina en Hidalgo
HSW = Frente((63.7, -284.2), (34.1, -248.8))  # al sur de Zaragoza, acera poniente
HST = Frente((34.1, -248.8), (31.3, -243.1))  # su esquina
HVP = Frente((24.5, -242.4), (-33.1, -285.7))  # 20 de Noviembre, acera sur; u = 0 en Hidalgo
HMS = Frente((-59.7, -122.5), (-86.8, -151.2))  # Mariano Silva, acera sur; u = 0 en Hidalgo
CALLES_FACHADAS["hidalgo_2"] = {
    "Block_Centro_17/2": (HDE, [
        ("InstitutoArce", _rect(3.02, 10.2, 9)),
        ("PorticosCantera", _rect(10.2, 23.0, 9)),
        ("ColegioLerma", _rect(23.0, 44.2, 9)),
        ("MuroPiedraFaroles", _rect(44.2, 62.2, 9)),
        ("CasaTe", _rect(62.2, 77.4, 9)),
        ("PapeleriaLeon", _rect(77.4, 84.6, 9)),
        ("CasaOcre", _rect(84.6, 96.2, 9)),
        ("CasaBlancaPalma", _rect(96.2, 108.2, 9)),
        ("Unicen", _rect(108.2, 120.2, 9))]),
    "Block_Centro_17/3": (HDU, [("UnicenEsquina", [(0.05, 0), (HDU.largo, 0), HDU.ud((33, -220.2)), HDU.ud((35.7, -221.1)), *_pasa(HZ, HDU, [(0, 0), (20, 0)]), *_pasa(HDE, HDU, [(120.25, 14)])])]),
    "Block_Centro_16": (HDW, [
        ("RojaCantera", [(0, 0), (8.6, 0), (8.6, 14.02), (8.12, 13.82), (-1.93, 9.61), (-3.55, 8.52), (-4.63, 6.9), (-5.0, 4.99), (-4.62, 3.08), (-3.53, 1.46), (-1.91, 0.38)]),
        ("FarmaciaAltos", _rect(8.6, 15.4, 8)),
        ("CasonaArcosPiedra", _rect(15.4, 28.0, 9)),
        ("LocalMorado", _rect(28.0, 34.0, 9)),
        ("CasonaAmarillaLarga", _rect(34.0, 52.0, 9)),
        ("Bodeguero", _rect(52.0, 68.3, 9)),
        ("NaranjaTodito", _rect(68.3, 77.8, 9)),
        ("Contadores", _rect(77.8, 85.2, 9)),
        ("ElectronicaMar", _rect(85.2, 92.0, 9)),
        ("EstrechaAmarilla", _rect(92.0, 95.4, 9)),
        ("BlancosConcha", _rect(95.4, 102.8, 9)),
        ("BancoEsquina", [(102.8, 0), (108.3, -0.02), (110.18, 0.35), (111.78, 1.39), (112.66, 2.52), (113.26, 4.34), *_pasa(HMS, HDW, [(6, 0)]), (102.8, 9)])]),
    "Block_Centro_19": (HSE, [
        ("PapeleriaGranito", _rect(0.05, 9.2, 9)),
        ("CasaVerdeBalcon", _rect(9.2, 15.6, 9)),
        ("EscuelaJosefa", _rect(15.6, 26.2, 9)),
        ("CasaVieja", _rect(26.2, 31.0, 9)),
        ("EdificioBalcones", _rect(31.0, 38.8, 9)),
        ("CasaBalaustrada", _rect(38.8, 45.6, 9))]),
    "Block_Centro_19/2": (HSC, [("RestauranteRayas", [(0.02, 0), (HSC.largo - 0.02, 0), *_pasa(HSE, HSC, [(0, 8)]), *_pasa(HSN, HSC, [(HSN.largo - 7, 0), (HSN.largo, 0)]), HSC.ud((39.7, -232.6))])]),
    "Block_Centro_20": (HSW, [
        ("CasaNaranja", _rect(0.05, 5.6, 8)),
        ("CajaPopular", _rect(5.6, 20.6, 8)),
        ("SalmonEscuela", _rect(20.6, 33.4, 8)),
        ("TacosBlanca", _rect(33.4, 39.2, 8)),
        ("FruteriaPiedra", _rect(39.2, 46.1, 8))]),
    "Block_Centro_20/2": (HST, [("TacosPiedra", [(0.02, 0), (HST.largo, 0), *[HST.ud(p) for p in ((29.7, -241.9), (27.3, -241.4), (24.5, -242.4))], *_pasa(HVP, HST, [(5, 0)]), *_pasa(HSW, HST, [(46.12, 8)])])]),
}
# nicolas_bravo: acera poniente, de Pedro Chavolla al límite sur (refs/calles/12_nicolas_bravo); la oriente es la zona 2.
NBS = Frente((72.9, -189.4), (10, -106.5))  # u = 0 en Zaragoza
NBV = Frente((118.4, -251.4), (84.6, -205))  # al sur de Zaragoza; u = 0 en el límite del mapa
CALLES_FACHADAS["nicolas_bravo"] = {
    "Block_Centro_11/3": (NBO, [
        ("MuroRojoGrafiti", _rect(8.02, 23.4, 9)),
        ("CocheraRoja", _rect(23.4, 34.8, 9)),
        ("CasaBalconBlanca", _rect(34.8, 43.4, 9)),
        ("VoladoRojo", _rect(43.4, 56.7, 9))]),
    "Block_Centro_17/4": (NBE, [
        ("CasaRosaVentanas", _rect(0.1, 5.2, 8)),
        ("CocheraTejas", _rect(5.2, 14.4, 8)),
        ("PortonBlanco", _rect(14.4, 17.6, 8)),
        ("CasaGrisPiedra", _rect(17.6, 23.3, 8))]),
    "Block_Centro_17/5": (NBS, [
        ("EsquinaBeige", [(0, 0.02), (17.4, 0), (17.4, 9), *_pasa(HZ, NBS, [(31, 9), (31, 0), (HZ.largo, 0)]), NBS.ud((73.8, -193.7)), NBS.ud((73.9, -192.2))]),
        ("BardaGris", _rect(17.4, 33.8, 9)),
        ("LadrilloTres", _rect(33.8, 48.0, 9)),
        ("CasaTablas", _rect(48.0, 52.7, 9)),
        ("CasaBlancaLaja", _rect(52.7, 66.1, 9)),
        ("BardaCrema", _rect(66.1, 85.0, 9)),
        ("PuertaVerde", _rect(85.0, 89.7, 9)),
        ("MuroGrisViejo", _rect(89.7, 103.9, 9))]),
    "Block_Centro_17/6": (HZ, [("CasaOcreZaragoza", _rect(20.1, 31.0, 9))]),
    "Block_Centro_19/3": (NBV, [
        ("CasaFajasSalmon", _rect(0.05, 13.8, 9)),
        ("CocheraAmarilla", _rect(13.8, 18.6, 9)),
        ("CasaNaranjaBalcon", _rect(18.6, 25.8, 9)),
        ("CasaAzulJardin", _rect(25.8, 36.0, 9)),
        ("CasonaEncalada", _rect(36.0, 50.2, 9)),
        ("ModernaGris", [(50.2, 0), (57.4, 0.06), NBV.ud((82.7, -203.5)), NBV.ud((80.8, -203)), NBV.ud((78.9, -203.3)), *_pasa(HSN, NBV, [(0, 0), (14, 0), (14, 9)]), (50.2, 13)])]),
}
# guillermo_prieto: de Pedro Chavolla a Morelos, y el frente de B06 a Pedro Chavolla (refs/calles/13_guillermo_prieto).
GPE = Frente((-28.9, 26.6), (-94.1, 106.9))  # acera poniente; u = 0 en Pedro Chavolla
GPW = Frente((-76.2, 97.5), (-22.4, 31.3))  # acera oriente; u = 0 en Morelos
GPC = Frente((-15.8, 30.3), (20.7, 59.1))  # Pedro Chavolla; u = 0 en Guillermo Prieto
BVB = Frente((1.6, 73.9), (-70.8, 105.4))  # boulevard; termina en Morelos
CALLES_FACHADAS["guillermo_prieto"] = {
    "Block_Centro_05/4": (GPE, [
        ("CocheraConcreto", _rect(4.45, 12.0, 9)),
        ("CasaRosaPortonGris", _rect(12.0, 18.0, 9)),
        ("CantinaCabana", _rect(18.0, 23.2, 9)),
        ("BazarAzul", _rect(23.2, 31.0, 9)),
        ("EstacionamientoMalla", _rect(31.0, 52.4, 9)),
        ("VestidosOcre", _rect(52.4, 60.6, 9)),
        ("CortinasPintas", _rect(60.6, 76.0, 9)),
        ("CasaTejadilloVieja", _rect(76.0, 86.6, 9)),
        ("ElectronicaNaranja", _rect(86.6, 92.6, 9)),
        ("CortinaAmarilla", _rect(92.6, 100.2, 8))]),
    "Block_Centro_06": (GPW, [
        ("CremaVerde", [(0.02, 0), (8.0, 0), (8.0, 8), *_pasa(BVB, GPW, [(BVB.largo - 5, 0), (BVB.largo, 0)]), *[GPW.ud(p) for p in ((-72.7, 105.7), (-74.6, 105.1), (-76.2, 103.9), (-77.1, 102.2), (-77.2, 99.7))]]),
        ("FondaGris", _rect(8.0, 20.2, 8)),
        ("TiendaLuz", _rect(20.2, 28.4, 8)),
        ("PasajeTurquesa", _rect(28.4, 38.6, 8)),
        ("RestauranteRosa", _rect(38.6, 56.0, 8)),
        ("SombrerosVerde", _rect(56.0, 63.0, 8)),
        ("Esoterico", _rect(63.0, 66.6, 8)),
        ("CafeToldo", _rect(66.6, 72.4, 8)),
        ("CasaTerracota", _rect(72.4, 81.6, 8))]),
    "Block_Centro_06/2": (GPC, [
        ("EsquinaCortinaNegra", [(0.02, 0), (6.8, 0), *_pasa(GPW, GPC, [(81.6, 11), (81.6, 0), (GPW.largo, 0)]), *[GPC.ud(p) for p in ((-20.9, 30.1), (-18.6, 29.5))]]),
        ("CasaLimonAzul", _rect(6.8, 17.0, 8)),
        ("CasaPergolaVerde", _rect(17.0, 25.0, 8)),
        ("CasaCenefaAzul", _rect(25.0, 33.0, 8)),
        ("EdificioGrisPaso", _rect(33.0, 44.0, 8))]),
}
# 20_de_noviembre: de Mariano Silva a Hidalgo sur, con el tramo peatonal de Hidalgo (refs/calles/14_20_de_noviembre).
NVN = Frente((-127, -131.3), (-100.9, -148.5))  # acera norte de B14; u = 0 en Mariano Silva
NHO = Frente((-94.5, -147.7), (-64.9, -116.1))  # Hidalgo peatonal, lado de B14; u = 0 en 20 de Noviembre
NHE = Frente((-59.7, -122.5), (-86.8, -151.2))  # Hidalgo peatonal, lado de B16; termina en 20 de Noviembre
NVB = Frente((-85.5, -158.5), (-2.8, -211.4))  # acera norte de B16
NVS = Frente((-19.2, -213.6), (-100.6, -161.4))  # acera sur de B15, primer tramo
NVM = Frente((-100.6, -161.4), (-131.6, -140.9))  # segundo tramo, hasta Mariano Silva
NVC = Frente((11.5, -231.7), (-2.7, -223.7))  # cabecera de B18
NJE = Frente((-50.8, -251.4), (-18.1, -221.1))  # costado oriente de B15; termina en 20 de Noviembre
NJW = Frente((-138.6, -142.4), (-155.2, -168.4))  # costado poniente de B15
NEE = Frente((-41.4, -280.2), (12.4, -239.7))  # costado oriente de B18
NMD = Frente((-6.9, -223.8), (-57, -269.9))  # costado poniente de B18
CALLES_FACHADAS["20_de_noviembre"] = {
    "Block_Centro_14/4": (NVN, [
        ("BarberiaRebelde", _rect(4.76, 11.4, 9)),
        ("BarberiaPoste", _rect(11.4, 16.2, 9)),
        ("TrajesBano", _rect(16.2, 20.5, 9)),
        ("CasaVinoPilastras", [(20.5, 0), (31.21, 0), (33.16, 0.39), (34.44, 1.17), (35.67, 2.73), *_pasa(NHO, NVN, [(0, 0), (8, 0), (8, 8)]), (20.5, 9)])]),
    "Block_Centro_14/5": (NHO, [
        ("CasaCafeFarol", _rect(8.0, 17.0, 8)),
        ("CasaNaranjaBalcon", _rect(17.0, 28.0, 8)),
        ("LocalesPeatonal", _rect(28.0, 39.7, 8))]),
    "Block_Centro_16/2": (NVB, [
        ("AcademiaCurva", [(0, 0), (20.0, 0), (20.0, 10), *_pasa(NHE, NVB, [(30.5, 8), (30.5, 0), (39.48, 0)]), (-4.94, 3.99), (-4.19, 2.2), (-1.95, 0.39)]),
        ("ImpresosTaller", _rect(20.0, 32.4, 9)),
        ("BodegaSurtida", _rect(32.4, 54.5, 9)),
        ("RuinaAmarilla", _rect(54.5, 73.9, 9)),
        ("GarajeBlanco", _rect(73.9, 83.9, 9)),
        ("CasaPortonGris", _rect(83.9, 88.0, 8.4)),
        ("ComputoToldo", [(88.0, 0), (97.62, 0), (99.5, 5.45), (93.0, 6.8), (88.0, 8.5)])]),
    "Block_Centro_16/3": (NHE, [
        ("AnexoBanco", _rect(6.05, 18.0, 7)),
        ("AcademiaCostado", _rect(18.0, 30.5, 7))]),
    "Block_Centro_15": (NVS, [
        ("CasaJardinRosa", [(0.02, 0), (4.7, 0), (4.7, 10), *_pasa(NJE, NVS, [(NJE.largo - 6, 0)]), (-4.94, 5.72), (-4.57, 2.91), (-3.8, 1.7), (-2.31, 0.51)]),
        ("CocheraPension", _rect(4.7, 8.0, 9)),
        ("OficinaAgua", _rect(8.0, 12.4, 9)),
        ("ClinicaAltos", _rect(12.4, 21.2, 9)),
        ("ClinicaColumna", _rect(21.2, 26.7, 9)),
        ("LocalMarcoRojo", _rect(26.7, 31.0, 9)),
        ("CasaLajaBalcones", _rect(31.0, 39.6, 9)),
        ("PiedraVentanas", _rect(39.6, 52.6, 9)),
        ("CanteraPuertas", _rect(52.6, 63.0, 9)),
        ("MuroMural", _rect(63.0, 67.7, 9)),
        ("CocherasTeja", _rect(67.7, 82.5, 9)),
        ("CasonaPiedraRejas", _rect(82.5, 96.68, 9))]),
    "Block_Centro_15/2": (NVM, [
        ("CasaAzulCantera", _rect(0.03, 17.2, 9)),
        ("CoralArcos", [(17.2, 0), (37.13, 0.02), (39.06, 0.42), (40.69, 1.52), (41.77, 3.16), *_pasa(NJW, NVM, [(0, 0), (9, 0), (9, 10)]), (17.2, 10)])]),
    "Block_Centro_18": (NVC, [
        ("CremeriaPiedra", [(0.02, 0.02), (5.5, 0), (5.5, 7), *_pasa(NEE, NVC, [(NEE.largo - 6, 0)]), (-4.72, 6.56), (-4.77, 3.63), (-3.87, 1.89), (-2.78, 0.88)]),
        ("LoteLamina", _rect(5.5, 10.5, 7)),
        ("PiedraVieja", [(10.5, 0), (16.26, 0.01), (18.12, 0.56), *_pasa(NMD, NVC, [(0, 0), (6, 0), (6, 6)]), (10.5, 7)])]),
}
# 16_de_septiembre: la propia 16 de Septiembre y Manuel Doblado, paralelas (refs/calles/15_16_de_septiembre).
JMN = Frente((-154.1, -175), (-56.5, -251.1))  # Justo Mendoza, acera norte; termina en Manuel Doblado
CALLES_FACHADAS["16_de_septiembre"] = {
    "Block_Centro_15/3": (NJE, [
        ("CasaLosetaLila", [(0.02, 0), (4.0, 0), (4.0, 9), *_pasa(JMN, NJE, [(JMN.largo - 7, 0)]), (-3.97, 4.09), (-2.64, 1.43)]),
        ("CasaRejaRombos", _rect(4.0, 8.2, 9)),
        ("CasaCremaCochera", _rect(8.2, 13.4, 9)),
        ("CocheraOcre", _rect(13.4, 16.4, 9)),
        ("CasaAmarillaRejas", _rect(16.4, 22.8, 9)),
        ("MuroBlancoModerno", _rect(22.8, 30.4, 9)),
        ("CasaRosaCelosia", _rect(30.4, 37.9, 8))]),
    "Block_Centro_18/2": (NMD, [
        ("RuinaEncalada", _rect(6.0, 9.4, 6)),
        ("PensionOcre", _rect(9.4, 23.6, 7.5)),
        ("OficinaRegional", _rect(23.6, 31.0, 7.5)),
        ("CasaGrisArcos", _rect(31.0, 35.4, 7.5)),
        ("CasaAzulRey", _rect(35.4, 39.5, 7.5)),
        ("PiedraMirador", _rect(39.5, 57.0, 7.5)),
        ("CocheraConcretoAlta", [(57.0, 0), (68.04, 0.02), NMD.ud((-50.9, -273.8)), (57.0, 7.5)])]),
    "Block_Centro_18/3": (NEE, [
        ("CasaGrisObra", _rect(0.03, 6.9, 7.5)),
        ("CanteraLamas", _rect(6.9, 24.3, 7.5)),
        ("PrepaBalcones", _rect(24.3, 36.9, 7.5)),
        ("PensionCafe", _rect(36.9, 55.6, 7.5)),
        ("LoteGrafiti", _rect(55.6, 61.3, 6.5))]),
    "Block_Centro_20": (HVP, [
        ("NotariaZigzag", _rect(5.02, 20.0, 9)),
        ("CocheraMarquesina", _rect(20.0, 27.8, 9)),
        ("ColegioAzul", _rect(27.8, 36.0, 9)),
        ("CasaVerdeLima", _rect(36.0, 40.6, 9)),
        ("CasaRosaTachones", _rect(40.6, 54.8, 9)),
        ("ConsultoriaGris", _rect(54.8, 61.2, 9)),
        ("RuinaBalconRosa", [(61.2, 0), (72.0, 0.02), HVP.ud((-25.7, -290.5)), (61.2, 9)])]),
}
# justo_mendoza: Mariano Silva de 20 de Noviembre a Justo Mendoza (refs/calles/16_justo_mendoza). El callejón queda fuera de
# LimitesDelMapa: solo se viste su esquina.
JWA = Frente((-178.6, -189.7), (-167, -169.4))  # B13, tramo fuera de límites pero a la vista
JWB = Frente((-167, -169.4), (-146.8, -137.8))  # B13; termina en Benito Juárez
CALLES_FACHADAS["justo_mendoza"] = {
    "Block_Centro_15/4": (NJW, [
        ("CoralCochera", _rect(9.0, 28.5, 8)),
        ("BardaGrafiti", [(28.5, 0), (30.83, 0), (32.75, 0.35), (34.38, 1.44), (35.26, 2.62), *_pasa(JMN, NJW, [(0, 0), (18, 0), (18, 7)]), (28.5, 8)])]),
    "Block_Centro_13/3": (JWA, [
        ("ColegioCeleste", [(0.1, 0), (17.2, 0), (17.2, 8), (1.5, 8)])]),
    "Block_Centro_13/2": (JWB, [
        ("CasaBlancaCantera", [*_pasa(JWA, JWB, [(17.2, 0)]), (0, 0.03), (7.8, 0), (7.8, 8), *_pasa(JWA, JWB, [(17.2, 8)])]),
        ("MuroPortonAzul", _rect(7.8, 19.2, 8)),
        ("CasonaDeslavada", _rect(19.2, 33.8, 8))]),
}
# boulevard: frentes al Blvd. Lázaro Cárdenas y a la Plazuela Cabadas (refs/calles/17_boulevard).
BVA = Frente((16.4, 68.3), (1.6, 73.9))  # B06, junto a Pedro Chavolla; sigue en BVB
BVM = Frente((-106.5, 122.4), (-251.9, 202.2))  # B03; u = 0 en Morelos
PZA = Frente((-256.6, 201.3), (-271.6, 186.1))  # B03, costado a la plazuela
PZB = Frente((-274.2, 181.2), (-274.8, 172.2))
PZC = Frente((-274.8, 172.2), (-268.7, 141.1))  # 25 de Julio; termina en ZapateriaEsquina
PZD = Frente((-292.8, 170.6), (-286, 174.4))  # B01, cabecera
PZE = Frente((-283.3, 184.7), (-279.3, 191.7))
PZF = Frente((-279.3, 191.7), (-265.8, 205.4))  # termina en el boulevard
BVW = Frente((-267.1, 212.3), (-325.2, 253.5))  # boulevard, B01 (a la vista, casi todo fuera de límites)
MER = Frente((-301.7, 159.2), (-334.2, 201.7))  # mercado (B02), a la vista desde la plazuela
CALLES_FACHADAS["boulevard"] = {
    "Block_Centro_06/3": (BVA, [
        ("JugosNaranja", [(0, 0), (9, 0), (9, 3), *_pasa(GPC, BVA, [(44, 8.05), (44, 0), (46.5, 0)]), *[BVA.ud(p) for p in ((22, 60.6), (22.6, 62.4), (22.4, 64.3), (21.3, 66.4), (19.8, 67.6))]]),
        ("LocalAzulChico", _rect(9.0, 15.8, 5))]),
    "Block_Centro_06/4": (BVB, [
        ("EdificioBandasVidrio", _rect(0.03, 14.0, 8)),
        ("FotoAmarillo", _rect(14.0, 19.0, 8)),
        ("TelasLunares", _rect(19.0, 24.0, 8)),
        ("MueblesDurazno", _rect(24.0, 33.0, 8)),
        ("ModaNegra", _rect(33.0, 41.0, 8)),
        ("LocalBlancoHerreria", _rect(41.0, 46.0, 8)),
        ("SombrerosDurazno", _rect(46.0, 52.0, 8)),
        ("PlayerasAzul", _rect(52.0, 59.0, 8)),
        ("CocheraGuinda", _rect(59.0, 63.0, 8)),
        ("LadrilloGuindaArcos", _rect(63.0, 67.5, 8)),
        ("ConcretoAletas", _rect(67.5, 73.9, 8))]),
    "Block_Centro_03/5": (BVM, [
        ("ModaTelas", _rect(4.6, 22.0, 9)),
        ("ToldoAzulBoulevard", _rect(22.0, 33.0, 9)),
        ("RefaccionariaRoja", _rect(33.0, 45.0, 9)),
        ("CasaCremaBoulevard", _rect(45.0, 54.0, 9)),
        ("LlanteraGris", _rect(54.0, 68.0, 9)),
        ("PinturasBlancas", _rect(68.0, 79.0, 9)),
        ("EdificioOchavado", _rect(79.0, 92.0, 9)),
        ("MuebleriaVerde", _rect(92.0, 104.0, 9)),
        ("ForrajesOcre", _rect(104.0, 116.0, 9)),
        ("DulceriaRosa", _rect(116.0, 126.0, 9)),
        ("PlasticosBlanco", _rect(126.0, 139.0, 9)),
        ("CremeriaAmarilla", _rect(139.0, 152.0, 8))]),
    "Block_Centro_03/6": (PZA, [
        ("CremeriaEsquina", [(0, 0), (13.0, 0), (13.0, 9), *_pasa(BVM, PZA, [(152, 8), (152, 0), (165.83, 0)]), (-2.33, 0.89)]),
        ("FarmaciaLerma", [(13.0, 0), (21.37, 0.01), *_pasa(PZB, PZA, [(0, 0), (0, 8)]), (13.0, 9)])]),
    "Block_Centro_03/8": (PZB, [("ComidaChina", _rect(0.0, 9.0, 8))]),
    "Block_Centro_03/7": (PZC, [
        ("LadrilloPlazuela", [(0.03, 0), (13.0, 0), (13.0, 8), PZC.ud(PZB.p(9.0, 8))]),
        ("AbarrotesPlazuela", _rect(13.0, 25.9, 8))]),
    "Block_Centro_01": (PZD, [
        ("CarnitasFilo", [(0, 0), (7.79, 0), *[PZD.ud(p) for p in ((-284.7, 175.8), (-284, 177.6), (-283.3, 184.7), (-292, 186), (-300.2, 174.7), (-298.1, 171.9), (-295.7, 170.5))]])]),
    "Block_Centro_01/2": (PZE, [("CelularesPlazuela", _rect(0.03, 8.0, 7))]),
    "Block_Centro_01/3": (PZF, [
        ("CortinaVerde", _rect(0.03, 5.5, 8)),
        ("MueblesLenceria", _rect(5.5, 11.0, 8)),
        ("ZapateriaToldo", _rect(11.0, 15.6, 8)),
        ("CarnesEsquina", [(15.6, 0), (19.22, 0), (21.38, 1.05), (22.84, 2.93), *_pasa(BVW, PZF, [(0, 0), (7, 0), (7, 7)]), (15.6, 8)])]),
    "Block_Centro_01/4": (BVW, [
        ("PlazaVidrio", _rect(7.0, 17.0, 8)),
        ("LocalRojoBoulevard", _rect(17.0, 27.0, 8))]),
    "Block_Centro_02": (MER, [("MercadoArcada", _rect(0.9, 48.0, 7))]),
}
# madero: Francisco I. Madero y Mariano Jiménez (refs/calles/18_madero). Casi todo fuera de LimitesDelMapa: es el fondo de ambas calles.
MDW = Frente((-292.5, -55.1), (-314.4, -100.2))  # Madero, B12; u = 0 en Benito Juárez
MDE = Frente((-323.4, -94.4), (-300.3, -46.7))  # Madero, B09; termina en la esquina del Santuario
MJS = Frente((-295.1, 43.1), (-348.6, 54.5))  # Mariano Jiménez, B07; u = 0 en 25 de Julio
MJN = Frente((-347.6, 65.2), (-292.8, 53.7))  # Mariano Jiménez, B02; termina en JoyeriaVerde
CALLES_FACHADAS["madero"] = {
    "Block_Centro_12/3": (MDW, [
        ("AmarillaCortina", [(4.97, 0), (11.6, 0), (11.6, 8), (5.5, 8)]),
        ("RojaVestidos", _rect(11.6, 14.9, 8)),
        ("NoviasVerde", _rect(14.9, 19.0, 8)),
        ("LocalNegroMadero", _rect(19.0, 24.0, 8)),
        ("CasaPortonGrisMadero", _rect(24.0, 31.0, 8)),
        ("BoticaBlanca", _rect(31.0, 42.7, 8)),
        ("CoralCantera", _rect(42.7, 50.1, 8))]),
    "Block_Centro_09": (MDE, [
        ("PiedraPorton", _rect(0.03, 4.3, 5)),
        ("LadrilloToldoNegro", _rect(4.3, 10.7, 8)),
        ("PiedraDeslavada", _rect(10.7, 25.4, 8)),
        ("CocheraTerraza", _rect(25.4, 35.6, 8)),
        ("CapillaAmarilla", _rect(35.6, 40.4, 8)),
        ("CentroMedico", [(40.4, 0), (53.0, 0), (55.5, 0.58), (57.05, 1.89), (58.87, 4.81), (59.79, 9.4), (50, 10), (40.4, 8)])]),
    "Block_Centro_07/3": (MJS, [
        ("LocalesMarquesina", _rect(4.76, 17.3, 8)),
        ("TorresBlancas", _rect(17.3, 24.7, 8)),
        ("PiedraRejasJimenez", _rect(24.7, 38.1, 8)),
        ("SilleriaPortada", _rect(38.1, 54.6, 6))]),
    "Block_Centro_02/3": (MJN, [
        ("TerrazaBlanca", _rect(0.03, 9.0, 7)),
        ("EdificioAletas", _rect(9.0, 30.5, 7)),
        ("ToldoTurquesa", _rect(30.5, 38.0, 7)),
        ("ToldoBlanco", _rect(38.0, 43.2, 7)),
        ("PuertaVieja", _rect(43.2, 45.7, 7)),
        ("RopaRosa", _rect(45.7, 50.5, 7))]),
}
# ================================================================ zona 2 (Cuestas)
CUE2 = [(-12.0, -62.6), (-10.6, -63.9), (-8.7, -64.6), (-6.8, -64.5)]  # esquina Nicolás Bravo con Riva Palacio
NO2 = Frente((-48.4, -14.1), (-12.0, -62.6))  # Nicolás Bravo, acera oriente; u = 0 en Pedro Chavolla
NO4 = Frente((-0.5, -77.7), (15.6, -98.0))  # de Riva Palacio a Agustín Melgar
NO6 = Frente((29.2, -116.3), (61.0, -158.3))  # de Agustín Melgar a Mariano Escobedo
NO8 = Frente((72.5, -173.4), (81.1, -184.7))  # de Mariano Escobedo a Zaragoza
NO9 = Frente((92.7, -200.3), (126.5, -246.6))  # al sur de Zaragoza
RN2 = Frente((-5.0, -63.6), (82.1, 1.7))  # Riva Palacio, acera norte; u = 0 en Nicolás Bravo
RS2 = Frente((82.4, -9.8), (-0.3, -72.1))  # Riva Palacio, acera sur; u = 0 en el Eje Cavadas
PC2 = Frente((-15.9, 16.7), (-47.8, -7.5))  # Pedro Chavolla, acera sur; termina en Nicolás Bravo
AM4 = Frente((18.5, -98.9), (111.0, -98.7))  # Agustín Melgar, acera norte; u = 0 en Nicolás Bravo
AM6 = Frente((119.2, -108.3), (32.7, -108.3))  # acera sur; termina en Nicolás Bravo
ES6 = Frente((67.8, -159.4), (122.7, -122.2))  # Mariano Escobedo, acera norte; u = 0 en Nicolás Bravo
ES8 = Frente((124.6, -132.2), (74.0, -166.6))  # acera sur; termina en Nicolás Bravo
ZA8 = Frente((87.7, -186.0), (136.5, -156.6))  # Zaragoza, acera norte; u = 0 en Nicolás Bravo
ZA9 = Frente((137.3, -167.1), (94.2, -193.1))  # acera sur; termina en Nicolás Bravo
# nicolas_bravo_ote (fotos *_izq de refs/calles/12_nicolas_bravo). Las esquinas dan también a la calle que cruza.
CALLES_FACHADAS["nicolas_bravo_ote"] = {
    "Block_Cuestas_02": (NO2, [
        ("DentalEsquina", [(0.03, 0), (3.4, 0), (3.4, 9), *_pasa(PC2, NO2, [(PC2.largo - 8, 7), (PC2.largo - 8, 0), (PC2.largo, 0)]), NO2.ud((-49.0, -9.0)), NO2.ud((-49.4, -11.4))]),
        ("EmpenoBarberia", _rect(3.4, 13.4, 9)),
        ("CasonaBalconLabrado", _rect(13.4, 22.8, 9)),
        ("CasaPuertaLabrada", _rect(22.8, 31.2, 9)),
        ("RojaDescarapelada", _rect(31.2, 39.2, 9)),
        ("LocalRotulo", _rect(39.2, 44.0, 9)),
        ("CementoPuertaBlanca", _rect(44.0, 49.6, 9)),
        ("DeportesEspejo", [(49.6, 0), (NO2.largo, 0), *[NO2.ud(p) for p in CUE2[1:]], *_pasa(RN2, NO2, [(0, 0), (8, 0), (8, 8)]), (49.6, 9)])]),
    "Block_Cuestas_04": (NO4, [
        ("VerdeRejas", [(0.02, 0), (9.0, 0), (9.0, 8), *_pasa(RS2, NO4, [(88.6, 8), (88.6, 0), (RS2.largo, 0)]), NO4.ud((-1.2, -74.9))]),
        ("BlancaZocaloAzul", _rect(9.0, 14.2, 9)),
        ("AdobeCantera", _rect(14.2, 20.4, 9)),
        ("CocheraSesentaCinco", [(20.4, 0), (NO4.largo, 0), *_pasa(AM4, NO4, [(0, 0), (6, 0)]), (20.4, 9)])]),
    "Block_Cuestas_06": (NO6, [
        ("RojaCortinaLona", [(0.02, 0), (5.2, 0), (5.2, 9), *_pasa(AM6, NO6, [(AM6.largo - 9, 0), (AM6.largo, 0)]), NO6.ud((30.1, -109.4)), NO6.ud((28.5, -111.7)), NO6.ud((28.3, -114.1))]),
        ("CercaMalla", _rect(5.2, 11.0, 5)),
        ("PortonEnVenta", _rect(11.0, 14.2, 5)),
        ("CercaAlberca", _rect(14.2, 20.0, 5)),
        ("CasaOcreCantera", _rect(20.0, 27.4, 9)),
        ("CremaRejasNegras", _rect(27.4, 37.4, 9)),
        ("EncaladaVieja", _rect(37.4, 46.0, 9)),
        ("BarberiaMural", [(46.0, 0), (NO6.largo, 0), NO6.ud((63.5, -160.0)), NO6.ud((66.0, -160.2)), *_pasa(ES6, NO6, [(0, 0), (7, 0)]), (46.0, 8)])]),
    "Block_Cuestas_08": (NO8, [
        ("AdobeVentanaAzul", [(0.02, 0), (2.3, 0), (2.3, 8), *_pasa(ES8, NO8, [(ES8.largo - 7, 0), (ES8.largo, 0)]), NO8.ud((72.6, -168.0)), NO8.ud((72.0, -169.3)), NO8.ud((71.8, -171.1))]),
        ("CasaRojoBlanco", _rect(2.3, 8.6, 8)),
        ("CremaJardinera", _rect(8.6, 11.0, 8)),
        ("GrisCortinaEsquina", [(11.0, 0), (NO8.largo, 0), NO8.ud((83.5, -186.4)), NO8.ud((85.9, -186.6)), *_pasa(ZA8, NO8, [(0, 0), (6.5, 0)]), (11.0, 8)])]),
    "Block_Cuestas_09": (NO9, [
        ("AntojitosEsquina", [(0.02, 0), (4.0, 0), (4.0, 9), *_pasa(ZA9, NO9, [(ZA9.largo - 9, 0), (ZA9.largo, 0)]), NO9.ud((92.7, -194.4)), NO9.ud((92.1, -195.6)), NO9.ud((91.8, -198.0))]),
        ("BlancaCorredizas", _rect(4.0, 11.4, 9)),
        ("LajaGrisModerna", _rect(11.4, 18.4, 9)),
        ("RosaLadrillo", _rect(18.4, 26.4, 9)),
        ("PortadaAntigua", _rect(26.4, 30.0, 9)),
        ("NaranjaRayada", _rect(30.0, 36.6, 9)),
        ("PiedraPortonVerde", _rect(36.6, 47.4, 9)),
        ("GrisRejas", _rect(47.4, 57.0, 9))]),
}
# riva_palacio_ote: de Nicolás Bravo al Eje Cavadas (refs/calles/10_riva_palacio, a06 a a13). Dentro de CasaTejaVerde va la CasaSegura del juego.
CALLES_FACHADAS["riva_palacio_ote"] = {
    "Block_Cuestas_02/2": (RN2, [
        ("RosaPalida", _rect(8.0, 11.4, 8)),
        ("VerdeTejasAzules", _rect(11.4, 18.0, 9)),
        ("CoralCantera", _rect(18.0, 31.0, 9)),
        ("CocheraAbierta", _rect(31.0, 37.6, 9)),
        ("AzulBarandal", _rect(37.6, 41.9, 9)),
        ("OcrePorton", _rect(41.9, 46.4, 9)),
        ("PasoPatio", _rect(46.4, 53.0, 5)),
        ("VerdeCocheras", _rect(53.0, 58.8, 9)),
        ("BlancaAzulVieja", _rect(58.8, 62.6, 9)),
        ("GrisJardinera", _rect(62.6, 70.4, 9)),
        ("NaranjaPorton", _rect(70.4, 73.8, 9)),
        ("RosaBelleza", _rect(73.8, 83.4, 9))]),
    "Block_Cuestas_04/2": (RS2, [
        ("EstacionamientoMalla", _rect(14.0, 38.05, 5)),
        ("CasaTejaVerde", _rect(38.05, 48.35, 9))]),
    "Block_Cuestas_04/3": (RS2, [
        ("EdificioGrisRejas", _rect(48.35, 59.4, 9)),
        ("BlancaRojaVolada", _rect(59.4, 67.4, 9)),
        ("NaranjaCubos", _rect(67.4, 72.4, 9)),
        ("BeigeCochera", _rect(72.4, 78.0, 9)),
        ("EncaladaOndas", _rect(78.0, 83.6, 9)),
        ("PasoLadrillo", _rect(83.6, 88.58, 8))]),
}
PN2 = Frente((43.1, 63.3), (-15.9, 16.7))  # Pedro Chavolla, acera sur, tramo oriente; u = 0 en la plazuela del Eje
PF2 = Frente((61.9, 65.0), (45.2, 64.1))  # frente corto a la plazuela; u = 0 en el Eje
EO2 = Frente((83.9, 7.2), (66.3, 61.6))  # Eje Cavadas, acera poniente; u = 0 en Riva Palacio
EO4 = Frente((115.7, -92.2), (89.8, -11.4))  # de Agustín Melgar a Riva Palacio
EO6 = Frente((124.6, -116.6), (122.2, -110.7))  # de Mariano Escobedo a Agustín Melgar
EO8 = Frente((138.6, -150.5), (131.8, -134.0))  # de Zaragoza a Mariano Escobedo
EE1 = Frente((74.4, 67.1), (91.4, 14.7))  # acera oriente; del boulevard a Riva Palacio
EE5 = Frente((97.0, -2.5), (128.7, -101.9))  # de Riva Palacio hacia el sur
EE6 = Frente((128.7, -101.9), (146.0, -143.8))  # hasta Zaragoza
BV1 = Frente((119.6, 101.3), (76.5, 72.3))  # boulevard, acera sur; termina en el Eje
RN1 = Frente((97.7, 12.5), (141.3, 41.1))  # Riva Palacio, acera norte; u = 0 en el Eje
RS5 = Frente((135.9, 26.3), (98.8, 1.9))  # acera sur; termina en el Eje
ZA5 = Frente((153.3, -145.6), (189.2, -120.6))  # Zaragoza, acera norte; u = 0 en el Eje
# pedro_chavolla_ote: acera sur, de la plazuela del Eje a Nicolás Bravo (refs/calles/21_pedro_chavolla_ote).
CALLES_FACHADAS["pedro_chavolla_ote"] = {
    "Block_Cuestas_02/3": (PN2, [
        ("CasonaLabrada", _rect(3.0, 11.4, 8)),
        ("FotoEstudio", _rect(11.4, 18.6, 9)),
        ("CooperativaLerma", _rect(18.6, 32.2, 9)),
        ("EstacionamientoNaranja", _rect(32.2, 44.2, 9)),
        ("BancoBajioLerma", _rect(44.2, 54.0, 9)),
        ("FarmaciaCasonaCantera", _rect(54.0, 74.2, 9))]),
    "Block_Cuestas_02/4": (PC2, [
        ("LocalAzulBlanco", [(0.75, 0), (3.6, 0), (3.6, 9), (0.75, 9)]),
        ("CasonaBalconCorrido", _rect(3.6, 14.8, 9)),
        ("PasajeTopacio", _rect(14.8, 18.8, 9)),
        ("BancoRojo", _rect(18.8, 27.6, 9)),
        ("CasaToldoRayas", _rect(27.6, PC2.largo - 8.02, 6.5))]),
}
# eje_cavadas: Eje José María Cavadas, las dos aceras, del boulevard a Zaragoza (refs/calles/22_eje_cavadas).
CALLES_FACHADAS["eje_cavadas"] = {
    "Block_Cuestas_02/5": (EO2, [
        ("ViejaEsquinaMural", [(0.02, 0), (6.8, 0), (6.8, 8), *_pasa(RN2, EO2, [(99.9, 0), (RN2.largo, 0)]), EO2.ud((83.6, 3.5)), EO2.ud((84.1, 5.4))]),
        ("BardaPintas", _rect(6.8, 16.5, 8)),
        ("PortonOxidado", _rect(16.5, 22.6, 8)),
        ("LaboratorioAzul", _rect(22.6, 32.6, 9)),
        ("SolarDemolido", _rect(32.6, 50.0, 6)),
        ("AgroquimicosEsquina", [(50.0, 0), (EO2.largo, 0), EO2.ud((64.6, 64.0)), *_pasa(PF2, EO2, [(0, 0), (7.98, 0), (7.98, 8.5)]), (50.0, 8)])]),
    "Block_Cuestas_02/6": (PF2, [("RestauranteDelta", [(8.02, 0), (PF2.largo, 0), *_pasa(PN2, PF2, [(0, 0), (2.98, 0), (2.98, 8)]), (8.02, 8.5)])]),
    "Block_Cuestas_02/7": (RN2, [
        ("GrisCeldas", _rect(83.42, 90.6, 8)),
        ("CremaDosPisos", _rect(90.6, 95.4, 7)),
        ("OcrePortonChico", _rect(95.4, 99.88, 6))]),
    "Block_Cuestas_04/4": (EO4, [
        ("ExpendioAzul", [(0.02, 0), (9.6, 0), (9.6, 8), *_pasa(AM4, EO4, [(AM4.largo - 8, 0), (AM4.largo, 0)]), EO4.ud((113.3, -98.1)), EO4.ud((115.1, -96.4)), EO4.ud((115.9, -94.6))]),
        ("CasaAzulejoVino", _rect(9.6, 13.2, 9)),
        ("CremaVentanaRosa", _rect(13.2, 21.4, 9)),
        ("EdificioMostaza", _rect(21.4, 28.0, 9)),
        ("RojaReja", _rect(28.0, 36.4, 9)),
        ("AmarillaDosPisos", _rect(36.4, 39.8, 9)),
        ("CremaZocaloMarron", _rect(39.8, 46.2, 9)),
        ("MamposteriaVieja", _rect(46.2, 52.4, 9)),
        ("SastreriaBlanca", _rect(52.4, 57.6, 9)),
        ("OpticaPatio", _rect(57.6, 66.8, 9)),
        ("CortinaCantera", _rect(66.8, 72.8, 9)),
        ("CafeVolada", _rect(72.8, 77.8, 9)),
        ("VerdeVieja", _rect(77.8, 81.6, 7)),
        ("CantinaNaranja", [(81.6, 0), (EO4.largo, 0), EO4.ud((88.8, -10.2)), EO4.ud((87.2, -9.2)), EO4.ud((84.2, -9.0)), *_pasa(RS2, EO4, [(0, 0), (13.95, 0), (13.95, 6)]), (81.6, 6)])]),
    "Block_Cuestas_06/2": (EO6, [
        ("VerdeRosaBalcon", [(0.02, 0), (3.0, 0), (3.0, 7), *_pasa(ES6, EO6, [(ES6.largo - 8, 0), (ES6.largo, 0)]), EO6.ud((124.0, -120.8)), EO6.ud((124.7, -119.5))]),
        ("AbarrotesChabela", [(3.0, 0), (EO6.largo, 0), EO6.ud((120.9, -109.2)), *_pasa(AM6, EO6, [(0, 0), (9, 0)]), (3.0, 7)])]),
    "Block_Cuestas_08/2": (EO8, [
        ("LadrilloEsquina", [(0.02, 0), (5.5, 0), (5.5, 7), *_pasa(ZA8, EO8, [(ZA8.largo - 7, 0), (ZA8.largo, 0)]), EO8.ud((138.3, -154.9)), EO8.ud((138.9, -152.4))]),
        ("CremaBalconVidrio", _rect(5.5, 11.6, 8)),
        ("BlancaVoladaEsquina", [(11.6, 0), (EO8.largo, 0), EO8.ud((130.2, -132.2)), EO8.ud((127.4, -131.4)), *_pasa(ES8, EO8, [(0, 0), (7, 0)]), (11.6, 8)])]),
    "Block_Cuestas_01": (EE1, [
        ("FarmaciaRosada", [(0.02, 0), (3.6, 0), (3.6, 8), *_pasa(BV1, EE1, [(BV1.largo - 8, 0), (BV1.largo, 0)]), EE1.ud((75.1, 70.9)), EE1.ud((74.4, 69.1))]),
        ("NovedadesAmarilla", _rect(3.6, 8.4, 9)),
        ("BlancaTresBalcones", _rect(8.4, 14.4, 9)),
        ("AbarrotesRoja", _rect(14.4, 20.8, 9)),
        ("AutoLavado", _rect(20.8, 27.6, 9)),
        ("ChilaqueriaBlanca", _rect(27.6, 31.6, 9)),
        ("AzulejoNegro", _rect(31.6, 37.0, 9)),
        ("PiedraVieja", _rect(37.0, 42.0, 9)),
        ("TallerLadrillo", _rect(42.0, 45.6, 9)),
        ("RosaCantina", [(45.6, 0), (EE1.largo, 0), EE1.ud((92.7, 13.3)), EE1.ud((94.4, 12.4)), EE1.ud((96.3, 12.2)), *_pasa(RN1, EE1, [(0, 0), (8, 0)]), (45.6, 8)])]),
    "Block_Cuestas_05": (EE5, [
        ("AmarillaToldoRojo", [(0.02, 0), (3.6, 0), (3.6, 8), *_pasa(RS5, EE5, [(RS5.largo - 9, 0), (RS5.largo, 0)]), EE5.ud((97.3, -0.1))]),
        ("BufeteBlanco", _rect(3.6, 7.0, 9)),
        ("TorreDurazno", _rect(7.0, 10.8, 9)),
        ("EdificioVentanales", _rect(10.8, 29.0, 9)),
        ("CasonaCremaTres", _rect(29.0, 38.2, 9)),
        ("CurvoRosa", _rect(38.2, 44.6, 9)),
        ("PuertaAlta", _rect(44.6, 46.9, 9)),
        ("AmarillaBaja", _rect(46.9, 54.0, 9)),
        ("BlancaGrisLarga", _rect(54.0, 63.0, 9)),
        ("SalmonGris", _rect(63.0, 70.4, 9)),
        ("BalconTiendita", _rect(70.4, 79.3, 9)),
        ("CocheraTablones", _rect(79.3, 86.3, 9)),
        ("CasonaLajaRosa", _rect(86.3, 103.4, 9))]),
    "Block_Cuestas_05/2": (EE6, [
        ("RuinaEnredadera", _rect(0.35, 4.2, 8)),
        ("SalmonTejadillo", _rect(4.2, 16.4, 9)),
        ("BlancaTresPortones", _rect(16.4, 26.0, 9)),
        ("CasonaTresVanos", _rect(26.0, 36.4, 9)),
        ("AmarillaEscalonada", _rect(36.4, 40.6, 8)),
        ("CervezasEsquina", [(40.6, 0), (EE6.largo, 0), EE6.ud((148.1, -145.9)), EE6.ud((151.0, -146.5)), *_pasa(ZA5, EE6, [(0, 0), (8, 0)]), (40.6, 8)])]),
}
RN1b = Frente((141.3, 41.1), (196.0, 85.2))  # Riva Palacio, acera norte, pasado Cuauhtémoc; termina en el boulevard
RS3 = Frente((204.8, 79.9), (152.1, 37.7))  # acera sur; del boulevard a Cuauhtémoc
BVc = Frente((195.3, 93.4), (178.6, 101.1))  # boulevard, acera sur; u = 0 en Riva Palacio
BV3 = Frente((219.4, 62.2), (210.2, 78.8))  # boulevard, acera poniente; termina en Riva Palacio
CU5b = Frente((172.1, -62.3), (143.2, 24.1))  # Cuauhtémoc, acera poniente; termina en Riva Palacio
CU3 = Frente((150.2, 33.7), (181.0, -59.2))  # Cuauhtémoc, acera oriente; u = 0 en Riva Palacio
# riva_palacio_3: del Eje Cavadas al boulevard, las dos aceras (refs/calles/23_riva_palacio_3).
CALLES_FACHADAS["riva_palacio_3"] = {
    "Block_Cuestas_01/2": (RN1, [
        ("JardinMalla", _rect(8.02, 12.2, 5)),
        ("BeigeArcos", _rect(12.2, 20.4, 9)),
        ("SolarSeco", _rect(20.4, 26.6, 5)),
        ("NaranjaMosaico", _rect(26.6, 35.0, 9)),
        ("NaranjaCurva", _rect(35.0, 43.0, 9)),
        ("PuertasVerdes", _rect(43.0, 51.9, 8))]),
    "Block_Cuestas_01/3": (RN1b, [
        ("PorticoBlanco", _rect(0.35, 3.6, 7)),
        ("CremaLarga", _rect(3.6, 16.8, 9)),
        ("AmarillaPorton", _rect(16.8, 22.0, 9)),
        ("VerdeLima", _rect(22.0, 28.4, 9)),
        ("ObraLadrillo", _rect(28.4, 36.0, 9)),
        ("AdobePuertaAgua", _rect(36.0, 42.0, 9)),
        ("RojaCochera", _rect(42.0, 52.0, 9)),
        ("RojaTejado", _rect(52.0, 59.3, 9)),
        ("BlancaPizarra", _rect(59.3, 64.6, 7)),
        ("AgroEsquina", [(64.6, 0), (RN1b.largo, 0), *[RN1b.ud(p) for p in ((197.7, 87.6), (197.9, 89.1), (197.4, 91.1), (196.6, 92.3))], *_pasa(BVc, RN1b, [(0, 0), (8, 0)]), (64.6, 7)])]),
    "Block_Cuestas_05/3": (RS5, [
        ("CremaEsquinaCuauhtemoc", [(0.02, 0), (3.4, 0), (3.4, 7), *_pasa(CU5b, RS5, [(CU5b.largo - 12, 0), (CU5b.largo, 0)]), RS5.ud((141.8, 26.0)), RS5.ud((140.1, 26.9)), RS5.ud((137.7, 27.0))]),
        ("VerdeTresPisos", _rect(3.4, 8.2, 8)),
        ("NaranjaEscalones", _rect(8.2, 13.8, 8)),
        ("RuinaPortada", _rect(13.8, 18.4, 8)),
        ("RosaParteluces", _rect(18.4, 24.4, 8)),
        ("ArcosSanJose", _rect(24.4, 28.8, 8)),
        ("PiedraLarga", _rect(28.8, RS5.largo - 9.02, 6))]),
    "Block_Cuestas_03": (RS3, [
        ("DentalBlancaRoja", [(0.02, 0), (4.4, 0), (4.4, 8), *_pasa(BV3, RS3, [(BV3.largo - 9, 0), (BV3.largo, 0)]), RS3.ud((208.6, 79.9)), RS3.ud((206.7, 80.3))]),
        ("VerdeSeguros", _rect(4.4, 10.0, 9)),
        ("AdobeBaja", _rect(10.0, 13.4, 9)),
        ("BlancaVentanaOcre", _rect(13.4, 24.0, 9)),
        ("EncaladaRota", _rect(24.0, 28.2, 9)),
        ("CremaTerraza", _rect(28.2, 33.8, 9)),
        ("DoradaVolutas", _rect(33.8, 39.2, 9)),
        ("MentaBarandal", _rect(39.2, 44.8, 9)),
        ("PiedraTejadillo", _rect(44.8, 50.2, 9)),
        ("ObraCerca", _rect(50.2, 54.8, 8)),
        ("BlancaZonaFria", _rect(54.8, 60.4, 8)),
        ("NaranjaEsquinaBalcones", [(60.4, 0), (RS3.largo, 0), RS3.ud((150.8, 36.1)), *_pasa(CU3, RS3, [(0, 0), (9, 0)]), (60.4, 8)])]),
}
CU3b = Frente((181.0, -59.2), (198.2, -106.9))  # Cuauhtémoc, acera oriente, segundo tramo; termina en Zaragoza
CU5a = Frente((191.4, -116.3), (172.1, -62.3))  # Cuauhtémoc, acera poniente; u = 0 en Zaragoza
ZA3 = Frente((205.8, -109.3), (227.0, -94.9))  # Zaragoza, acera norte; de Cuauhtémoc a la privada
# cuauhtemoc: de Riva Palacio a Zaragoza, las dos aceras (refs/calles/24_cuauhtemoc).
CALLES_FACHADAS["cuauhtemoc"] = {
    "Block_Cuestas_03/2": (CU3, [
        ("LocalToldoVerde", _rect(9.02, 14.5, 8)),
        ("CentroAlianza", _rect(14.5, 23.5, 9)),
        ("MuralPorton", _rect(23.5, 32.5, 8)),
        ("AmarillaCuatroVanos", _rect(32.5, 42.0, 9)),
        ("PrimariaMural", _rect(42.0, 58.0, 10)),
        ("DepartamentosLadrillo", _rect(58.0, 75.5, 10)),
        ("BlancaRejaNegra", _rect(75.5, 82.5, 9)),
        ("CorralPortones", _rect(82.5, CU3.largo - 0.25, 8))]),
    "Block_Cuestas_03/3": (CU3b, [
        ("AmarillaPostigos", _rect(0.05, 4.8, 8)),
        ("ServicioAyala", _rect(4.8, 10.6, 8)),
        ("PortonRojoLamina", _rect(10.6, 19.4, 8)),
        ("LadrilloArcoPiedra", _rect(19.4, 28.4, 8)),
        ("ModernaBeige", _rect(28.4, 36.0, 8)),
        ("NaranjaBlancaReja", _rect(36.0, 39.4, 8)),
        ("MuralAveFuego", _rect(39.4, 46.4, 8)),
        ("RosaEstetica", [(46.4, 0), (CU3b.largo, 0), CU3b.ud((199.6, -108.9)), CU3b.ud((201.2, -109.9)), CU3b.ud((203.1, -110.2)), *_pasa(ZA3, CU3b, [(0, 0), (8, 0)]), (46.4, 8)])]),
    "Block_Cuestas_05/4": (CU5b, [
        ("RojaBarandal", _rect(0.05, 5.2, 8)),
        ("AzulRey", _rect(5.2, 9.8, 8)),
        ("AzulPalida", _rect(9.8, 17.0, 8)),
        ("PortonCafe", _rect(17.0, 26.4, 8)),
        ("ChicaTapiada", _rect(26.4, 29.8, 8)),
        ("AmarillaTresPuertas", _rect(29.8, 42.6, 8)),
        ("PortonBlancoPiedra", _rect(42.6, 50.9, 8)),
        ("CocheraGrua", _rect(50.9, 56.2, 8)),
        ("NaranjaVentanas", _rect(56.2, 66.0, 8)),
        ("RosaDosPisos", _rect(66.0, 71.4, 8)),
        ("RosaBaja", _rect(71.4, CU5b.largo - 12.02, 8))]),
    "Block_Cuestas_05/5": (CU5a, [
        ("BardaTaqueria", [(0.02, 0), (6.0, 0), (6.0, 8), *_pasa(ZA5, CU5a, [(ZA5.largo - 8, 0), (ZA5.largo, 0)]), CU5a.ud((190.9, -118.8))]),
        ("AzulMarino", _rect(6.0, 13.0, 8)),
        ("MuralMujer", _rect(13.0, 21.2, 8)),
        ("MuralFlores", _rect(21.2, 31.9, 8)),
        ("LadrilloPorton", _rect(31.9, 39.5, 8)),
        ("AmarillaMural", _rect(39.5, 44.2, 8)),
        ("AmarillaMacetas", _rect(44.2, 51.5, 8)),
        ("AmarillaTerrazas", _rect(51.5, CU5a.largo - 0.05, 8))]),
}
ZA3b = Frente((243.7, -84.2), (269.5, -68.0))  # Zaragoza, acera norte; de la privada al boulevard
ZA10 = Frente((190.1, -131.5), (154.3, -156.4))  # acera sur; de Cuauhtémoc al Eje
ZA7a = Frente((272.3, -77.5), (238.2, -98.7))  # acera sur; del boulevard hacia el poniente
ZA7b = Frente((238.2, -98.7), (206.6, -120.2))  # acera sur; termina en Cuauhtémoc
PW3 = Frente((228.9, -89.2), (218.0, -56.6))  # privada de Zaragoza, acera poniente; u = 0 en Zaragoza
PE3 = Frente((227.0, -53.6), (236.5, -82.0))  # privada, acera oriente; termina en Zaragoza
BV3a = Frente((271.5, -62.0), (219.4, 62.2))  # boulevard, acera poniente; u = 0 en Zaragoza
EO9 = Frente((159.5, -226.8), (144.7, -170.1))  # Eje, acera poniente; termina en Zaragoza
EE10 = Frente((152.2, -161.8), (167.9, -221.7))  # Eje, acera oriente; u = 0 en Zaragoza
CU10 = Frente((204.8, -160.1), (197.3, -134.5))  # Cuauhtémoc, acera poniente; termina en Zaragoza
CU7 = Frente((204.6, -125.7), (211.3, -148.6))  # Cuauhtémoc, acera oriente; u = 0 en Zaragoza
BV7 = Frente((290.5, -106.5), (279.2, -80.0))  # boulevard, acera poniente; termina en Zaragoza
# zaragoza: de Nicolás Bravo al boulevard, las dos aceras (refs/calles/25_zaragoza).
CALLES_FACHADAS["zaragoza"] = {
    "Block_Cuestas_08": (ZA8, [
        ("PiedraCochera", _rect(6.52, 10.6, 7)),
        ("NaranjaBalcon", _rect(10.6, 18.7, 8)),
        ("GrisVino", _rect(18.7, 25.3, 8)),
        ("OscuraBarandal", _rect(25.3, 29.6, 8)),
        ("SegurosCochera", _rect(29.6, 38.7, 8)),
        ("PortonGirasoles", _rect(38.7, 46.0, 8)),
        ("SalmonRejaPico", _rect(46.0, ZA8.largo - 7.02, 6))]),
    "Block_Cuestas_05/6": (ZA5, [
        ("TortilleriaTelefonia", _rect(8.02, 14.5, 8)),
        ("CafeRedonda", _rect(14.5, 18.0, 8)),
        ("GrisAzulPorton", _rect(18.0, 20.8, 8)),
        ("NaranjaTerracita", _rect(20.8, 23.6, 8)),
        ("CremaRejasNegras", _rect(23.6, 30.8, 8)),
        ("TacosToldoRojo", _rect(30.8, ZA5.largo - 8.02, 7))]),
    "Block_Cuestas_03/4": (ZA3, [
        ("BlancaPuertaCantera", _rect(8.02, 13.4, 8)),
        ("CremaCelosias", _rect(13.4, 17.0, 8)),
        ("AmarillaCuatro", _rect(17.0, 21.4, 8)),
        ("TurquesaEsquina", [(21.4, 0), (ZA3.largo, 0), ZA3.ud((228.1, -93.9)), ZA3.ud((229.0, -92.1)), *_pasa(PW3, ZA3, [(0, 0), (8, 0)]), (21.4, 8)])]),
    "Block_Cuestas_03/5": (ZA3b, [
        ("LadrilloCremaPrivada", [(0.02, 0), (9.0, 0), (9.0, 8), *_pasa(PE3, ZA3b, [(PE3.largo - 8, 0), (PE3.largo, 0)]), ZA3b.ud((237.6, -83.6)), ZA3b.ud((239.8, -84.8)), ZA3b.ud((241.8, -84.9))]),
        ("TapiadaCrema", _rect(9.0, 14.2, 8)),
        ("DosBarandales", _rect(14.2, 22.0, 8)),
        ("MaterialesEsquina", [(22.0, 0), (ZA3b.largo, 0), ZA3b.ud((271.3, -66.4)), ZA3b.ud((271.9, -63.9)), *_pasa(BV3a, ZA3b, [(0, 0), (8, 0)]), (22.0, 8)])]),
    "Block_Cuestas_09": (ZA9, [
        ("AbogadosEsquina", [(0.02, 0), (6.0, 0), (6.0, 8), *_pasa(EO9, ZA9, [(EO9.largo - 8, 0), (EO9.largo, 0)]), ZA9.ud((143.6, -168.0)), ZA9.ud((141.5, -166.7)), ZA9.ud((139.1, -166.4))]),
        ("AmarillaPuertasNogal", _rect(6.0, 13.0, 8)),
        ("GrisCelosia", _rect(13.0, 16.0, 8)),
        ("CafeDosBalcones", _rect(16.0, 21.2, 8)),
        ("LocalVino", _rect(21.2, 25.4, 8)),
        ("CremaBalconNegro", _rect(25.4, 30.6, 8)),
        ("PortonGrisPatio", _rect(30.6, 35.0, 8)),
        ("JoyeriaCantera", _rect(35.0, ZA9.largo - 9.02, 7))]),
    "Block_Cuestas_10": (ZA10, [
        ("VerdeEsquina", [(0.02, 0), (9.0, 0), (9.0, 8), *_pasa(CU10, ZA10, [(CU10.largo - 8, 0), (CU10.largo, 0)]), ZA10.ud((196.4, -132.7)), ZA10.ud((194.8, -131.5)), ZA10.ud((192.4, -130.9))]),
        ("JardinLadrillo", _rect(9.0, 14.5, 8)),
        ("AmarillaTresNiveles", _rect(14.5, 18.5, 8)),
        ("BoutiqueToros", _rect(18.5, 22.5, 8)),
        ("FruteriaBlanca", _rect(22.5, 26.5, 8)),
        ("Descarapelada", _rect(26.5, 31.0, 8)),
        ("FrescoBlanca", _rect(31.0, 34.6, 8)),
        ("CasonaBalconEsquina", [(34.6, 0), (ZA10.largo, 0), ZA10.ud((152.4, -158.8)), *_pasa(EE10, ZA10, [(0, 0), (8, 0)]), (34.6, 8)])]),
    "Block_Cuestas_07/1": (ZA7a, [
        ("RosaRefrescos", [(0.02, 0), (5.5, 0), (5.5, 8), *_pasa(BV7, ZA7a, [(BV7.largo - 8, 0), (BV7.largo, 0)]), ZA7a.ud((278.4, -78.8)), ZA7a.ud((277.0, -77.6)), ZA7a.ud((274.7, -77.0))]),
        ("VerdeOxido", _rect(5.5, 11.8, 8)),
        ("LibreriaTorres", _rect(11.8, 18.3, 8)),
        ("AzulejoNaranja", _rect(18.3, 24.3, 8)),
        ("CasonaCremaLarga", _rect(24.3, ZA7a.largo - 0.35, 8))]),
    "Block_Cuestas_07/2": (ZA7b, [
        ("BlancaAparador", _rect(0.05, 4.1, 8)),
        ("CafeChica", _rect(4.1, 7.2, 8)),
        ("RosaBalaustrada", _rect(7.2, 11.0, 8)),
        ("CremaDosArboles", _rect(11.0, 19.7, 8)),
        ("CremaPuertaReja", _rect(19.7, 24.0, 8)),
        ("RojaBaja", _rect(24.0, 30.0, 8)),
        ("AmarillaTerrazaEsquina", [(30.0, 0), (ZA7b.largo, 0), ZA7b.ud((204.7, -122.4)), ZA7b.ud((204.4, -123.8)), *_pasa(CU7, ZA7b, [(0, 0), (8, 0)]), (30.0, 8)])]),
}
# melgar_escobedo: Agustín Melgar y Mariano Escobedo, de Nicolás Bravo al Eje (refs/calles/26_melgar_escobedo).
CALLES_FACHADAS["melgar_escobedo"] = {
    "Block_Cuestas_04": (AM4, [
        ("PiedraHerreria", _rect(6.02, 15.6, 8)),
        ("RojizaPortonBlanco", _rect(15.6, 25.5, 8)),
        ("AmarillaPortonCafe", _rect(25.5, 39.8, 8)),
        ("CremaPersianas", _rect(39.8, 43.0, 8)),
        ("AmarillaRemetida", _rect(43.0, 58.5, 8)),
        ("OcreRugosa", _rect(58.5, 68.5, 8)),
        ("RosaDescarapelada", _rect(68.5, 76.5, 8)),
        ("GrisVentanaAzul", _rect(76.5, AM4.largo - 8.02, 8))]),
    "Block_Cuestas_06/1": (AM6, [
        ("CremaCocheras", _rect(9.02, 13.1, 6)),
        ("RojaToldillos", _rect(13.1, 17.5, 8)),
        ("SolarLaminaBlanca", _rect(17.5, 28.7, 8)),
        ("SalmonAzul", _rect(28.7, 35.2, 8)),
        ("VerdeVentanal", _rect(35.2, 41.0, 8)),
        ("AmarillaPuertaAzul", _rect(41.0, 47.9, 8)),
        ("LilaRuina", _rect(47.9, 55.6, 8)),
        ("GrisPuertaRoja", _rect(55.6, 61.0, 8)),
        ("MuroGrafiti", _rect(61.0, AM6.largo - 9.02, 8))]),
    "Block_Cuestas_06/2": (ES6, [
        ("BeigeReja", _rect(7.02, 13.0, 7)),
        ("BlancaRuinosa", _rect(13.0, 21.5, 7)),
        ("BardaLadrilloBlanca", _rect(21.5, 28.5, 7)),
        ("LadrilloRejaRosa", _rect(28.5, 34.0, 8)),
        ("AmarillaTejas", _rect(34.0, 43.7, 8)),
        ("VerdeBalconTendido", _rect(43.7, 51.0, 8)),
        ("BeigeChica", _rect(51.0, 54.0, 6)),
        ("SalmonBalaustre", _rect(54.0, ES6.largo - 8.02, 5))]),
    "Block_Cuestas_08": (ES8, [
        ("MoradaArcos", _rect(7.02, 16.2, 7)),
        ("CremaVentanaForja", _rect(16.2, 21.2, 8)),
        ("LimaPortonBlanco", _rect(21.2, 29.8, 8)),
        ("GrisPersiana", _rect(29.8, 35.0, 8)),
        ("AdobeLarga", _rect(35.0, 40.4, 8)),
        ("BlancaRejasCuadros", _rect(40.4, ES8.largo - 7.02, 8))]),
}
def _cuna(u0, u1, d, k0=0.0, k1=0.0):
    """Lote en un quiebre de la manzana: los costados se cierran k metros por metro de fondo."""
    return [(u0, 0), (u1, 0), (u1 - k1 * d, d), (u0 + k0 * d, d)]


BVd = [Frente(a, b) for a, b in zip(((178.6, 101.1), (170.5, 103.8), (156.6, 106.7), (142.5, 107.2), (131.3, 105.1)),
                                    ((170.5, 103.8), (156.6, 106.7), (142.5, 107.2), (131.3, 105.1), (119.6, 101.3)))]  # boulevard, acera sur, la curva
# boulevard_ote: acera sur del boulevard, de Riva Palacio al Eje (refs/calles/27_boulevard_2).
CALLES_FACHADAS["boulevard_ote"] = {
    "Block_Cuestas_01/1": (BVc, [
        ("CosturaMaquinas", _rect(8.02, 13.2, 8)),
        ("BlancaBalconArco", _cuna(13.2, BVc.largo - 0.02, 8, 0, 0.06))]),
    "Block_Cuestas_01/2": (BVd[0], [
        ("VeterinariaAzul", _cuna(0.02, 5.6, 8, 0.06, 0)),
        ("NaranjaPuertaHierro", _cuna(5.6, BVd[0].largo - 0.02, 8, 0, 0.06))]),
    "Block_Cuestas_01/3": (BVd[1], [
        ("FloreriaMorada", _cuna(0.02, 5.2, 8, 0.06, 0)),
        ("PizarraVentanal", _cuna(5.2, BVd[1].largo - 0.02, 8, 0, 0.09))]),
    "Block_Cuestas_01/4": (BVd[2], [
        ("AmarillaCelulares", _cuna(0.02, 7.2, 8, 0.09, 0)),
        ("ObraBlockGris", _cuna(7.2, BVd[2].largo - 0.02, 8, 0, 0.12))]),
    "Block_Cuestas_01/5": (BVd[3], [
        ("LadrilloEncalado", _cuna(0.02, 6.6, 8, 0.12, 0)),
        ("AmarillaPuertita", _cuna(6.6, BVd[3].largo - 0.02, 8, 0, 0.07))]),
    "Block_Cuestas_01/6": (BVd[4], [
        ("AgropecuariaFranjas", _cuna(0.02, BVd[4].largo - 0.02, 8, 0.07, 0.15))]),
    "Block_Cuestas_01/7": (BV1, [
        ("LocalVerdeChico", _cuna(0.02, 5.6, 8, 0.15, 0)),
        ("MostazaRejilla", _rect(5.6, 18.0, 8)),
        ("ZapateriaRoja", _rect(18.0, 23.8, 8)),
        ("FruteriaAzul", _rect(23.8, 30.6, 8)),
        ("DulceriaToldos", _rect(30.6, 38.4, 8)),
        ("BeigeCeldas", _rect(38.4, BV1.largo - 8.02, 6))]),
}
# boulevard_sur: boulevard, acera poniente, de Zaragoza a Riva Palacio (refs/calles/27_boulevard_2).
CALLES_FACHADAS["boulevard_sur"] = {
    "Block_Cuestas_03/1": (BV3a, [
        ("MuroDelHule", _rect(8.02, 15.0, 7)),
        ("CremaRejaAzul", _rect(15.0, 24.0, 8)),
        ("TorreBlanca", _rect(24.0, 36.0, 9)),
        ("PortonCafeGrande", _rect(36.0, 46.5, 8)),
        ("VerdeMusgo", _rect(46.5, 56.0, 8)),
        ("LadrilloRosa", _rect(56.0, 61.0, 8)),
        ("CremaArbolada", _rect(61.0, 68.0, 8)),
        ("TapiceriaLona", _rect(68.0, 76.0, 8)),
        ("AguaMarinaChica", _rect(76.0, 80.0, 8)),
        ("TiendaEscalones", _rect(80.0, 89.6, 8)),
        ("RojaTerraza", _rect(89.6, 97.5, 8)),
        ("BlancaVidrios", _rect(97.5, 105.5, 8)),
        ("LadrilloRojizo", _rect(105.5, 109.6, 8)),
        ("PortonEmpresa", _rect(109.6, 115.0, 8)),
        ("RosaMirador", _rect(115.0, 119.7, 8)),
        ("NaranjaAngosta", _rect(119.7, 123.6, 8)),
        ("AmarillaCelosia", _rect(123.6, 129.2, 8)),
        ("GrisBalaustres", _cuna(129.2, BV3a.largo - 0.02, 8, 0, 0.06))]),
    "Block_Cuestas_03/2": (BV3, [
        ("VinoBaja", _cuna(0.02, 4.4, 8, 0.06, 0)),
        ("AzulMostrador", _rect(4.4, BV3.largo - 9.02, 8))]),
}
# ------------------------------------------------------------------ zona 3 (Ribera)
_R10 = ((61.8, 92.8), (95.8, 115.1), (110.5, 124.3), (122.2, 131.0), (137.9, 135.4), (153.8, 136.5), (172.7, 132.7),
        (188.5, 128.2), (212.6, 117.4), (223.4, 109.5), (234.4, 97.0), (243.0, 79.9), (298.9, -48.9))
BN = [Frente(a, b) for a, b in zip(_R10, _R10[1:])]  # boulevard, acera norte, de Padre Hidalgo a Zaragoza; BN[1] y BN[6] son bocacalles
HP10 = Frente((42.7, 137.8), (47.6, 93.6))  # Padre Hidalgo, acera oriente; termina en el boulevard
CJ1, CJ2 = Frente((97.7, 121.1), (89.8, 135.5)), Frente((97.6, 138.0), (103.6, 126.9))  # primer callejón
CJ3, CJ4 = Frente((177.9, 135.8), (183.0, 148.8)), Frente((195.5, 158.5), (185.8, 134.1))  # segundo callejón
# boulevard_norte: boulevard, acera norte, de Padre Hidalgo a Zaragoza (refs/calles/27_boulevard_2).
CALLES_FACHADAS["boulevard_norte"] = {
    "Block_Ribera_10/1": (BN[0], [
        ("TiendaDelPuente", [(0.02, 0), (9.0, 0), (9.0, 8), *_pasa(HP10, BN[0], [(HP10.largo - 8, 0), (HP10.largo, 0)]), BN[0].ud((48.4, 91.8)), BN[0].ud((50.3, 90.1)), BN[0].ud((52.2, 89.6)), BN[0].ud((54.7, 89.7))]),
        ("FondaLonaAzul", _rect(9.0, 16.0, 8)),
        ("CafeCortinas", _rect(16.0, 24.5, 8)),
        ("VidrioNegroLocales", _rect(24.5, 32.0, 8)),
        ("AzulCallejon", [(32.0, 0), (BN[0].largo, 0), BN[0].ud((97.6, 117.3)), BN[0].ud((98.0, 119.2)), *_pasa(CJ1, BN[0], [(0, 0), (6, 0)]), (32.0, 8)])]),
    "Block_Ribera_10/2": (BN[2], [
        ("AgricolaMonte", [(0.02, 0), (5.5, 0), (5.5, 8), *_pasa(CJ2, BN[2], [(CJ2.largo - 6, 0), (CJ2.largo, 0)]), BN[2].ud((105.8, 124.7)), BN[2].ud((108.1, 123.9))]),
        ("AbarrotesPulque", _cuna(5.5, BN[2].largo - 0.02, 8, 0, -0.1))]),
    "Block_Ribera_10/3": (BN[3], [
        ("PatioArbolado", _cuna(0.02, 8.5, 7, -0.1, 0)),
        ("GrisTresNiveles", _cuna(8.5, BN[3].largo - 0.02, 8, 0, -0.08))]),
    "Block_Ribera_10/4": (BN[4], [
        ("PlazaNaranja", _cuna(0.02, BN[4].largo - 0.02, 9, -0.08, -0.11))]),
    "Block_Ribera_10/5": (BN[5], [
        ("PlazaLocales", [(0.02, 0), (BN[5].largo, 0), BN[5].ud((174.7, 132.8)), BN[5].ud((176.4, 133.8)), *_pasa(CJ3, BN[5], [(0, 0), (6, 0)]), (-0.8, 8)])]),
    "Block_Ribera_10/6": (BN[7], [
        ("SuperMedida", [(0.02, 0), (8.0, 0), (8.0, 8), *_pasa(CJ4, BN[7], [(CJ4.largo - 6, 0), (CJ4.largo, 0)]), BN[7].ud((185.7, 132.1)), BN[7].ud((186.1, 130.6)), BN[7].ud((187.3, 129.0))]),
        ("LocalesMoradoAzul", _rect(8.0, 17.0, 8)),
        ("CortinasGrises", _cuna(17.0, BN[7].largo - 0.02, 8, 0, -0.09))]),
    "Block_Ribera_10/7": (BN[8], [
        ("RefaccionariaRoja", _cuna(0.02, 6.6, 8, -0.09, 0)),
        ("LlanteraBlanca", _cuna(6.6, BN[8].largo - 0.02, 11, 0, -0.09))]),  # dentro va el TallerMecanico del juego
    "Block_Ribera_10/8": (BN[9], [
        ("NaranjaTablero", _cuna(0.02, 6.1, 8, -0.09, 0)),
        ("OficinasAgro", _rect(6.1, 10.3, 8)),
        ("EstacionBomberos", _cuna(10.3, BN[9].largo - 0.02, 8, 0, -0.11))]),
    "Block_Ribera_10/9": (BN[10], [
        ("PortonTejas", _cuna(0.02, 4.0, 7, -0.11, 0)),
        ("BlancaPortal", _rect(4.0, 9.5, 8)),
        ("CremaJardineras", _cuna(9.5, BN[10].largo - 0.02, 8, 0, -0.02))]),
    "Block_Ribera_10/10": (BN[11], [
        ("CasaGuinda", _cuna(0.02, 7.0, 8, -0.02, 0)),
        ("BarZarape", _rect(7.0, 12.0, 8)),
        ("CallejonReja", _rect(12.0, 15.6, 5)),
        ("CarnitasLonaAmarilla", _rect(15.6, 24.0, 9)),
        ("NutricionAnimal", _rect(24.0, 31.0, 9)),
        ("AgroToldoVerde", _rect(31.0, 36.9, 8)),
        ("RusticosTerraza", _rect(36.9, 45.7, 9)),
        ("MoradaPuertaBlanca", _rect(45.7, 51.6, 9))]),
    "Block_Ribera_10/11": (BN[11], [
        ("GrisPersianas", _rect(51.6, 56.7, 8)),
        ("CocinasClosets", _rect(56.7, 62.7, 8)),
        ("TorreNegraAzul", _rect(62.7, 76.0, 9)),
        ("AdobeVieja", _rect(76.0, 83.0, 6)),
        ("MueblesUno", _rect(83.0, 95.0, 6)),
        ("MueblesDos", _rect(95.0, 107.0, 6)),
        ("MueblesTres", _rect(107.0, 119.0, 6)),
        ("MueblesCuatro", _rect(119.0, 131.0, 6)),
        ("BardaHules", _rect(131.0, BN[11].largo - 0.3, 5))]),
}
BC9 = Frente((-59.3, 127.1), (9.7, 95.8))  # boulevard, acera norte, de Padre Hidalgo al Puente Cabadas
PH9 = Frente((-22.6, 180.8), (-61.2, 142.8))  # Padre Hidalgo nuevo, acera oriente; termina en el boulevard
HP9 = Frente((20.07, 97.5), (33.5, 135.0))  # plazuela del puente, acera poniente; nace en el boulevard
_R08 = ((-234.35, 220.48), (-102.02, 148.66), (-93.15, 148.59), (-83.61, 150.47), (-75.15, 153.25), (-63.3, 159.6), (-34.55, 187.58))
BC8 = [Frente(a, b) for a, b in zip(_R08, _R08[1:])]  # boulevard y vuelta a Padre Hidalgo, acera norponiente
# boulevard_cabadas: boulevard, acera norte, al poniente del Puente Cabadas (refs/calles/17_boulevard, *_der).
CALLES_FACHADAS["boulevard_cabadas"] = {
    "Block_Ribera_09/1": (BC9, [
        ("TelefoniaAzul", [(0.02, 0), (5.5, 0), (5.5, 8), *_pasa(PH9, BC9, [(PH9.largo - 8, 0), (PH9.largo, 0)]), BC9.ud((-62.2, 140.95)), BC9.ud((-62.8, 137.2)), BC9.ud((-62.2, 130.9)), BC9.ud((-61.3, 128.7))]),
        ("NaturistaAmarilla", _rect(5.5, 8.9, 8)),
        ("BancoRojo", _rect(8.9, 16.8, 9)),
        ("BlancaVentanaAncha", _rect(16.8, 23.5, 9)),
        ("MosaicoRombos", _rect(23.5, 42.0, 10)),
        ("ArcosGuindas", _rect(42.0, 63.3, 10)),
        ("BardaBlancaPlazuela", [(63.3, 0), (BC9.largo, 0), BC9.ud((14.66, 94.2)), BC9.ud((16.6, 94.3)), BC9.ud((17.9, 94.9)), BC9.ud((19.07, 95.8)), *_pasa(HP9, BC9, [(0, 0), (8, 0)]), (63.3, 8)])]),
    "Block_Ribera_09/2": (HP9, [
        ("BardaPlazuela", _rect(8.0, 19.0, 5)),
        ("BlancoTerrazas", _rect(19.0, HP9.largo - 0.3, 9))]),
    "Block_Ribera_08/1": (BC8[0], [
        ("BardaGrisPoste", _rect(130.0, 134.0, 5)),
        ("BoutiqueCatalogo", _rect(134.0, 139.4, 8)),
        ("PinturasRoja", _rect(139.4, 144.8, 8)),
        ("ToldoVerdeBlanca", _cuna(144.8, BC8[0].largo - 0.02, 8, 0, 0.254))]),
    "Block_Ribera_08/2": (BC8[1], [("EmpenoJoyeria", _cuna(0.02, BC8[1].largo - 0.02, 8, 0.254, 0.099))]),
    "Block_Ribera_08/3": (BC8[2], [("VentanasRedondas", _cuna(0.02, BC8[2].largo - 0.02, 8, 0.099, 0.059))]),
    "Block_Ribera_08/4": (BC8[3], [("ZapateriaToldos", _cuna(0.02, BC8[3].largo - 0.02, 8, 0.059, 0.089))]),
    "Block_Ribera_08/5": (BC8[4], [("FarmaciaAzulBlanca", _cuna(0.02, BC8[4].largo - 0.02, 8, 0.089, 0.141))]),
    "Block_Ribera_08/6": (BC8[5], [
        ("EstambresMorada", _cuna(0.02, 11.0, 8, 0.141, 0)),
        ("PuestoSombreros", _rect(11.0, 24.0, 7)),
        ("EsteticaGris", _rect(24.0, 31.0, 7)),
        ("SemillasRoja", _rect(31.0, BC8[5].largo - 0.3, 6))]),
}
# boulevard_mercado: lo que faltaba del boulevard en la manzana 08 y el mercado junto al puente nuevo (29_ribera, series g y f).
SB8 = Frente((-218.7, 253.8), (-236.1, 227.6))  # calle entre las manzanas 05 y 08; termina en el boulevard
# margen del Lerma, orilla norte, mirando al norte (refs/calles/29_ribera, series a y d)
MR = [Frente(a, b) for a, b in zip(((-124.0, 285.5), (-57.1, 263.9), (-30.4, 260.6), (2.9, 261.2)), ((-57.1, 263.9), (-30.4, 260.6), (2.9, 261.2), (18.2, 258.8)))]
MO = [Frente((62.9, 251.3), (81.1, 248.4)), Frente((81.1, 248.4), (132.4, 247.2))]  # manzana 04
MS = [Frente((148.0, 245.8), (193.4, 239.4)), Frente((193.4, 239.4), (221.8, 232.5)), Frente((221.8, 232.5), (240.3, 224.1))]  # manzana 07
MZ = [Frente((256.8, 215.7), (279.2, 202.9)), Frente((279.2, 202.9), (299.4, 184.0)), Frente((299.4, 184.0), (325.9, 153.3))]  # manzana 11
AB1, AB3o = Frente((-136.8, 293.0), (-91.4, 351.4)), Frente((-80.6, 349.8), (-125.4, 292.3))  # Abasolo, aceras poniente y oriente
SL4, SL7 = Frente((137.0, 258.0), (155.8, 299.2)), Frente((165.5, 297.8), (144.6, 252.6))  # Silao
YU7, YU11 = Frente((246.4, 226.7), (265.7, 266.1)), Frente((274.7, 262.9), (254.7, 222.2))  # Yuriria
LER1 = Frente((-211.4, 315.3), (-142.4, 291.3))
# Hidalgo y Abasolo, orilla norte (series b y c)
HI3 = [Frente((25.6, 266.6), (44.6, 294.4)), Frente((44.6, 294.4), (46.6, 303.7))]
HI4 = [Frente((79.2, 321.2), (69.6, 306.3)), Frente((69.6, 306.3), (69.5, 298.0)), Frente((69.5, 298.0), (59.3, 256.9))]
HI2 = [Frente((50.8, 321.3), (54.3, 336.8)), Frente((54.3, 336.8), (65.8, 365.0))]
AB3, AB2 = Frente((43.7, 307.8), (-74.9, 351.5)), Frente((-66.4, 358.3), (44.2, 317.7))  # Abasolo, aceras sur y norte
PR2 = Frente((-34.4, 413.8), (-69.0, 365.5))  # Prolongación Abasolo, acera oriente; termina en Abasolo
CALLES_FACHADAS["boulevard_mercado"] = {
    "Block_Ribera_08/1": (BC8[0], [
        ("VerdeToldoEsquina", [(0.02, 0), (6.7, 0), (6.7, 8), *_pasa(SB8, BC8[0], [(SB8.largo - 8, 0), (SB8.largo, 0)]), BC8[0].ud((-236.9, 225.85)), BC8[0].ud((-236.6, 223.0)), BC8[0].ud((-235.5, 221.36))]),
        ("FerreteriaNaranja", _rect(6.7, 12.5, 8)),
        ("AzulTresPisos", _rect(12.5, 19.3, 8)),
        ("LocalesToldoRosa", _rect(19.3, 32.3, 7)),
        ("PortonEstacionamiento", _rect(32.3, 37.4, 5)),
        ("NovedadesLadrillo", _rect(37.4, 45, 8)),
        ("MuebleriaTejado", _rect(45, 59.5, 9)),
        ("MercadoRayado", _rect(59.5, 71, 7)),
        ("FarmaciaAnuncio", _rect(71, 82, 8)),
        ("AmarillaToldoPlanta", _rect(82, 91.2, 8)),
        ("MinitosAzul", _rect(91.2, 99, 7)),
        ("AzulLadrillo", _rect(99, 110, 8)),
        ("VerdeBalcones", _rect(110, 119.5, 8)),
        ("MueblesOcre", _rect(119.5, 130, 10))]),
    "Block_Ribera_09/1": (PH9, [
        ("MercadoTechado", _rect(0.3, 7, 6)),
        ("MercadoMuroAzul", _rect(7, 12, 6)),
        ("CallejonMercado", _rect(12, 14.8, 5)),
        ("NovedadesPuma", _rect(14.8, 22, 8)),
        ("NovedadesRotulo", _rect(22, 29, 8)),
        ("PersianaCafe", _rect(29, 35.5, 8)),
        ("VitrinaAzul", _rect(35.5, 46, 8))]),
}
# margen_rio: casas de la orilla norte del Lerma.
CALLES_FACHADAS["margen_rio"] = {
    "Block_Ribera_01/1": (LER1, [
        ("EscuelaAmarilla", [(56.0, 0), (LER1.largo, 0), LER1.ud((-140.6, 291.0)), LER1.ud((-138.7, 291.5)), *_pasa(AB1, LER1, [(0, 0), (20, 0)]), (56.0, 14)])]),
    "Block_Ribera_03/1": (MR[0], [
        ("LadrilloEsquina", [(0.02, 0), (8.3, 0), (8.3, 8), *_pasa(AB3o, MR[0], [(AB3o.largo - 8, 0), (AB3o.largo, 0)]), MR[0].ud((-126.1, 290.5)), MR[0].ud((-126.1, 288.6)), MR[0].ud((-125.4, 286.8))]),
        ("LaminaBlanca", _rect(8.3, 11.5, 8)),
        ("MentaChica", _rect(11.5, 15.2, 8)),
        ("PortonVerde", _rect(15.2, 19, 6)),
        ("GrisBarda", _rect(19, 23, 6)),
        ("LadrilloAmarillo", _rect(23, 26.5, 8)),
        ("PortonArboles", _rect(26.5, 33, 6)),
        ("AmarillaCastillo", _rect(33, 42.6, 8)),
        ("BardaPiedra", _rect(42.6, 50.5, 5)),
        ("CocheraBaja", _rect(50.5, 56.8, 7)),
        ("PalidaArcos", _rect(56.8, 65, 8)),
        ("PorcheGris", _cuna(65, MR[0].largo - 0.02, 6, 0, 0.095))]),
    "Block_Ribera_03/2": (MR[1], [
        ("RuinaTabique", _cuna(0.02, 10, 7, 0.095, 0)),
        ("VidrieriaTaller", _rect(10, 15.3, 8)),
        ("NaranjaTejadillo", _rect(15.3, 20.5, 8)),
        ("VerduleriaToldo", _cuna(20.5, MR[1].largo - 0.02, 8, 0, 0.071))]),
    "Block_Ribera_03/3": (MR[2], [
        ("CortinasVerdes", _cuna(0.02, 10.6, 8, 0.071, 0)),
        ("PuestoNaranja", _rect(10.6, 17, 8)),
        ("CasetaBlanca", _rect(17, 27, 6)),
        ("FarmaciasEscalinata", _cuna(27, MR[2].largo - 0.02, 8, 0, -0.087))]),
    "Block_Ribera_03/4": (MR[3], [
        ("MuroPuestos", [(0.02, 0), (MR[3].largo, 0), MR[3].ud((19.7, 259.1)), MR[3].ud((21.4, 260.1)), MR[3].ud((24.3, 263.8)), *_pasa(HI3[0], MR[3], [(0, 0), (4, 0)]), (0.02, 5)])]),
    "Block_Ribera_04/1": (MO[0], [
        ("LadrilloCocheras", _rect(6, 13.2, 8)),
        ("BodegaLadrillo", _cuna(13.2, MO[0].largo - 0.02, 8, 0, 0.067))]),
    "Block_Ribera_04/2": (MO[1], [
        ("BodegaPorton", _cuna(0.02, 17, 8, 0.067, 0)),
        ("JardinBarda", _rect(17, 23, 5)),
        ("VerdeLima", _rect(23, 26.5, 8)),
        ("AzulGrisPorche", _rect(26.5, 33, 8)),
        ("BlancaPatio", _rect(33, 40, 8)),
        ("NaranjaDosPisos", _rect(40, 47, 8)),
        ("LimaTabique", [(47, 0), (MO[1].largo, 0), MO[1].ud((135.2, 248.0)), MO[1].ud((136.6, 249.3)), MO[1].ud((137.4, 251.1)), MO[1].ud((137.5, 253.1)), MO[1].ud((136.6, 255.6)), *_pasa(SL4, MO[1], [(0, 0), (8, 0)]), (47, 8)])]),
    "Block_Ribera_07/1": (MS[0], [
        ("RosaTerraza", [(0.02, 0), (7, 0), (7, 8), *_pasa(SL7, MS[0], [(SL7.largo - 8, 0), (SL7.largo, 0)]), MS[0].ud((144.2, 250.7)), MS[0].ud((144.6, 248.9)), MS[0].ud((145.9, 246.9))]),
        ("AzulTendedero", _rect(7, 12.7, 8)),
        ("BardaRoja", _rect(12.7, 19.7, 6)),
        ("LimaBaja", _rect(19.7, 23, 8)),
        ("AzulPortezuela", _rect(23, 27, 8)),
        ("MentaArco", _rect(27, 34.5, 8)),
        ("NaranjaPatio", _rect(34.5, 41.6, 8)),
        ("VerdeLimon", _cuna(41.6, MS[0].largo - 0.02, 8, 0, -0.049))]),
    "Block_Ribera_07/2": (MS[1], [
        ("DuraznoReja", _cuna(0.02, 9, 8, -0.049, 0)),
        ("GrisVentanal", _rect(9, 16, 8)),
        ("NaranjaChica", _rect(16, 21, 8)),
        ("TabiqueBajo", _cuna(21, MS[1].largo - 0.02, 7, 0, -0.094))]),
    "Block_Ribera_07/3": (MS[2], [
        ("NaranjaAzulTerraza", _cuna(0.02, 7.5, 8, -0.094, 0)),
        ("TurquesaReja", _rect(7.5, 14, 8)),
        ("ConcretoCerveza", [(14, 0), (MS[2].largo, 0), MS[2].ud((242.2, 223.9)), MS[2].ud((243.6, 224.1)), MS[2].ud((245.3, 225.1)), *_pasa(YU7, MS[2], [(0, 0), (8, 0)]), (14, 8)])]),
    "Block_Ribera_11/1": (MZ[0], [
        ("TabiqueGrisEsquina", [(0.02, 0), (8, 0), (8, 8), *_pasa(YU11, MZ[0], [(YU11.largo - 8, 0), (YU11.largo, 0)]), MZ[0].ud((254.2, 220.3)), MZ[0].ud((254.5, 218.3)), MZ[0].ud((255.6, 216.6))]),
        ("CremaVentanaArco", _rect(8, 12.9, 8)),
        ("MentaDosPisos", _rect(12.9, 16.7, 8)),
        ("LilaBalcon", _rect(16.7, 21.1, 8)),
        ("DuraznoBalcon", _cuna(21.1, MZ[0].largo - 0.02, 8, 0, -0.117))]),
    "Block_Ribera_11/2": (MZ[1], [
        ("LadrilloRojoBajo", _cuna(0.02, 10, 8, -0.117, 0)),
        ("RejaPatioTabique", _rect(10, 17.6, 6)),
        ("BaldioVerde", _cuna(17.6, MZ[1].largo - 0.02, 6, 0, -0.053))]),
    "Block_Ribera_11/3": (MZ[2], [
        ("TejabanLamina", _cuna(0.02, 4.5, 7, -0.053, 0)),
        ("BeigeDosPisos", _rect(4.5, 8.7, 8)),
        ("AzulLadrilloAlto", _rect(8.7, 13.1, 8)),
        ("TabiquePintas", _rect(13.1, 19.8, 8)),
        ("PapasPorton", _rect(19.8, 24.2, 8)),
        ("CoralLamina", _rect(24.2, 30.8, 8)),
        ("TurquesaBarandal", _rect(30.8, 37.5, 8))]),
}
# hidalgo_norte: Hidalgo y Abasolo, al otro lado del puente.
CALLES_FACHADAS["hidalgo_norte"] = {
    "Block_Ribera_03/1": (HI3[0], [
        ("TelasBlanca", _rect(4, 9.5, 8)),
        ("TelasDos", _rect(9.5, 14.5, 8)),
        ("FarmaciaRosa", _rect(14.5, 20.5, 8)),
        ("VerdeZapateria", _cuna(20.5, HI3[0].largo - 0.02, 8, 0, 0.196))]),
    "Block_Ribera_03/2": (AB3, [
        ("BlancaRojaEsquina", [(0.02, 0), (9.5, 0), (9.5, 8), *_pasa(HI3[1], AB3, [(0, 0), (HI3[1].largo, 0)]), AB3.ud((45.6, 306.3))]),
        ("GrisBarandalBlanco", _rect(9.5, 17, 8)),
        ("BlancaBalconHiedra", _rect(17, 24.6, 8)),
        ("RuinaPiedra", _rect(24.6, 28.9, 6)),
        ("RosaTerrazaVidrio", _rect(28.9, 33.2, 8)),
        ("MentaLadrilloBajo", _rect(33.2, 37.6, 8)),
        ("DulceriaNaranja", _rect(37.6, 42.3, 8)),
        ("GrisArcoBalcon", _rect(42.3, 46.7, 8)),
        ("AmarillaAzulFlores", _rect(46.7, 55.6, 8)),
        ("ObraNegraRejas", _rect(55.6, 66, 8)),
        ("BardaMenta", _rect(66, 80.8, 5)),
        ("BardaLadrilloArbol", _rect(80.8, 89.3, 5)),
        ("GrisAmarillaDescarapelada", _rect(89.3, 97.1, 8)),
        ("NaranjaBalconBajo", _rect(97.1, 104.5, 8)),
        ("MentaRejaCelosia", _rect(104.5, 108.2, 8)),
        ("RosaBalconArco", _rect(108.2, 112.8, 8)),
        ("CremaBajaGastada", _rect(112.8, 116.3, 8)),
        ("AzulCelesteEsquina", [(116.3, 0), (AB3.largo, 0), AB3.ud((-77.8, 351.6)), AB3.ud((-79.1, 351.1)), *_pasa(AB3o, AB3, [(0, 0), (8, 0)]), (116.3, 8)])]),
    "Block_Ribera_02/1": (AB2, [
        ("CremaMentaCurva", [(0.02, 0), (4.5, 0), (4.5, 8), *_pasa(PR2, AB2, [(PR2.largo - 8, 0), (PR2.largo, 0)]), AB2.ud((-69.6, 363.7)), AB2.ud((-69.6, 362.3)), AB2.ud((-68.3, 359.7))]),
        ("NaranjaMacetas", _rect(4.5, 10.9, 8)),
        ("EsteticaTejas", _rect(10.9, 16.2, 8)),
        ("AmarillaBarandalAzul", _rect(16.2, 25, 8)),
        ("CremaBajaReja", _rect(25, 35.4, 8)),
        ("BlancaCocherita", _rect(35.4, 38.5, 8)),
        ("VerdeRopaBalcon", _rect(38.5, 43.5, 8)),
        ("VerdeBajaCelosia", _rect(43.5, 50, 8)),
        ("LadrilloSinPintar", _rect(50, 56, 8)),
        ("NaranjaCafeArco", _rect(56, 59.2, 8)),
        ("VerdePetroleoBalcon", _rect(59.2, 64, 8)),
        ("TerracotaBarandal", _rect(64, 72.3, 8)),
        ("LadrilloAltoDoble", _rect(72.3, 81.2, 8)),
        ("CafeBarandalBlanco", _rect(81.2, 90.6, 8)),
        ("BlancaToldoAzul", _rect(90.6, 95.8, 8)),
        ("BardaTabiqueObra", _rect(95.8, 102, 5)),
        ("ConsultorioGris", _rect(102, 109.5, 8)),
        ("FarmaciaLaPaloma", [(109.5, 0), (AB2.largo, 0), AB2.ud((47.1, 317.6)), AB2.ud((49.3, 318.7)), *_pasa(HI2[0], AB2, [(0, 0), (7.5, 0)]), (109.5, 8)])]),
    "Block_Ribera_02/2": (HI2[0], [
        ("BlancaVentanasReja", _cuna(7.5, HI2[0].largo - 0.02, 8, 0, -0.083))]),
    "Block_Ribera_02/3": (HI2[1], [
        ("PortalMeson", _cuna(0.02, 7, 8, -0.083, 0)),
        ("BeigeAltaPuestos", _rect(7, 19, 9)),
        ("AbarrotesValadez", _rect(19, 30, 8))]),
    "Block_Ribera_04/1": (HI4[0], [
        ("BirrieriaEsquina", _rect(0.02, 9, 8)),
        ("AmarillaVentanasCorridas", _cuna(9, HI4[0].largo - 0.02, 8, 0, 0.288))]),
    "Block_Ribera_04/2": (HI4[1], [
        ("TorreCristal", _cuna(0.02, HI4[1].largo - 0.02, 8, 0.288, -0.116))]),
    "Block_Ribera_04/3": (HI4[2], [
        ("BlancaDespacho", _cuna(0.02, 6, 8, -0.116, 0)),
        ("ToldosAmarillos", _rect(6, 16, 8)),
        ("BlancaAntojitos", _rect(16, 21, 8)),
        ("CarniceriaSolar", _rect(21, 28, 8)),
        ("FarmaciaAzulAmarilla", _rect(28, 34, 8)),
        ("LavanderiaPuente", [(34, 0), (HI4[2].largo, 0), HI4[2].ud((59.4, 255.0)), HI4[2].ud((60.2, 253.2)), HI4[2].ud((61.2, 252.2)), *_pasa(MO[0], HI4[2], [(0, 0), (6, 0)]), (34, 8)])]),
}
PATIOS = [(JE, [(43.1, -4), (59, -4), (59.2, 1.0), (55.9, 1.6), (55.6, 0), (43.1, 0)]), (ASE, _rect(80.5, 106.8, 3.2)), (ASE, [(106.8, 0), (113.64, 0.04), (116.46, 0.91), (118.1, 2.78), (118.63, 5.2), (118.5, 9.5), (115.4, 9.5), (115.4, 3.2), (106.8, 3.2)]), (PCB, _rect(21.4, 29.9, 2.2)), (PMS, _rect(0, PMS.largo, 4)), (PME, _rect(0, PME.largo, 4))]  # entre la banqueta y un edificio remetido: el piso lo pone el edificio
# Ancho de banqueta de cada calle, postes de "no estacionarse" y postes de luz (frente, u), en el filo de la banqueta.
BANQUETA = {"hidalgo": 1.7, "mariano_silva": 1.5, "pedro_chavolla": 1.7, "presidencia": 1.7, "aquiles_serdan": 1.7, "morelos": 1.7, "25_de_julio": 1.6, "benito_juarez": 1.7, "melchor_ocampo_sur": 1.7, "riva_palacio": 1.5, "hidalgo_2": 1.7, "nicolas_bravo": 1.5, "guillermo_prieto": 1.5, "20_de_noviembre": 1.5, "16_de_septiembre": 1.5, "justo_mendoza": 1.5, "boulevard": 1.7, "madero": 1.5, "nicolas_bravo_ote": 1.5, "riva_palacio_ote": 1.5, "pedro_chavolla_ote": 1.5, "eje_cavadas": 1.5, "riva_palacio_3": 1.5, "cuauhtemoc": 1.5, "zaragoza": 1.5, "melgar_escobedo": 1.5, "boulevard_ote": 1.5, "boulevard_sur": 1.5, "boulevard_norte": 1.5, "boulevard_cabadas": 1.5, "boulevard_mercado": 1.5, "margen_rio": 1.5, "hidalgo_norte": 1.5}
SENALES = {"boulevard_mercado": [(BC8[0], 45.0)], "margen_rio": [(MR[1], 20.5)], "hidalgo_norte": [(AB3, 37.6), (AB2, 64.0)], "boulevard_cabadas": [(BC9, 42.0), (BC8[4], 6.0)], "boulevard_norte": [(BN[0], 24.5), (BN[7], 8.0), (BN[11], 24.0)], "boulevard_sur": [(BV3a, 36.0), (BV3a, 89.6)], "boulevard_ote": [(BV1, 18.0), (BVd[2], 7.2)], "melgar_escobedo": [(AM4, 39.8), (AM6, 47.9), (ES6, 28.5), (ES8, 29.8)], "zaragoza": [(ZA8, 18.7), (ZA5, 14.5), (ZA3, 13.4), (ZA9, 25.4), (ZA10, 22.5), (ZA7b, 24.0)], "cuauhtemoc": [(CU3, 32.5), (CU3b, 36.0), (CU5b, 29.8), (CU5a, 31.9)], "riva_palacio_3": [(RN1, 35.0), (RS3, 28.2), (RN1b, 36.0)], "pedro_chavolla_ote": [(PN2, 32.4), (PC2, 18.8)], "eje_cavadas": [(EO2, 22.6), (EE1, 27.6), (EE5, 28.8), (EO4, 36.4), (EE6, 26.0)], "nicolas_bravo_ote": [(NO2, 22.8), (NO4, 14.2), (NO6, 27.4)], "riva_palacio_ote": [(RN2, 37.6), (RS2, 59.4)], "madero": [(MDE, 25.4), (MJN, 38.0)], "boulevard": [(BVM, 54.0), (BVB, 14.0), (PZF, 5.5)], "justo_mendoza": [(NJW, 28.5)], "16_de_septiembre": [(NJE, 22.8), (NEE, 36.9), (HVP, 40.6)], "20_de_noviembre": [(NVN, 20.5), (NVS, 39.6), (NVB, 54.5), (NVM, 17.2)], "guillermo_prieto": [(GPE, 12.0), (GPW, 72.4), (GPC, 17.0)], "nicolas_bravo": [(NBO, 34.8), (NBE, 17.5), (NBS, 52.8), (NBV, 18.6)], "hidalgo_2": [(HDE, 23.4), (HDE, 45.0), (HDE, 83.5), (HDW, 34.0), (HDW, 77.8), (HSE, 15.6), (HSW, 20.6)], "riva_palacio": [(RPN, 35.0), (RPS, 37.0)], "melchor_ocampo_sur": [(MOW, 25.2), (MOW, 46.4), (MOE, 20.8)], "hidalgo": [(HA, 12.0), (HA, 45.5), (HB, 9.4), (HB, 27.6), (HB, 43.0)], "mariano_silva": [(MSA, 30.0)], "pedro_chavolla": [(PCC, 15.5), (PCC, 34.0), (PCB, 31.0)], "benito_juarez": [(BJS, 5.0), (BJS, 48.0), (BJO, 4.0), (BJN, 31.6)], "25_de_julio": [(JB, 14.8), (JE, 29.5), (JO, 20.5)]}
POSTES = {"boulevard_mercado": [(BC8[0], 19.3), (BC8[0], 59.5), (BC8[0], 99.0), (PH9, 22.0)], "margen_rio": [(MR[0], 33.0), (MR[1], 10.0), (MO[1], 17.0), (MS[0], 12.7), (MS[1], 16.0), (MZ[1], 10.0), (MZ[2], 19.8)], "hidalgo_norte": [(AB3, 24.6), (AB3, 55.6), (AB3, 89.3), (AB2, 35.4), (AB2, 95.8), (HI4[2], 16.0)], "boulevard_cabadas": [(BC9, 23.5), (BC9, 41.0), (BC9, 63.3), (BC8[0], 134.0), (BC8[5], 13.0)], "boulevard_norte": [(BN[7], 17.0), (BN[11], 31.0), (BN[11], 62.7), (BN[11], 95.0), (BN[11], 119.0)], "boulevard_sur": [(BV3a, 24.0), (BV3a, 61.0), (BV3a, 97.5), (BV3a, 129.2)], "boulevard_ote": [(BV1, 23.8), (BVd[3], 6.6), (BVd[0], 5.6)], "melgar_escobedo": [(AM4, 54.2), (AM6, 28.7), (AM6, 61.0), (ES6, 43.7), (ES8, 40.4)], "zaragoza": [(ZA8, 38.7), (ZA5, 23.6), (ZA3, 17.0), (ZA3b, 14.2), (ZA10, 31.0), (ZA7a, 24.3)], "cuauhtemoc": [(CU3, 14.5), (CU3, 58.0), (CU3b, 10.6), (CU5b, 42.6), (CU5a, 6.0)], "riva_palacio_3": [(RN1, 20.4), (RN1b, 3.6), (RN1b, 28.4), (RS3, 33.8), (RS5, 24.4)], "pedro_chavolla_ote": [], "eje_cavadas": [(EE1, 14.4), (EE1, 45.0), (EE5, 10.8), (EE5, 46.0), (EE5, 70.4), (EE6, 4.2), (EE6, 36.4), (EO2, 6.9), (EO4, 46.2)], "nicolas_bravo_ote": [(NO4, 4.4), (NO6, 16.0), (NO6, 37.4), (NO8, 10.8)], "riva_palacio_ote": [(RN2, 62.6), (RS2, 22.0), (RS2, 72.4)], "madero": [(MDW, 24.0), (MJN, 30.5)], "boulevard": [(BVM, 22.0), (BVM, 45.0), (BVM, 68.0), (BVM, 92.0), (BVM, 116.0), (BVM, 139.0), (BVB, 33.0), (BVB, 59.0)], "justo_mendoza": [(JWB, 19.2), (NJW, 14.0)], "16_de_septiembre": [(NJE, 16.4), (NEE, 24.3), (NEE, 55.6), (HVP, 61.2)], "20_de_noviembre": [(NVB, 20.0), (NVS, 31.0), (NVB, 83.9), (NVM, 0.5)], "guillermo_prieto": [(GPE, 31.0), (GPE, 60.6), (GPC, 25.0)], "nicolas_bravo": [(NBO, 36.5), (NBE, 4.0), (NBS, 55.5), (NBS, 24.6)], "hidalgo_2": [(HDE, 37.6), (HDE, 87.3), (HDW, 15.2), (HDW, 60.5), (HSW, 4.0)], "riva_palacio": [(RPS, 8.0), (RPS, 33.0)], "melchor_ocampo_sur": [(MOW, 15.6), (MOW, 33.4), (MOW, 53.0)], "benito_juarez": [(BJN, 6.0), (BJN, 32.5), (BJN, 59.0)], "mariano_silva": [(MSB, 2.0), (MSB, 14.2), (MSB, 33.6), (MSB, 52.6)], "pedro_chavolla": [(PCA, 10.6), (PCA, 29.7), (PCA, 48.4), (PCB, 21.6)]}

_plantas = [f.planta(q) for c in CALLES_FACHADAS.values() for f, l in c.values() for _, q in l] + [f.planta(q) for f, q in PATIOS]
PREDIOS_TODOS = unary_union([PREDIOS, *[p.buffer(0.01, join_style="mitre") for p in _plantas]]).buffer(0.05, join_style="mitre").buffer(-0.05, join_style="mitre")


def hacer_fachadas(M, tabla=None, banqueta=None, senales=None, postes=None, carpeta=None):
    """Escribe datos/calle_<nombre>.json de cada calle de fachadas: sitios, plantas, guarnición pintada y postes.
    M: preparar_mapa (zonas 1-3, tablas de este módulo) o preparar_sector (zonas 4-5, tablas de calles_sector.py)."""
    tabla, banqueta = CALLES_FACHADAS if tabla is None else tabla, BANQUETA if banqueta is None else banqueta
    senales, postes, carpeta = SENALES if senales is None else senales, POSTES if postes is None else postes, M.AQUI if carpeta is None else carpeta
    alto = lambda p: float(M.terreno([p[0]], [p[1]])[0])
    giro = lambda f: round(math.atan2(f.dentro[0], -f.dentro[1]), 5)
    for calle, manzanas in tabla.items():
        sal = {"nombre": calle, "negocios": [], "banqueta": banqueta[calle], "senales": [], "postes": [], "guarnicion": []}
        bandas = []
        for tramo, (f, lista) in manzanas.items():
            manzana = tramo.split("/")[0]
            b = next(m for m in M.MANZANAS if m.contains(Point(f.p(f.largo / 2, 1.0))))
            for nombre, q in lista:
                fuera = f.planta(q).difference(b.buffer(0.15)).area
                if fuera > 3.0:  # recorta contra la manzana, conservando la fachada como primera arista
                    q = _recortar_planta(f, q, b)
                    fuera = f.planta(q).difference(b.buffer(0.15)).area
                if fuera > 0.3:
                    print("  OJO:", nombre, "se sale de la manzana", round(fuera, 2), "m2")
                u0 = q[0][0]
                y0 = alto(f.p(u0))
                sal["negocios"].append(dict(nombre=nombre, manzana=manzana, tramo=tramo, patio=min(d for _, d in q), p=M.g3(*f.p(u0), y0), yaw=giro(f),
                                            ancho=round(q[1][0] - u0, 3), sube=round(alto(f.p(q[1][0])) - y0, 3), planta=[[round(u - u0, 3), round(d, 3)] for u, d in q],
                                            piso=[round(alto(f.p(u, d)) - y0, 3) for u, d in q]))
            bandas.append(f.planta([(1, -0.9), (f.largo - 1, -0.9), (f.largo - 1, -2.4), (1, -2.4)]))
        sal["origen"] = sal["negocios"][0]["p"]
        banda = M.BORDE.intersection(unary_union(bandas))
        for lista in ({} if banda.is_empty else M.cortar(banda, M.bisel, (1, 1, 1))).values():
            for v, _ in lista:
                for tri in v.reshape(-1, 3, 3):
                    sal["guarnicion"].append([[round(float(k), 3) for k in p] for p in tri])
        for clave, sitios, entra in (("senales", senales, 0.48 if calle == "hidalgo" else 0.18), ("postes", postes, 0.2)):
            for f, u in sitios.get(calle, []):
                q = f.p(u, entra - banqueta[calle])
                sal[clave].append(dict(p=M.g3(*q, alto(q)), yaw=giro(f)))
        json.dump(sal, open(carpeta + f"calle_{calle}.json", "w"))
        print("calle", calle, len(sal["negocios"]), "fachadas, desnivel máximo", max(abs(k) for n in sal["negocios"] for k in n["piso"]), "guarnición", len(sal["guarnicion"]))


def _recortar_planta(f, q, manzana):
    g = f.planta(q).intersection(manzana.buffer(0.05))
    g = max(getattr(g, "geoms", [g]), key=lambda k: k.area).simplify(0.05)
    ud = [f.ud(p) for p in g.exterior.coords[:-1]]
    area = lambda v: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(v, v[1:] + v[:1]))
    if (area(ud) > 0) != (area(q) > 0):
        ud.reverse()
    i = min(range(len(ud)), key=lambda k: math.dist(ud[k], q[0]))
    ud = ud[i:] + ud[:i]
    ud[0] = q[0]
    ud[1] = (q[1][0], 0.0) if abs(ud[1][1]) < 0.3 else ud[1]
    return [(round(u, 3), round(d, 3)) for u, d in ud]


def recortar(predio):
    """Lo que queda del predio genérico detrás de los negocios modelados."""
    g = predio.difference(PREDIOS_TODOS).buffer(-0.15).buffer(0.15, join_style="mitre")
    return max((p for p in getattr(g, "geoms", [g]) if not p.is_empty), key=lambda p: p.area, default=Polygon())


def hacer_calles(M):
    """Escribe datos/calle_plaza_1.json. M: módulo preparar_mapa, con el relieve y las capas del suelo."""
    alto = lambda p: float(M.terreno([p[0]], [p[1]])[0])
    g3 = M.g3
    sal = {"nombre": "plaza_1", "negocios": [], "muebles": []}
    for nombre, f, q in NEGOCIOS:
        u0 = 0.0 if nombre in ("Esquina", "Cortina") else q[0][0]
        a, b = f.p(u0), f.p(q[1][0])
        y0, y1 = alto(a), alto(b)
        # Frente del módulo hacia -Z: su giro en Y lleva -Z a la calle.
        fuera = -f.dentro
        sal["negocios"].append(dict(nombre=nombre, p=g3(*a, y0), yaw=round(math.atan2(-fuera[0], fuera[1]), 5), ancho=round(q[1][0] - u0, 3), sube=round(y1 - y0, 3), planta=[[round(u - u0, 3), round(d, 3)] for u, d in q]))
    # ---- plataforma nivelada de la fuente: rasante con la calle por el sur, dos peldaños por el norte
    t, w = A.t, -A.dentro
    en = lambda s, k: tuple(FUENTE + t * s + w * k)
    # (s = hacia el sur, k = hacia el Santuario) desde el centro de la fuente; ochavada por el norte.
    planta = [(-4.3, -0.9), (-2.2, -3.25), (3.6, -3.25), (3.6, 3.25), (-2.2, 3.25), (-4.3, 0.9)]
    yp = alto(en(3.6, 0)) + 0.02
    giro = round(math.atan2(-w[0], w[1]), 5)
    sal["fuente"] = dict(p=g3(*FUENTE, yp), yaw=giro, planta=planta, baja=[round(alto(en(*q)) - yp, 3) for q in planta], laureles=[[3.0, -2.7, 0.0], [3.0, 2.7, 0.0], [-6.2, 1.9, round(alto(en(-6.2, 1.9)) - yp, 3)]])
    # ---- suelo
    libre = CALLE.difference(PREDIOS).difference(M.SANTUARIO).difference(M.ATRIO_IGLESIA).difference(M.ESCALINATA_IGLESIA)
    plano, canto = libre.intersection(M.SUELO), libre.intersection(M.BORDE)
    plat = Polygon([en(*q) for q in planta])
    L = 62.0
    cinta = lambda f, a, b, k0, k1: f.planta([(a, -k0), (b, -k0), (b, -k1), (a, -k1)])
    bandas = [cinta(A, -1, L, 4.75, 5.2), cinta(A, -1, L, 8.6, 9.0), cinta(A, -0.5, 0.5, -1, 12)]
    bandas += [cinta(A, u, u + 0.45, -4, 14) for u in np.arange(8.4, 50, 8.4)]
    centros = [A.p(u, -6.9) for u in np.arange(4.6, 46, 8.4)]
    aros = [Point(c).buffer(1.6, 14).difference(Point(c).buffer(1.32, 14)) for c in centros] + [Point(c).buffer(0.5, 10).difference(Point(c).buffer(0.26, 10)) for c in centros]
    banqueta = cinta(B, -0.2, 22, -6, 2.1)
    guarnicion = cinta(B, -0.2, 22, 2.1, 2.35)
    capas, usado = [], plat.buffer(-0.05)
    for tipo, g, color in (("losa", banqueta, (0.86, 0.85, 0.84)), ("losa", guarnicion, (1.22, 1.18, 1.1)), ("losa", unary_union(aros), (0.8, 0.82, 0.86)), ("losa", unary_union(bandas), (0.7, 0.73, 0.78)), ("adoquin", CALLE, (1, 1, 1))):
        capas.append((tipo, plano.intersection(g).difference(usado), color, M.terreno))
        usado = unary_union([usado, g])
    capas.append(("losa", canto, (1.22, 1.18, 1.1), M.bisel))
    sal["suelo"] = {"losa": [], "adoquin": []}
    for tipo, g, color, f in capas:
        for lista in M.cortar(g, f, color).values():
            for v, _ in lista:
                for tri in v.reshape(-1, 3, 3):
                    uw = [A.uw((p[0], -p[2])) for p in tri]
                    sal["suelo"][tipo].append([[round(float(k), 3) for k in p] + [round(c, 3) for c in q] for p, q in zip(tri, uw)] + [list(color)])
    sal["colision"] = []
    for g, f in ((plano, M.terreno), (canto, M.bisel)):
        for lista in M.cortar(g, f, (1, 1, 1)).values():
            sal["colision"] += [[[round(float(k), 3) for k in p] for p in tri] for v, _ in lista for tri in v.reshape(-1, 3, 3)]
    # ---- mobiliario
    def pon(tipo, p, **k):
        sal["muebles"].append(dict(tipo=tipo, p=g3(*p, alto(p)), yaw=giro, **k))
    for arbol, u, k, largo, ancho in JARDINERAS:
        pon("jardinera", A.p(u, -k), arbol=arbol, largo=largo, ancho=ancho)
    for u, k in BOTES:
        pon("bote", A.p(u, -k))
    pon("gabinete", A.p(GABINETE[0], -GABINETE[1]))
    pon("telefono", B.p(TELEFONO_B[0], -TELEFONO_B[1]))
    json.dump(sal, open(M.AQUI + "calle_plaza_1.json", "w"))
    # ---- nadie camina contra el mobiliario
    r = M.SALIDA["red_banquetas"]
    q = [(p[0], -p[2]) for p in r["puntos"]]
    e = r["enlaces"]
    red = unary_union([LineString([q[e[i]], q[e[i + 1]]]) for i in range(0, len(e), 2) if Point(q[e[i]]).distance(CALLE) < 5])
    print("calle plaza_1:", {k: len(v) for k, v in sal["suelo"].items()}, "negocios", len(NEGOCIOS), "área", round(plano.area), "plataforma a la red", round(plat.distance(red), 2), "predios a la red", round(PREDIOS.distance(red), 2))
    for m in sal["muebles"]:
        radio = math.hypot(m.get("largo", 0.6), m.get("ancho", 0.6)) / 2
        giro_ = box(-m.get("ancho", 0.6) / 2, -m.get("largo", 0.6) / 2, m.get("ancho", 0.6) / 2, m.get("largo", 0.6) / 2)
        g = shapely.affinity.translate(shapely.affinity.rotate(giro_, math.degrees(math.atan2(t[1], t[0])) - 90, origin=(0, 0)), m["p"][0], -m["p"][2])
        print("  ", m["tipo"], m.get("arbol", ""), "a", round(g.distance(red), 2), "m de la ruta de peatones")


# ---------------------------------------------------------------- explanada: suelo de toda la plaza
# Contorno amplio: se recorta con las manzanas, y termina en las bocas de las calles y en el asfalto.
CASCO = Polygon([(-292, -46), (-292, 51.4), (-279.2, 51.4), (-240, 60), (-198.5, 58.5), (-184.9, 53.2), (-180, 53), (-173.6, 45.6), (-160, 44), (-99, -32), (-92, -44), (-104, -68), (-150, -50), (-199.8, -23.8), A.p(0), (-209, -23), (-225, -26), (-262, -24)])
GARZA, BICENTENARIO, QUIOSCO = Point(-219.0, 23.1), Point(-118.8, -43.9), Point(-177.3, 2.1)
EJE = np.array([0.88560695, -0.4644355])  # dirección del portal sur: las hiladas van paralelas
TROZO = 42.0  # lado de cada pieza del suelo: Mobile admite 8 luces por malla


def explanada(M):
    """Suelo plano y cantos de la plaza, sin edificios (salvo 2 m bajo las fachadas), atrio ni calles ya vestidas."""
    # En la esquina roja y en la vuelta de la escalinata la manzana llega más afuera que la obra.
    dentro = unary_union(M.MANZANAS).buffer(-2.0).difference(M.ESCALINATA.buffer(3)).difference(Point(-197, -21).buffer(9))
    return CASCO.difference(dentro).difference(M.SANTUARIO).difference(M.ATRIO).difference(M.ESCALINATA.buffer(-3.2)).difference(PREDIOS).difference(CALLE.difference(M.ESCALINATA))


def franjas_explanada(M):
    """[(línea, ancho, cerrada)] de las franjas de piedra gris."""
    parque, sal = M.PARQUE, []
    sal.append((parque.buffer(4.0, quad_segs=10).exterior, 1.0, True))
    for c, r, ancho in ((GARZA, 6.5, 0.75), (BICENTENARIO, 6.1, 0.75), (QUIOSCO, 8.2, 0.75)):
        sal.append((c.buffer(r, 24).exterior, ancho, True))
    for r in (19.0, 33.0, 47.0):  # grandes arcos del lado poniente, en torno a la fuente
        arco = [(GARZA.x + r * math.cos(a), GARZA.y + r * math.sin(a)) for a in np.linspace(math.radians(135), math.radians(245), int(r * 1.6))]
        sal.append((LineString(arco), 1.0, False))
    # Travesaños de los dos andadores, perpendiculares a los portales.
    for P in M.PORTALES:
        for s in np.arange(9.7, P.largo - 4, 18.0):
            l = LineString([P.punto(s, 0.2), P.punto(s, 40)]).difference(parque.buffer(4.45))
            l = min((g for g in getattr(l, "geoms", [l]) if not g.is_empty), key=lambda g: g.distance(Point(P.punto(s, 0))))
            if l.length < 16:
                sal.append((l, 0.75, False))
    return sal


def hacer_explanada(M):
    """Escribe datos/calle_explanada.json: triángulos con su (u, v) en metros, por trozo y material."""
    zona = explanada(M)
    plano, canto = zona.intersection(M.SUELO), zona.intersection(M.BORDE)
    plaza = json.load(open(M.AQUI + "plaza.json"))
    o = plaza["origen"]
    # Bajo los prados y las fuentes el suelo no se ve: solo lleva colisión.
    tapado = [Polygon([(p[0] + o[0], -(p[2] + o[2])) for p in a]).buffer(-0.35) for a in plaza["jardines"]]
    tapado += [GARZA.buffer(4.6), BICENTENARIO.buffer(4.6), QUIOSCO.buffer(5.6)]
    visto = plano.difference(unary_union(tapado))
    ruido = lambda x, n: 0.5 + 0.22 * math.sin(x * 0.21 + 1.3 * math.sin(n * 0.13)) + 0.18 * math.sin(n * 0.27 + 2.1 * math.sin(x * 0.09)) + 0.1 * math.sin((x + n) * 0.71)
    F = np.array([0.4644355, 0.88560695])
    trozos = {}

    def pon(tipo, g, altura, color, uv, varia=0.0):
        for lista in M.cortar(g, altura, color).values():
            for v, _ in lista:
                for tri in v.reshape(-1, 3, 3):
                    q = [(p[0], -p[2]) for p in tri]
                    c = np.mean(q, 0)
                    k = f"{int(c[0] // TROZO) + 10}_{int(c[1] // TROZO) + 10}"
                    tonos = [[round(x * (1 - varia * ruido(*p)), 3) for x in color] for p in q]
                    trozos.setdefault(k, {}).setdefault(tipo, []).append([[round(float(x), 3) for x in p] + [round(float(x), 3) for x in w] for p, w in zip(tri, uv(q))] + [tonos])
    recto = lambda q: [(float(np.dot(p, EJE)), float(np.dot(p, F))) for p in q]
    usado = Polygon()
    for linea, ancho, cerrada in franjas_explanada(M):
        linea = linea.segmentize(1.5)
        banda = linea.buffer(ancho / 2, cap_style="flat", join_style="round") if not cerrada else unary_union([linea.buffer(ancho / 2, quad_segs=8)])
        L = linea.length
        # Sillares de 50 × 25 cm que siguen la curva; en las cerradas caben un número entero de veces.
        esc = round(L / 2.5) * 2.5 / L if cerrada else 1.0

        def uv(q, linea=linea, L=L, esc=esc, cerrada=cerrada, ancho=ancho):
            sal = []
            for p in q:
                s = linea.project(Point(p))
                a, b = linea.interpolate(max(0, s - 0.05)), linea.interpolate(min(L, s + 0.05))
                lado = (b.x - a.x) * (p[1] - a.y) - (b.y - a.y) * (p[0] - a.x)
                sal.append([s, math.copysign(Point(p).distance(linea), lado) + ancho / 2])
            if cerrada and max(s for s, _ in sal) - min(s for s, _ in sal) > L / 2:
                sal = [[s + L if s < L / 2 else s, w] for s, w in sal]
            return [(2 * s * esc, 2 * w) for s, w in sal]
        pon("losa", visto.intersection(banda).difference(usado), M.terreno, (0.52, 0.55, 0.59), uv, 0.2)
        usado = usado.union(banda)
    pon("explanada", visto.difference(usado), M.terreno, (1.0, 1.0, 1.0), recto, 0.26)
    pon("losa", canto, M.bisel, (1.0, 0.97, 0.92), recto)
    colision = []
    for g, f in ((plano, M.terreno), (canto, M.bisel)):
        for lista in M.cortar(g, f, (1, 1, 1)).values():
            colision += [[[round(float(k), 3) for k in p] for p in tri] for v, _ in lista for tri in v.reshape(-1, 3, 3)]
    json.dump(dict(nombre="explanada", origen=o, trozos=trozos, colision=colision), open(M.AQUI + "calle_explanada.json", "w"))
    print("explanada:", round(plano.area), "m2,", len(trozos), "trozos,", {t: sum(len(k.get(t, [])) for k in trozos.values()) for t in ("explanada", "losa")}, "triángulos, colisión", len(colision))


# ---------------------------------------------------------------- teatro: foro, escuela, terraza y monumento
# Referencias: refs/teatro. La terraza y su escalinata van con el atrio del Santuario (preparar_mapa.py -> plaza.json).
F_ESCUELA = Frente((-241.9, -3.1), (-263.6, 7.6))  # muro de piedra, del Santuario a la esquina poniente
TERRAZA_FONDO = 3.2  # fondo de la terraza en la esquina poniente
ASTA = np.array((-245.4, 14.4))
MONUMENTO = np.array((-279.3, 10.0))
CUBOS = [(-268.9, 30.9), (-271.9, 24.6)]  # laureles podados en cubo, detrás del foro
PALMA = F_ESCUELA.p(F_ESCUELA.largo - 0.9, -TERRAZA_FONDO - 0.5)
ARBOLES_TEATRO = [(-242.2, 4.2, 1.35), (-247.2, 5.7, 1.6), (-252.2, 7.1, 1.5), (-257.6, 7.0, 1.45)]  # x, n, tamaño
FAROLAS_TEATRO = [(-244.7, 5.0), (-249.8, 6.5), (-255.4, 5.7)]


def estorbos_teatro():
    return [Point(ASTA).buffer(3.4), Point(MONUMENTO).buffer(2.4)]


def claros_jardin():
    return [Point(MONUMENTO).buffer(2.4), *[Point(q).buffer(0.9) for q in CUBOS]]


def hacer_teatro(M):
    """Escribe datos/calle_teatro.json: sitios, giros y cotas del piso alrededor de cada pieza."""
    g3 = M.g3
    alto = lambda x, n: float(M.terreno([x], [n])[0])
    giro = lambda fuera: round(math.atan2(-fuera[0], fuera[1]), 5)
    sal = {"nombre": "teatro"}
    # Foro: origen en el centro del piso del escenario; a = metros a la derecha de quien lo mira, b = hacia el fondo.
    der, fondo = np.array([M.TE_U[0], M.TE_U[1]]), -np.array(M.TE_W)
    en = lambda a, b: tuple(M.TE_C + der * a + fondo * b)
    y = max(alto(*en(a, b)) for a in (-5.4, 5.4) for b in (-3.5, 3.5)) + 1.3
    sal["foro"] = dict(p=g3(*M.TE_C, y), yaw=giro(M.TE_W), piso={"%g,%g" % (a, b): round(alto(*en(a, b)) - y, 3) for a in (-7, 0, 7) for b in (-4, 0, 4)})
    # Escuela: origen en la esquina con el Santuario, al nivel de la terraza. planta en (u, d).
    f = F_ESCUELA
    libre = max(M.polis(M.ESCUELA.difference(M.SANTUARIO.buffer(0.1))), key=lambda g: g.area)
    planta = [(u, -w) for u, w in (f.uw(q) for q in list(shapely.geometry.polygon.orient(libre.simplify(0.1), -1).exterior.coords)[:-1])]
    lado = Frente(f.b, (-279.4, -22.8))
    sal["escuela"] = dict(p=g3(*f.a, M.Y_ATRIO), yaw=giro(-f.dentro), ancho=round(f.largo, 3), planta=[[round(a, 3), round(b, 3)] for a, b in planta], lado=[[round(k, 3) for k in (f.uw(q)[0], -f.uw(q)[1])] for q in (lado.a, lado.b)],
                          piso_lado=[round(alto(*lado.p(s, -0.3)) - M.Y_ATRIO, 3) for s in np.linspace(0, lado.largo, 8)])
    yaw = giro(-f.dentro)
    y = max(alto(*(ASTA + np.array(q))) for q in ((-2, -2), (2, -2), (2, 2), (-2, 2))) + 0.1
    sal["asta"] = dict(p=g3(*ASTA, y), yaw=yaw, baja=round(min(alto(*(ASTA + np.array(q))) for q in ((-3, -3), (3, -3), (3, 3), (-3, 3))) - y, 3))
    sal["monumento"] = dict(p=g3(*MONUMENTO, alto(*MONUMENTO) + 0.3), yaw=giro(np.array(M.TE_W)))
    sal["cubos"] = [g3(*q, alto(*q) + 0.3) for q in CUBOS]
    sal["arboles"] = [[*g3(x, n, M.Y_ATRIO), k] for x, n, k in ARBOLES_TEATRO]
    sal["palma"] = dict(p=g3(*PALMA, M.Y_ATRIO), yaw=yaw)
    json.dump(sal, open(M.AQUI + "calle_teatro.json", "w"))
    print("teatro:", sal["foro"], sal["asta"], "escuela", sal["escuela"])
