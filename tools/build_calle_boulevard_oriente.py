"""Calle boulevard_oriente (lote 35): Blvd. Lázaro Cárdenas, salida a la carretera México 37, de Río Balsas al límite sur
del sector. Referencias: refs/calles/35_boulevard_oriente.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_oriente.py [-- SalonVidrio ...]

Manzanas Block_Poniente_25, 37, 49, 50 y 61 (zona 4). Orilla de carretera: naves, talleres, llanteras, bardas pintadas,
terrenos cercados y algún salón de fiestas. Fichas de tools/fachadas_sector.py. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_sector import *

CALLE = "boulevard_oriente"
usar(CALLE)
AJUSTE["piso_max"] = 0.3  # la acera poniente sube hacia dentro de las manzanas

W = ANCHO
CONCRETO, ARENA_C, VERDE_M, AZUL_SINSA = (0.6, 0.58, 0.55), (0.78, 0.7, 0.58), (0.34, 0.52, 0.36), (0.1, 0.22, 0.6)
CARRETERA = (0.55, 0.12, 0.1)
RENTA = (0.88, 0.88, 0.86)


def lonas(u0, u1, y, texto="SE RENTA", color=RENTA, tinta=CARRETERA):
    """Fila de lonas iguales colgadas de la malla."""
    k = max(1, round((u1 - u0) / 2.6))
    w = (u1 - u0) / k
    return [R(u0 + i * w + 0.08, u0 + (i + 1) * w - 0.08, y, y + 0.9, color, (texto, 0.5, 0.32, tinta, NEGRITA, w - 0.5), d=0.12) for i in range(k)]


def pinta(u0, u1, y0, y1, fondo, texto, tinta=BLANCA):
    """Anuncio pintado sobre la barda."""
    return R(u0, u1, y0, y1, fondo, (texto, 0.5, (y1 - y0) * 0.5, tinta, NEGRITA, (u1 - u0) * 0.8), d=0.02)


RECETAS = {
    # ---------------------------------------------------------------- Block_Poniente_25 (acera oriente, de Río Balsas)
    "NaveCerveza": nave("NaveCerveza", BLANCO_H, 7.6, "gga", ("DISTRIBUIDORA DEL BAJÍO", AZUL_R, BLANCA),
                        extra=[espectacular(1.0, W["NaveCerveza"] - 1.0, 5.0, BLANCO_H, "DISTRIBUIDOR AUTORIZADO", AZUL_R)]),
    "BodegaAbarrotes": nave("BodegaAbarrotes", BLANCO_H, 6.2, "ag", ("ABARROTES LA LOMA", ROJO_L, BLANCA),
                            extra=[M(0.0, W["BodegaAbarrotes"], 3.6, 4.0, 0.3, AZUL_R)], toldo=ROJO_L),
    "CasaNaranja": comercio("CasaNaranja", (0.86, 0.55, 0.32), 2, "cp", None, "pares", extra=[tejado(0.2, 4.8, 2.6, 1.0)[0]]),
    "EsquinaCurva": comercio("EsquinaCurva", (0.72, 0.76, 0.72), 4, "ac", ("CARNITAS", ROJO_L, BLANCA), "pares", balcon=BLANCA,
                             extra=[volado(0, W["EsquinaCurva"], 3.3, 0.3, 0.9, BLANCO_H)]),
    # ---------------------------------------------------------------- Block_Poniente_50 (acera oriente, del norte al sur)
    "Herreria": comercio("Herreria", (0.8, 0.78, 0.74), 1, "na", ("TALLER DE HERRERÍA", (0.55, 0.42, 0.3), BLANCA), top=4.2,
                         extra=[tejado(0.2, W["Herreria"] - 0.2, 3.62, 1.4)[0], vertical(W["Herreria"] - 0.6, 3.6, 6.8, (0.85, 0.85, 0.8), "H", ROJA)]),
    "CasaRosaBalaustres": comercio("CasaRosaBalaustres", (0.82, 0.66, 0.68), 2, "pr", None, "pares", balcon=BLANCO_H,
                                   extra=[Tejas(0.1, W["CasaRosaBalaustres"] - 0.1, 3.0, 0.5, 0.35)]),
    "CasaAzulBalaustres": comercio("CasaAzulBalaustres", (0.42, 0.56, 0.78), 2, "cp", ("LLANTAS Y RINES", NEGRO_T, AMAR_F), "pares", balcon=BLANCO_H),
    "LlantasRines": comercio("LlantasRines", (0.5, 0.56, 0.7), 2, "aa", ("VULCANIZADORA", NARANJA, BLANCA), "pares",
                             extra=[vertical(0.5, 2.6, 6.6, NARANJA, "V")]),
    "LadrilloAzul": comercio("LadrilloAzul", (0.3, 0.5, 0.82), 2, "rc", None, "nada", extra=[Ladrillo(0.1, W["LadrilloAzul"] - 0.1, 3.6, 6.4), *vent([(2.0, 4.0)], 4.4, 5.8)]),
    "TallerMecanico": comercio("TallerMecanico", BLANCO_H, 2, "gp", ("TALLER MECÁNICO", BLANCA, AZUL_R), "pares"),
    "Refaccionaria": comercio("Refaccionaria", GRIS_P, 2, "cc", ("REFACCIONARIA", BLANCA, ROJO_L), "nada", extra=[Ladrillo(0.1, W["Refaccionaria"] - 0.1, 3.6, 6.4)]),
    "ObraGris": comercio("ObraGris", CONCRETO, 2, "ccvc", ("TACOS   CARPINTERÍA", (0.85, 0.82, 0.75), ROJA), "nada",
                         extra=[*vent([(1.0, 2.8), (4.0, 5.8), (7.0, 8.8)], 4.4, 6.0)]),
    "Carpinteria": comercio("Carpinteria", CONCRETO, 2, "cpc", ("SEGUROS", BLANCA, AZUL_R), "nada", extra=[*vent([(1.0, 2.8), (5.0, 6.8)], 4.4, 6.0)]),
    "CercoMadera": barda("CercoMadera", (0.48, 0.38, 0.26), 2.6, extra=[copa(2.0, 351, 2.6, 2.2), copa(5.6, 352, 2.8, 2.4)]),
    "LlanteraMural": nave("LlanteraMural", (0.85, 0.5, 0.2), 5.4, "aaa", ("LLANTERA", (0.25, 0.55, 0.3), AMAR_F),
                          extra=[Mural(0.3, W["LlanteraMural"] - 0.3, 3.7, 5.0, (0.85, 0.5, 0.2), [AMAR_F, (0.2, 0.45, 0.75), (0.75, 0.2, 0.5)], 35),
                                 *tejado(0.2, W["LlanteraMural"] - 0.2, 2.5, 2.2)]),
    "CobertizoLamina": nave("CobertizoLamina", GRIS_P, 6.0, "aa", None, extra=[*tejado(0.2, W["CobertizoLamina"] - 0.2, 3.4, 2.6)]),
    "NaveGris": nave("NaveGris", (0.74, 0.74, 0.72), 8.0, "g", None),
    "SalonVidrio": comercio("SalonVidrio", BLANCO_H, 3, "vvpvv", ("FERRETERÍA Y MATERIALES", (0.85, 0.86, 0.9), AZUL_R), "vidrio", top=11.4,
                            extra=[R(1.0, 6.0, 9.0, 10.6, VIDRIO_V, ("GRAN SALÓN", 0.5, 0.7, BLANCA, NEGRITA, 4.4), d=0.06), Seto(0.3, W["SalonVidrio"] - 0.3, 0.0, 0.8, 0.5, 9)]),
    "BardaNegra": barda("BardaNegra", (0.18, 0.18, 0.2), 3.0, extra=[copa(W["BardaNegra"] - 3.0, 353, 3.4, 2.8)]),
    "LoteArboles": terreno("LoteArboles", extra=[copa(3.0, 354, 3.0, 3.0), copa(7.5, 355, 3.4, 3.0)]),
    "CobertizoMadera": comercio("CobertizoMadera", (0.48, 0.36, 0.24), 2, "aa", ("MADERERÍA", (0.85, 0.8, 0.62), (0.4, 0.25, 0.1)), "nada",
                                extra=[*tejado(0.4, 7.0, 2.4, 1.8)]),
    "TerrenoRenta": terreno("TerrenoRenta", extra=lonas(0.3, W["TerrenoRenta"] - 0.3, 3.0)),
    "TerrenoRentaSur": terreno("TerrenoRentaSur", extra=lonas(0.3, W["TerrenoRentaSur"] - 0.3, 3.0)),
    "NaveMuebles": nave("NaveMuebles", (0.36, 0.36, 0.38), 5.0, "aaaa", None, extra=lonas(0.3, W["NaveMuebles"] - 0.3, 4.0)),
    "BardaArboles": barda("BardaArboles", (0.72, 0.68, 0.62), 2.2, extra=[copa(2.5, 356, 2.6, 2.6), copa(6.5, 357, 2.8, 2.8), copa(10.8, 358, 2.6, 2.6)]),
    "MariscosBarco": comercio("MariscosBarco", BLANCO_H, 1, "vpv", ("MARISCOS EL BARCO", (0.15, 0.3, 0.6), BLANCA), top=4.2,
                              extra=[espectacular(1.0, 5.0, 4.6, BLANCO_H, "MARISCOS", ROJA)]),
    "LadrilloAlto": comercio("LadrilloAlto", LADR, 3, "cc", None, "nada", extra=[Ladrillo(0.1, W["LadrilloAlto"] - 0.1, 0.0, 9.6), *vent([(1.0, 2.6), (6.0, 7.6)], 7.4, 8.8)]),
    "SalonArcos": comercio("SalonArcos", (0.9, 0.88, 0.84), 2, "cpc", ("SALÓN DE EVENTOS", BLANCA, (0.15, 0.45, 0.25)), "nada", top=7.4,
                           zocalo=(1.1, (0.55, 0.12, 0.1)), extra=[*vent([(1.4, 2.6), (4.0, 5.2), (7.6, 8.8), (10.2, 11.4)], 4.0, 6.2),
                                                                  M(0.0, W["SalonArcos"], 1.1, 1.25, 0.03, (0.15, 0.45, 0.25))]),
    "SalonArcosSur": comercio("SalonArcosSur", (0.9, 0.88, 0.84), 2, "pc", None, "nada", top=7.4, zocalo=(1.1, (0.55, 0.12, 0.1)),
                              extra=[*vent([(1.4, 2.6), (4.0, 5.2)], 4.0, 6.2), M(0.0, W["SalonArcosSur"], 1.1, 1.25, 0.03, (0.15, 0.45, 0.25)),
                                     copa(8.0, 359, 2.6, 2.4)]),
    "BardaVerde": barda("BardaVerde", (0.86, 0.84, 0.8), 2.8, extra=[M(0.0, W["BardaVerde"], 0.0, 1.0, 0.03, (0.55, 0.12, 0.1)), copa(3.0, 360, 2.8, 2.6), copa(7.6, 361, 3.0, 2.6)]),
    "BardaRosa": barda("BardaRosa", (0.84, 0.8, 0.74), 2.8, puerta=(1.0, 2.2, negra), extra=[copa(6.0, 362, 3.0, 3.0)]),
    "AutoElectrico": comercio("AutoElectrico", (0.86, 0.84, 0.8), 1, "aca", ("AUTO ELÉCTRICO", AZUL_R, BLANCA), top=4.0,
                              extra=[pinta(0.4, 4.4, 0.3, 1.0, (0.86, 0.84, 0.8), "INYECTORES", AZUL_R)]),
    "TallerSur": comercio("TallerSur", (0.8, 0.78, 0.72), 1, "ac", ("MECÁNICO", ROJO_L, BLANCA), top=4.0),
    # ---------------------------------------------------------------- Block_Poniente_37 (acera poniente, del sur al norte)
    "NaveMateriales": nave("NaveMateriales", AZUL_SINSA, 7.4, "vav", ("MATERIALES Y ACABADOS", AZUL_SINSA, BLANCA), lamina=AZUL_SINSA,
                           extra=[espectacular(0.8, W["NaveMateriales"] - 0.8, 5.0, (0.85, 0.85, 0.88), "ACABADOS", AZUL_SINSA)]),
    "NaveMaterialesNorte": nave("NaveMaterialesNorte", AZUL_SINSA, 7.4, "cgc", ("PISOS Y AZULEJOS", AZUL_SINSA, BLANCA), lamina=AZUL_SINSA,
                                extra=[espectacular(1.0, W["NaveMaterialesNorte"] - 1.0, 5.0, (0.86, 0.3, 0.3), "OFERTAS")]),
    "NaveTelefono": nave("NaveTelefono", BLANCO_H, 6.2, "gc", None, extra=[pinta(0.5, W["NaveTelefono"] - 0.5, 3.8, 5.4, BLANCO_H, "FORRAJES", ROJA)]),
    "BardaPintada": barda("BardaPintada", BLANCO_H, 2.8, extra=[pinta(0.6, 8.0, 0.4, 2.4, BLANCO_H, "FORRAJES", ROJA), pinta(9.0, W["BardaPintada"] - 0.6, 0.4, 2.4, BLANCO_H, "ALIMENTO", AZUL_R)]),
    "BardaPintadaNorte": barda("BardaPintadaNorte", BLANCO_H, 2.8, extra=[pinta(0.6, 10.0, 0.4, 2.4, BLANCO_H, "SEMILLAS", ROJA),
                                                                          pinta(11.0, W["BardaPintadaNorte"] - 0.6, 0.4, 2.4, BLANCO_H, "GRANOS DEL BAJÍO", ROJA)]),
    "PanelesNegros": comercio("PanelesNegros", BLANCO_H, 3, "vp", ("OFICINAS", BLANCA, NEGRO_T), "nada", top=10.4,
                              extra=[M(0.6, W["PanelesNegros"] - 0.6, 4.0, 10.2, 0.08, (0.12, 0.12, 0.13), "vidrio")]),
    "VidrioBlanco": comercio("VidrioBlanco", BLANCO_H, 3, "vc", None, "vidrio", top=10.0),
    "TiendaAgro": comercio("TiendaAgro", BLANCO_H, 3, "vvav", ("ALIMENTOS BALANCEADOS", ROJO_L, BLANCA), "nada", top=10.6,
                           extra=[R(W["TiendaAgro"] - 4.8, W["TiendaAgro"] - 0.8, 7.6, 10.0, ROJO_L, ("GRANJA", 0.5, 0.8, BLANCA, NEGRITA, 3.4), d=0.08)]),
    "ForrajesLocal": comercio("ForrajesLocal", BLANCO_H, 2, "vc", ("FORRAJERA", ROJO_L, BLANCA), "pares"),
    "CasaArbolada": comercio("CasaArbolada", HUESO, 2, "cp", None, "pares", extra=[copa(4.0, 363, 2.6, 2.6)]),
    "BlancaNorte": comercio("BlancaNorte", BLANCO_H, 2, "ac", ("ABARROTES", AZUL_M, BLANCA), "pares"),
    # ---------------------------------------------------------------- Block_Poniente_49 (acera poniente, del sur al norte)
    "PinturasEsquina": comercio("PinturasEsquina", BLANCO_H, 2, "vv", ("PINTURAS", AZUL_R, BLANCA), "corrida", toldo=AZUL_M),
    "PinturasMural": comercio("PinturasMural", BLANCO_H, 1, "ac", None, top=4.2,
                              extra=[Mural(0.2, W["PinturasMural"] - 0.2, 0.3, 3.6, BLANCO_H, [ROSA_F, (0.2, 0.5, 0.85), AMAR_F], 36)]),
    "CasaRejas": comercio("CasaRejas", (0.86, 0.8, 0.7), 2, "gp", None, "pares"),
    "CasaDosPisos": comercio("CasaDosPisos", (0.78, 0.82, 0.86), 2, "pc", None, "pares", balcon=(0.2, 0.2, 0.22)),
    "PortonNegro": barda("PortonNegro", (0.82, 0.8, 0.76), 3.0, puerta=(0.5, W["PortonNegro"] - 0.5, negra)),
    "BlancaLarga": comercio("BlancaLarga", BLANCO_H, 1, "cpc", None, top=4.0, extra=[copa(5.0, 364, 2.6, 2.6)]),
    "BardaLote": barda("BardaLote", (0.74, 0.7, 0.64), 2.4, extra=[copa(3.0, 365, 3.0, 3.0), copa(7.4, 366, 3.2, 2.8)]),
    "CasaArcos": comercio("CasaArcos", CREMA, 2, "gpc", None, "pares", balcon=BLANCO_H, extra=[copa(10.0, 367, 2.8, 2.6)]),
    "MecanicoAmarillo": comercio("MecanicoAmarillo", AMAR_F, 1, "a", ("MECÁNICO", ROJO_L, BLANCA), top=4.0),
    "BardaGris": barda("BardaGris", GRIS_M, 2.8, puerta=(0.6, 5.4, lamina)),
    "DistribuidorBajio": comercio("DistribuidorBajio", BLANCO_H, 2, "vpv", ("DISTRIBUIDOR LOCAL AUTORIZADO", AZUL_R, BLANCA), "corrida",
                                  extra=[M(0.0, W["DistribuidorBajio"], 6.2, 6.9, 0.2, AZUL_R)]),
    "TallerRojo": comercio("TallerRojo", (0.7, 0.2, 0.16), 1, "aa", ("ACUMULADORES", BLANCA, ROJO_L), top=4.4),
    "AccesoriosPremium": comercio("AccesoriosPremium", NEGRO_T, 1, "a", ("ACCESORIOS", ROJO_L, BLANCA), top=4.4),
    "Mofles": comercio("Mofles", (0.86, 0.84, 0.8), 2, "ac", ("MOFLES Y RADIADORES", BLANCA, ROJO_L), "pares", extra=[espectacular(0.6, W["Mofles"] - 0.6, 6.8, ROJO_L, "MOFLES")]),
    "BlancaUnPiso": comercio("BlancaUnPiso", BLANCO_H, 1, "cp", None, top=3.9),
    "NaveAzul": nave("NaveAzul", (0.16, 0.3, 0.62), 7.0, "agv", ("REFACCIONES DIÉSEL", (0.16, 0.3, 0.62), BLANCA), lamina=(0.16, 0.3, 0.62)),
    "OficinasGris": comercio("OficinasGris", (0.62, 0.64, 0.68), 4, "ggv", ("CENTRO DE DISTRIBUCIÓN", (0.62, 0.64, 0.68), NEGRO_T), "corrida", top=13.0),
    "OficinasGrisNorte": comercio("OficinasGrisNorte", (0.62, 0.64, 0.68), 4, "gv", None, "corrida", top=13.0,
                                  extra=[espectacular(1.0, W["OficinasGrisNorte"] - 1.0, 13.4, (0.86, 0.6, 0.1), "TRANSPORTES", AZUL_R)]),
    # ---------------------------------------------------------------- Block_Poniente_61
    "FarmaciaCarretera": comercio("FarmaciaCarretera", BLANCO_H, 2, "vvp", ("FARMACIA DEL AHORRO POPULAR", AZUL_R, BLANCA), "corrida", toldo=AZUL_M,
                                  extra=[espectacular(1.0, W["FarmaciaCarretera"] - 1.0, 7.4, (0.35, 0.15, 0.5), "ENERGÍA", BLANCA)]),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle(CALLE).construir(RECETAS)
