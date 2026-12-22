"""Calles de fachadas del sector 05_04 (zonas 4 y 5): lotes 34-59 de docs/SECTOR_05_04_PROGRESS.md.

Mismo formato que CALLES_FACHADAS de calles.py, pero sobre las manzanas de preparar_sector.py
(Block_Poniente_NN, Block_SantaAna_NN). preparar_sector.py recorta con PREDIOS los volúmenes genéricos y
escribe datos/calle_<nombre>.json; después todo sigue igual: build_calle_<nombre>.py (Blender) →
importar_calle.py → place_calle.gd -- <nombre> → validar_calle.gd -- <nombre>.
Plano del mapa: (x, n) con n = norte. En cada frente: u = a lo largo de la fachada (izquierda a derecha
de quien la mira) y d = hacia dentro del predio.
"""
from shapely.ops import unary_union

from calles import Frente, _rect  # noqa: F401  (las recetas de cada lote los usan)

# {calle: {tramo: (frente, [(nombre, planta en (u, d))])}}; tramo = "Block_Poniente_02" o "Block_Poniente_02/2".
CALLES = {}
# Huecos entre la banqueta y un edificio remetido: (frente, planta en (u, d)).
PATIOS = []
BANQUETA = {}
SENALES = {}
POSTES = {}


def tramo(f, lista, fondo=10.0, antes=(), despues=()):
    """Edificios seguidos de un frente: lista = [(nombre, u final)] (el último llega al final del frente; un tercer
    valor cambia su fondo). `antes` / `despues`: vértices de la esquina redondeada de la manzana que quedan antes de
    f.a o después de f.b, en orden de recorrido; los toma el primer o el último edificio, para que no queden cuñas
    de predio genérico en la esquina."""
    sal, u0 = [], 0.02 if not antes else 0.0
    for i, (nombre, u1, *k) in enumerate(lista):
        d = k[0] if k else fondo
        u1 = f.largo - (0.0 if despues else 0.02) if i == len(lista) - 1 else u1
        planta = [(u0, 0), (u1, 0)]
        if i == len(lista) - 1 and despues:
            ud = [f.ud(p) for p in despues]
            planta += [q for q in ud if q[1] < d] + [(max(ud[-1][0], u1), d)]
        else:
            planta.append((u1, d))
        if i == 0 and antes:
            ud = [f.ud(p) for p in antes]
            lejos = ud[0][0] if ud[0][1] > 0.6 * d else min(ud[0][0], u0)  # el lado de la otra calle, a la altura del fondo
            planta += [(lejos, d)] + [q for q in ud if q[1] < d]
        else:
            planta.append((u0, d))
        sal.append((nombre, [(round(u, 3), round(w, 3)) for u, w in planta]))
        u0 = u1
    return sal


