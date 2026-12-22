"""Calle boulevard_poniente (lote 34): Blvd. Lázaro Cárdenas, del Centro al puente de Juárez. Referencias: refs/calles/34_boulevard_poniente.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_poniente.py [-- TorreNegra ...]

Manzanas Block_Poniente_02, 03, 04, 06, 08, 09, 10 y 11 (zona 4). Franja comercial de 1 a 7 pisos: cada edificio es una
ficha (`comercio`): locales de la planta baja, rótulo, pisos con ventanas, vidrio corrido o balcones, y sus piezas propias.
Los anchos salen de datos/calle_boulevard_poniente.json (tools/la_piedad/calles_sector.py). Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_sector import *

CALLE = "boulevard_poniente"
usar(CALLE)


W = ANCHO
RECETAS = {
    # ---------------------------------------------------------------- Block_Poniente_11 (acera sur, desde el Centro)
    "TorreAzulejo": comercio("TorreAzulejo", PIEDRA_C, 5, "ccac", ("ESTACIONAMIENTO 24 HORAS", (0.85, 0.85, 0.82), ROJA), "pares",
                             extra=[M(W["TorreAzulejo"] * 0.42, W["TorreAzulejo"] * 0.62, 3.8, 16.0, 0.12, VIDRIO_V, "vidrio"), percha(4.5, 8.0, 2.4, 2)]),
    "CentroCapacitacion": comercio("CentroCapacitacion", BLANCO_H, 2, "vc", ("CENTRO DE CAPACITACIÓN", AZUL_R, BLANCA), "corrida"),
    "AbarrotesSiSabe": comercio("AbarrotesSiSabe", HUESO, 2, "ac", ("ABARROTES SI SABE", ROJO_L, BLANCA), "pares"),
    "PapeleriaArcoiris": comercio("PapeleriaArcoiris", BLANCO_H, 2, "c", ("PAPELERÍA ARCOÍRIS", (0.3, 0.5, 0.85), BLANCA), "pares"),
    "AmarillaBalcones": comercio("AmarillaBalcones", AMAR_F, 4, "a", ("CHILES Y SEMILLAS", ROJO_L, BLANCA), "pares", balcon=(0.9, 0.9, 0.88), toldo=ROJO_L),
    "CasaDelPintor": comercio("CasaDelPintor", BLANCO_H, 2, "ccp", ("CASA DEL PINTOR", BLANCA, AZUL_R), "pares",
                              extra=[espectacular(W["CasaDelPintor"] - 4.2, W["CasaDelPintor"] - 0.4, 3.9, NARANJA, "JOYAS")]),
    "EsteticaRosa": comercio("EsteticaRosa", ROSA, 1, "ap", ("ESTÉTICA", ROSA_F, BLANCA)),
    # ---------------------------------------------------------------- Block_Poniente_10
    "GlosaEsquina": comercio("GlosaEsquina", BLANCO_H, 2, "vv", ("GLOSA CASA DEL PINTOR", AZUL_R, BLANCA), "corrida"),
    "RosaToldo": comercio("RosaToldo", ROSA, 1, "c", None, toldo=ROSA_F),
    "PlasticosLaPiedad": comercio("PlasticosLaPiedad", BLANCO_H, 3, "aa", ("PLÁSTICOS LA PIEDAD", AZUL_R, BLANCA), "corrida", balcon=(0.2, 0.2, 0.22)),
    "FerreteriaMural": comercio("FerreteriaMural", ROJO_L, 2, "aa", ("FERRETERÍA", AZUL_R, AMAR_F), "pares", toldo=ROJO_L,
                                extra=[Mural(0.3, W["FerreteriaMural"] - 0.3, 4.4, 6.0, ROJO_L, [NARANJA, AMAR_F, (0.5, 0.08, 0.06)], 34)]),
    "RosticeriaBeige": comercio("RosticeriaBeige", CREMA, 3, "cc", ("ROSTICERÍA EL TÍO", CREMITA, ROJA), "pares", balcon=(0.86, 0.82, 0.74)),
    # ---------------------------------------------------------------- Block_Poniente_09
    "BoutiqueEsquina": comercio("BoutiqueEsquina", BLANCO_H, 2, "nc", ("BOUTIQUE", NEGRO_T, BLANCA), "pares"),
    "PlasticosAzul": comercio("PlasticosAzul", BLANCO_H, 2, "aa", ("PLÁSTICOS LA PURÍSIMA", AZUL_R, BLANCA), "pares"),
    "RosaTresPisos": comercio("RosaTresPisos", ROSA, 3, "cp", ("DULCERÍA", (0.2, 0.3, 0.6), BLANCA), "pares"),
    "PiedraGris": comercio("PiedraGris", GRIS_M, 3, "gc", None, "corrida", extra=[Laja(0.2, W["PiedraGris"] - 0.2, 3.6, 6.4, (0.55, 0.53, 0.5))]),
    "AbogadosBlanca": comercio("AbogadosBlanca", BLANCO_H, 3, "pa", ("DESPACHO JURÍDICO", BLANCA, NEGRO_T), "pares", extra=[vertical(0.6, 3.8, 9.0, BLANCA, "A", NEGRO_T)]),
    "BellezaMorada": comercio("BellezaMorada", LILA, 2, "v", ("BELLEZA", MORADO_C, BLANCA), "pares"),
    "LadrilloGimnasio": comercio("LadrilloGimnasio", LADR, 4, "acpac", ("CASA DE EMPEÑO   LABORATORIO FOTOGRÁFICO", ROJO_L, BLANCA), "corrida",
                                 extra=[R(W["LadrilloGimnasio"] - 5.5, W["LadrilloGimnasio"] - 0.6, 7.4, 8.0, (0.85, 0.88, 0.92), ("GIMNASIO", 0.5, 0.4, AZUL_R, NEGRITA, 3.6), d=0.08),
                                        Ladrillo(0.1, W["LadrilloGimnasio"] - 0.1, 3.7, 4.4)]),
    "TorreMedica": comercio("TorreMedica", PIEDRA_C, 4, "vp", ("TORRE DE ESPECIALIDADES MÉDICAS", BLANCA, AZUL_R), "vidrio", top=13.4),
    "FarmaciaRoja": comercio("FarmaciaRoja", ROJO_L, 3, "pv", ("FARMACIA ESPECIAL", BLANCA, AZUL_R), "pares", balcon=BLANCA),
    "CocheraCiber": comercio("CocheraCiber", BLANCO_H, 2, "gc", ("CIBER", AZUL_M, BLANCA), "pares", balcon=BLANCA),
    "TacosCochera": comercio("TacosCochera", (0.84, 0.62, 0.5), 2, "a", ("TACOS LA COCHERA", AMAR_F, ROJA), "pares", toldo=AZUL_M),
    "MotosAmarilla": comercio("MotosAmarilla", AMAR_F, 2, "vvv", ("MOTOS Y CRÉDITO", AZUL_R, BLANCA), "nada", top=7.4,
                              extra=[R(0.3, W["MotosAmarilla"] - 0.3, 4.6, 6.4, AMAR_F, ("MOTOS", 0.5, 1.0, AZUL_R, NEGRITA, 5.0), d=0.06)]),
    # ---------------------------------------------------------------- Block_Poniente_06
    "OftalmologiaEsquina": comercio("OftalmologiaEsquina", BLANCO_H, 3, "vp", ("OFTALMOLOGÍA", AZUL_M, BLANCA), "corrida",
                                    extra=[espectacular(0.2, W["OftalmologiaEsquina"] - 0.2, 10.4, (0.2, 0.3, 0.55), "ÓPTICA")]),
    "TiendaLoco": comercio("TiendaLoco", BLANCO_H, 4, "cv", ("LOCO", BLANCA, NEGRO_T), "vidrio", balcon=(0.7, 0.85, 0.85)),
    "Perfumeria": comercio("Perfumeria", NEGRO_T, 2, "v", ("PERFUMERÍA", NEGRO_T, (0.9, 0.75, 0.4)), "pares"),
    "CelularesAzul": comercio("CelularesAzul", PIEDRA_C, 3, "a", ("MANZANITA CELULARES", AZUL_R, BLANCA), "corrida"),
    "ElectronicaPiedra": comercio("ElectronicaPiedra", PIEDRA_C, 3, "vav", ("ELECTRÓNICA Y TECNOLOGÍA", (0.85, 0.85, 0.9), ROJA), "vidrio"),
    "BlancaPuente": comercio("BlancaPuente", BLANCO_H, 2, "cp", ("ELECTRÓNICA", AZUL_M, BLANCA), "pares"),
    "TorreNegra": comercio("TorreNegra", NEGRO_T, 7, "vp", None, "nada", top=22.4,
                           extra=[M(u, u + 0.25, 3.8, 21.8, 0.15, BLANCA) for u in (1.4, 2.8, 4.2, 5.6)] + [M(u + 0.35, u + 1.15, 4.0, 21.6, 0.05, VIDRIO_A, "vidrio") for u in (1.4, 2.8, 4.2)]),
    "PizzasAmarilla": comercio("PizzasAmarilla", AMAR_F, 2, "ac", ("PIZZAS", (0.25, 0.4, 0.15), AMAR_F), "pares", toldo=(0.25, 0.4, 0.15)),
    "ConsultorioDental": comercio("ConsultorioDental", BLANCO_H, 3, "vp", ("CONSULTORIO DENTAL", AZUL_M, BLANCA), "corrida",
                                  extra=[espectacular(0.6, W["ConsultorioDental"] - 0.6, 7.2, (0.85, 0.88, 0.9), "SONRISA", AZUL_R)]),
    "GrisTresPisos": comercio("GrisTresPisos", GRIS_P, 3, "cc", None, "pares", balcon=BLANCA),
    "MinisuperSolar": comercio("MinisuperSolar", BLANCO_H, 4, "vc", ("MINISÚPER", ROJO_L, BLANCA), "corrida",
                               extra=[M(0.0, W["MinisuperSolar"], 13.2, 13.5, 1.6, (0.12, 0.16, 0.3))]),
    "PaqueteriaBlanca": comercio("PaqueteriaBlanca", BLANCO_H, 2, "ac", ("PAQUETERÍA", (0.15, 0.3, 0.6), BLANCA), "pares"),
    "Cerrajeria": comercio("Cerrajeria", HUESO, 2, "a", ("CERRAJERÍA", AMAR_F, NEGRO_T), "pares"),
    "DentistaVerde": comercio("DentistaVerde", VERDE_L, 2, "pc", ("CIRUJANO DENTISTA", AMAR_F, NEGRO_T), "pares"),
    "AmarillaCortina": comercio("AmarillaCortina", (0.86, 0.72, 0.4), 2, "c", None, "pares"),
    "SalmonBalcones": comercio("SalmonBalcones", SALMON_C, 3, "ca", ("COSMÉTICOS", NEGRO_T, BLANCA), "pares", balcon=BLANCA),
    "BlancaTinaco": comercio("BlancaTinaco", BLANCO_H, 2, "cp", None, "pares", balcon=(0.2, 0.2, 0.22), extra=[]),
    "TallerMotos": comercio("TallerMotos", HUESO, 1, "aaa", ("TALLER ESPECIALIZADO", ROJO_L, BLANCA), "nada", top=4.4,
                            extra=[espectacular(0.4, W["TallerMotos"] - 0.4, 4.6, (0.75, 0.78, 0.8), "MOTOS", NEGRO_T)]),
    "Importaciones": comercio("Importaciones", CREMA, 2, "ac", ("IMPORTACIONES", MORADO_C, BLANCA), "pares"),
    "PapeleriaVerde": comercio("PapeleriaVerde", BLANCO_H, 1, "aa", ("PAPELERÍA Y COPIAS", BLANCA, (0.1, 0.4, 0.2)), toldo=(0.15, 0.45, 0.3)),
    "BlancaEsquinaBaja": comercio("BlancaEsquinaBaja", BLANCO_H, 2, "cvc", None, "corrida"),
    # ---------------------------------------------------------------- Block_Poniente_02
    "MotosEsquina": comercio("MotosEsquina", BLANCO_H, 2, "vv", ("MOTOS DEL BULEVAR", AZUL_R, BLANCA), "corrida", zocalo=(0.6, AZUL_R)),
    "AmarillaAzul": comercio("AmarillaAzul", AMAR_F, 1, "z", None, zocalo=(0.8, AZUL_R)),
    "TiendaExclusiva": comercio("TiendaExclusiva", BEIGE, 3, "av", ("EXCLUSIVA", GRIS_M, BLANCA), "pares",
                                extra=[M(u, u + 0.22, 3.7, 9.6, 0.25, CREMA) for u in (1.0, 2.4, 3.8, 5.2)]),
    "BeigeCochera": comercio("BeigeCochera", BEIGE, 3, "gp", None, "pares"),
    "BeigeTresPisos": comercio("BeigeTresPisos", CREMA, 3, "c", None, "pares"),
    "SalmonCuatro": comercio("SalmonCuatro", SALMON_C, 4, "ca", None, "pares", balcon=BLANCA),
    "BlancaTorre": comercio("BlancaTorre", BLANCO_H, 4, "a", ("CERRAJERÍA", AMAR_F, NEGRO_T), "pares"),
    "FerreteriaEsquina": comercio("FerreteriaEsquina", AMAR_F, 2, "aa", ("FERRETERÍA Y LLAVES", NEGRO_T, AMAR_F), "pares"),
    # ---------------------------------------------------------------- Block_Poniente_04 (acera norte, desde la esquina de 5 de Febrero)
    "MolinoVerde": comercio("MolinoVerde", (0.36, 0.55, 0.36), 1, "a", ("MOLINO", BLANCA, (0.2, 0.4, 0.2))),
    "ChristopherCeleste": comercio("ChristopherCeleste", CELESTE_C, 2, "vp", ("ESTÉTICA UNISEX", BLANCA, AZUL_R), "pares"),
    "HotelAzul": comercio("HotelAzul", AZUL_M, 3, "pcc", ("HOTEL", BLANCA, AZUL_R), "pares"),
    "PortonGris": comercio("PortonGris", GRIS_P, 2, "g", None, "pares"),
    "GrisDosPisos": comercio("GrisDosPisos", GRIS_P, 2, "cc", None, "corrida"),
    "MuebleriaBlanca": comercio("MuebleriaBlanca", BLANCO_H, 3, "vav", ("MUEBLERÍA SOMOS FABRICANTES", NEGRO_T, BLANCA), "vidrio"),
    "HidraulicaArboles": comercio("HidraulicaArboles", HUESO, 1, "cc", ("HIDRÁULICA", AZUL_M, BLANCA), extra=[copa(2.0, 341, 2.4, 1.8), copa(5.2, 342, 2.4, 1.8)]),
    "LadrilloTresPisos": comercio("LadrilloTresPisos", LADR, 3, "cp", None, "pares", extra=[Ladrillo(0.1, W["LadrilloTresPisos"] - 0.1, 3.6, 9.6)]),
    "FuneralesTorre": comercio("FuneralesTorre", CREMA, 4, "vp", ("FUNERALES", BLANCA, (0.3, 0.2, 0.15)), "pares", top=13.6),
    "InstitutoParque": comercio("InstitutoParque", BLANCO_H, 1, "pv", ("INSTITUTO", AZUL_R, BLANCA)),
    "TallerLona": comercio("TallerLona", BLANCO_H, 1, "a", None, toldo=(0.3, 0.45, 0.6)),
    "LadrilloObra": comercio("LadrilloObra", LADR, 3, "c", None, "nada", extra=[Ladrillo(0.1, W["LadrilloObra"] - 0.1, 0.0, 9.6), *vent([(1.0, 2.6), (4.0, 5.6)], 4.4, 5.8), *vent([(1.0, 2.6), (4.0, 5.6)], 7.4, 8.8)]),
    "BlancaPatio": comercio("BlancaPatio", BLANCO_H, 2, "rp", None, "pares"),
    # ---------------------------------------------------------------- Block_Poniente_08: la tienda de uniformes ocupa la manzana
    "UniformesMorada": comercio("UniformesMorada", BLANCO_H, 3, "vvvvv", None, "vidrio", top=10.0,
                                extra=[M(0.0, W["UniformesMorada"], 3.0, 4.0, 0.3, MORADO_C), R(2.0, 9.0, 3.05, 3.95, MORADO_C, ("UNIFORMES VALERIA", 0.5, 0.55, BLANCA, NEGRITA, 6.4), d=0.32),
                                       espectacular(3.0, 11.0, 10.4, (0.85, 0.85, 0.88), "UNIFORMES", MORADO_C)]),
    # ---------------------------------------------------------------- Block_Poniente_03 (acera oriente, del norte al sur)
    "FarmaciaEsquina": comercio("FarmaciaEsquina", BLANCO_H, 2, "vp", ("FARMACIA", (0.15, 0.5, 0.3), BLANCA), "pares"),
    "HotelArcos": comercio("HotelArcos", CREMA, 4, "pvv", ("HOTEL", BLANCA, ROJO_L), "pares",
                           extra=[M(0.0, W["HotelArcos"], 6.3, 6.9, 0.3, LADR), M(0.0, W["HotelArcos"], 9.3, 9.9, 0.3, LADR), Fronton(W["HotelArcos"] * 0.3, W["HotelArcos"] * 0.7, 13.1, CREMA, 1.4)]),
    "TiendaEden": comercio("TiendaEden", ROSA_F, 2, "a", ("EL EDÉN", BLANCA, ROSA_F), "pares"),
    "BlancaLadrillo": comercio("BlancaLadrillo", BLANCO_H, 3, "cc", None, "pares", balcon=BLANCA, extra=[Ladrillo(0.1, 1.2, 3.6, 9.6)]),
    "Distribuidora": comercio("Distribuidora", SALMON_C, 3, "aa", ("DISTRIBUIDORA MAYOREO", ROJO_L, BLANCA), "pares", toldo=AZUL_M),
    "PiedraTresPisos": comercio("PiedraTresPisos", PIEDRA_C, 3, "cc", None, "pares", extra=[Laja(0.1, W["PiedraTresPisos"] - 0.1, 3.6, 9.6)]),
    "NexHub": comercio("NexHub", (0.16, 0.24, 0.55), 2, "vcv", ("NEX HUB", (0.16, 0.24, 0.55), BLANCA), "pares",
                       extra=[R(1.0, 4.0, 3.9, 6.0, (0.16, 0.24, 0.55), ("NEX", 0.5, 1.0, BLANCA, NEGRITA, 2.6), d=0.05)]),
    "Fiestas": comercio("Fiestas", LILA, 1, "a", ("FIESTAS", MORADO_C, BLANCA)),
    "MuebleriaAzul": comercio("MuebleriaAzul", AZUL_R, 2, "vvv", ("MUEBLERÍA DESCUENTO", BLANCA, AZUL_R), "corrida", toldo=AZUL_M),
    "FarmaciaAzulEsquina": comercio("FarmaciaAzulEsquina", BLANCO_H, 2, "vv", ("FARMACIA ECONÓMICA", AZUL_R, BLANCA), "corrida", toldo=AZUL_M),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle(CALLE).construir(RECETAS)