# ------------------------------------------------------------------ lote 34: Blvd. Lázaro Cárdenas poniente
# Del límite del Centro (x ≈ -326) al puente de Juárez (n = 500). refs/calles/34_boulevard_poniente (a00-a37; izq =
# acera sur/poniente, der = acera norte/oriente). Entre P04 y P03 está el jardín de La Purísima (sin edificios).
# Acera sur y poniente, del Centro hacia el puente:
B11 = [Frente((-326.6, 254.5), (-346.4, 268.4)), Frente((-346.4, 268.4), (-366.5, 277.2))]
B10 = Frente((-394.3, 280.4), (-418.1, 281.5))
B09 = [Frente((-436.9, 282.6), (-485.2, 286.0)), Frente((-485.2, 286.0), (-506.3, 291.6))]
_p06 = ((-524.9, 306.4), (-529.4, 310.7), (-537.4, 324.1), (-540.8, 336.9), (-543.1, 349.9), (-550.7, 432.5))
B06 = [Frente(a, b) for a, b in zip(_p06, _p06[1:])]
B02 = [Frente((-552.6, 451.4), (-554.7, 469.5)), Frente((-554.7, 469.5), (-558.5, 492.0))]
# Acera norte y oriente:
B04a = [Frente((-358.6, 298.3), (-339.1, 291.5)), Frente((-339.1, 291.5), (-311.4, 272.4))]
B08 = Frente((-394.2, 304.3), (-379.7, 303.1))
B04b = Frente((-424.9, 304.1), (-417.5, 304.4))
B03 = Frente((-528.8, 460.7), (-523.1, 394.1))
B04c = Frente((-534.9, 500.0), (-531.0, 479.2))
_P08 = [(-376.8, 304.8), (-376.5, 310.8), (-389.0, 325.7), (-404.9, 319.8), (-406.9, 316.0), (-406.4, 313.6), (-401.0, 305.5), (-398.7, 304.4)]  # tras B08.b, en orden
CALLES["boulevard_poniente"] = {
    "Block_Poniente_11": (B11[0], tramo(B11[0], [("TorreAzulejo", 11.0, 12), ("CentroCapacitacion", 17.0), ("AbarrotesSiSabe", 24.2)])),
    "Block_Poniente_11/2": (B11[1], tramo(B11[1], [("PapeleriaArcoiris", 5.5), ("AmarillaBalcones", 10.5), ("CasaDelPintor", 18.0), ("EsteticaRosa", 0)], fondo=9, despues=[(-368.4, 277.1)])),
    "Block_Poniente_10": (B10, tramo(B10, [("GlosaEsquina", 5.5), ("RosaToldo", 9.5), ("PlasticosLaPiedad", 15.5), ("FerreteriaMural", 20.0), ("RosticeriaBeige", 0)], antes=[(-392.5, 279.7)], despues=[(-420.0, 281.0)])),
    "Block_Poniente_09": (B09[0], tramo(B09[0], [("BoutiqueEsquina", 6.0), ("PlasticosAzul", 11.0), ("RosaTresPisos", 17.0), ("PiedraGris", 22.0), ("AbogadosBlanca", 27.0), ("BellezaMorada", 31.0), ("LadrilloGimnasio", 42.0, 14), ("TorreMedica", 0, 14)], antes=[(-432.7, 279.7), (-434.2, 281.6)])),
    "Block_Poniente_09/2": (B09[1], tramo(B09[1], [("FarmaciaRoja", 6.0), ("CocheraCiber", 11.5), ("TacosCochera", 15.5), ("MotosAmarilla", 0)], despues=[(-509.8, 294.1), (-512.2, 294.6)])),
    "Block_Poniente_06": (B06[0], tramo(B06[0], [("OftalmologiaEsquina", 0)], antes=[(-523.9, 303.7)])),
    "Block_Poniente_06/2": (B06[1], tramo(B06[1], [("TiendaLoco", 8.0), ("Perfumeria", 11.5), ("CelularesAzul", 0)])),
    "Block_Poniente_06/3": (B06[2], tramo(B06[2], [("ElectronicaPiedra", 8.0), ("BlancaPuente", 0)])),
    "Block_Poniente_06/4": (B06[3], tramo(B06[3], [("TorreNegra", 7.0), ("PizzasAmarilla", 0)])),
    "Block_Poniente_06/5": (B06[4], tramo(B06[4], [("ConsultorioDental", 7.0), ("GrisTresPisos", 12.0), ("MinisuperSolar", 19.0), ("PaqueteriaBlanca", 24.0), ("Cerrajeria", 28.0), ("DentistaVerde", 33.0), ("AmarillaCortina", 38.0), ("SalmonBalcones", 45.0), ("BlancaTinaco", 51.0), ("TallerMotos", 60.0), ("Importaciones", 66.0), ("PapeleriaVerde", 72.0), ("BlancaEsquinaBaja", 0)], despues=[(-551.4, 434.2)])),
    "Block_Poniente_02": (B02[0], tramo(B02[0], [("MotosEsquina", 7.0), ("AmarillaAzul", 10.5), ("TiendaExclusiva", 0)], antes=[(-553.4, 448.0), (-552.8, 449.4)])),
    "Block_Poniente_02/2": (B02[1], tramo(B02[1], [("BeigeCochera", 6.0), ("BeigeTresPisos", 10.0), ("SalmonCuatro", 15.0), ("BlancaTorre", 19.0), ("FerreteriaEsquina", 0)], despues=[(-560.3, 494.3)])),
    "Block_Poniente_04": (B04a[0], tramo(B04a[0], [("MolinoVerde", 4.0), ("ChristopherCeleste", 9.0), ("HotelAzul", 16.0), ("PortonGris", 0)], antes=[(-361.6, 301.4), (-360.3, 299.3)])),
    "Block_Poniente_04/2": (B04a[1], tramo(B04a[1], [("GrisDosPisos", 6.0), ("MuebleriaBlanca", 14.0), ("HidraulicaArboles", 21.0), ("LadrilloTresPisos", 27.0), ("FuneralesTorre", 0)])),
    "Block_Poniente_04/3": (B04b, tramo(B04b, [("InstitutoParque", 0)], despues=[(-415.5, 305.6)])),
    "Block_Poniente_04/4": (B04c, tramo(B04c, [("TallerLona", 7.0, 9.6), ("LadrilloObra", 14.0), ("BlancaPatio", 0)], antes=[(-525.0, 500.0)], despues=[(-529.8, 477.1)])),
    "Block_Poniente_08": (B08, [("UniformesMorada", [(0.0, 0.0), (round(B08.largo, 3), 0.0)] + [tuple(round(k, 3) for k in B08.ud(p)) for p in _P08])]),  # ocupa la manzana entera
    "Block_Poniente_03": (B03, tramo(B03, [("FarmaciaEsquina", 6.5), ("HotelArcos", 15.5, 14), ("TiendaEden", 20.0), ("BlancaLadrillo", 25.0), ("Distribuidora", 31.0), ("PiedraTresPisos", 37.0), ("NexHub", 46.0), ("Fiestas", 50.0), ("MuebleriaAzul", 60.0), ("FarmaciaAzulEsquina", 0)], antes=[(-526.9, 465.0), (-528.4, 463.1)], despues=[(-522.3, 391.8), (-520.6, 390.1)])),
}
BANQUETA["boulevard_poniente"] = 2.4

# ------------------------------------------------------------------ lote 35: Blvd. Lázaro Cárdenas oriente y sur
# Salida a la carretera México 37, de Río Balsas al límite sur del sector. refs/calles/35_boulevard_oriente (b00-b33,
# rumbo al sur: izq = acera oriente, der = acera poniente). Naves, talleres, llanteras, bardas y terrenos cercados.
_f = lambda pts: [Frente(a, b) for a, b in zip(pts, pts[1:])]
C25 = Frente((326.8, -128.4), (332.7, -159.5))
C50 = _f(((338.9, -190.2), (339.4, -196.5), (339.6, -209.0), (339.1, -222.8), (337.5, -236.8), (333.2, -254.5), (320.1, -280.4), (307.5, -301.9),
          (299.7, -318.2), (295.7, -328.3), (293.3, -344.3), (289.9, -371.8), (287.0, -419.5), (283.0, -439.5), (278.0, -451.5), (267.0, -471.4),
          (251.4, -489.8), (240.8, -500.0)))
C37 = _f(((289.7, -274.3), (294.8, -264.5), (305.3, -242.7), (308.9, -226.3), (308.1, -193.3), (303.1, -159.9), (299.8, -144.6)))
C49 = _f(((248.7, -448.8), (252.2, -442.8), (256.2, -427.7), (260.0, -381.4), (261.9, -350.4), (264.6, -331.2), (269.2, -315.9), (274.0, -303.9), (279.5, -293.5)))
C61 = Frente((225.1, -477.6), (234.8, -468.7))
_lado = {  # acera oriente (P50) del norte al sur, un tramo por recta
    0: [("Herreria", 0)], 1: [("CasaRosaBalaustres", 7.0), ("CasaAzulBalaustres", 0)], 2: [("LlantasRines", 7.0), ("LadrilloAzul", 0)],
    3: [("TallerMecanico", 7.0), ("Refaccionaria", 0)], 4: [("ObraGris", 10.0), ("Carpinteria", 0)],
    5: [("CercoMadera", 8.0), ("LlanteraMural", 20.0), ("CobertizoLamina", 0)], 6: [("NaveGris", 8.0), ("SalonVidrio", 0, 16)],
    7: [("BardaNegra", 0)], 8: [("LoteArboles", 0)], 9: [("CobertizoMadera", 0)], 10: [("TerrenoRenta", 0)],
    11: [("TerrenoRentaSur", 16.0), ("NaveMuebles", 34.0, 14), ("BardaArboles", 0)], 12: [("MariscosBarco", 10.0), ("LadrilloAlto", 0)],
    13: [("SalonArcos", 0)], 14: [("SalonArcosSur", 12.0), ("BardaVerde", 0)], 15: [("BardaRosa", 12.0), ("AutoElectrico", 0)], 16: [("TallerSur", 0)]}
CALLES["boulevard_oriente"] = {
    "Block_Poniente_25": (C25, tramo(C25, [("NaveCerveza", 14.0, 16), ("BodegaAbarrotes", 22.0, 14), ("CasaNaranja", 27.0), ("EsquinaCurva", 0)],
                                     antes=[(328.3, -127.5)], despues=[(333.4, -161.3), (334.8, -162.7)])),
    **{f"Block_Poniente_50{'/' + str(i + 1) if i else ''}": (C50[i], tramo(C50[i], l, antes=[(339.3, -188.3)] if i == 0 else ())) for i, l in _lado.items()},
    "Block_Poniente_37": (C37[0], tramo(C37[0], [("NaveMateriales", 0, 14)], antes=[(287.2, -276.6), (288.8, -275.5)])),
    "Block_Poniente_37/2": (C37[1], tramo(C37[1], [("NaveMaterialesNorte", 14.0, 14), ("NaveTelefono", 0, 12)])),
    "Block_Poniente_37/3": (C37[2], tramo(C37[2], [("BardaPintada", 0)])),
    "Block_Poniente_37/4": (C37[3], tramo(C37[3], [("BardaPintadaNorte", 22.0), ("PanelesNegros", 0, 12)])),
    "Block_Poniente_37/5": (C37[4], tramo(C37[4], [("VidrioBlanco", 9.0), ("TiendaAgro", 27.0, 14), ("ForrajesLocal", 0)])),
    "Block_Poniente_37/6": (C37[5], tramo(C37[5], [("CasaArbolada", 8.0), ("BlancaNorte", 0)])),
    "Block_Poniente_49": (C49[0], tramo(C49[0], [("PinturasEsquina", 0)], antes=[(247.1, -449.9)])),
    "Block_Poniente_49/2": (C49[1], tramo(C49[1], [("PinturasMural", 8.0), ("CasaRejas", 0)])),
    "Block_Poniente_49/3": (C49[2], tramo(C49[2], [("CasaDosPisos", 8.0), ("PortonNegro", 14.0), ("BlancaLarga", 24.0), ("BardaLote", 34.0), ("CasaArcos", 0)])),
    "Block_Poniente_49/4": (C49[3], tramo(C49[3], [("MecanicoAmarillo", 6.0), ("BardaGris", 12.0), ("DistribuidorBajio", 24.0, 12), ("TallerRojo", 0)])),
    "Block_Poniente_49/5": (C49[4], tramo(C49[4], [("AccesoriosPremium", 7.0), ("Mofles", 14.0), ("BlancaUnPiso", 0)])),
    "Block_Poniente_49/6": (C49[5], tramo(C49[5], [("NaveAzul", 0, 14)])),
    "Block_Poniente_49/7": (C49[6], tramo(C49[6], [("OficinasGris", 0, 12)])),
    "Block_Poniente_49/8": (C49[7], tramo(C49[7], [("OficinasGrisNorte", 0, 12)], despues=[(279.9, -291.6)])),
    "Block_Poniente_61": (C61, tramo(C61, [("FarmaciaCarretera", 0)], antes=[(222.4, -478.6)], despues=[(235.9, -467.1)])),
}
BANQUETA["boulevard_oriente"] = 2.4

_plantas = [f.planta(q) for c in CALLES.values() for f, l in c.values() for _, q in l] + [f.planta(q) for f, q in PATIOS]
PREDIOS = unary_union([p.buffer(0.01, join_style="mitre") for p in _plantas]).buffer(0.05, join_style="mitre").buffer(-0.05, join_style="mitre")


def recortar(predio):
    """Lo que queda del predio genérico detrás de los edificios modelados (todos los trozos); el mismo objeto si no lo toca."""
    if PREDIOS.is_empty or not predio.intersects(PREDIOS.buffer(-0.2)):
        return predio
    return predio.difference(PREDIOS).buffer(-0.15).buffer(0.15, join_style="mitre")
