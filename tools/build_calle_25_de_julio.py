"""Calle 25_de_julio: 25 de Julio y las casonas frente al jardín. Referencias: refs/calles/07_25_de_julio.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_25_de_julio.py [-- CasonaCantera ...]

Acera oriente (Block_Centro_04) desde el norte: JoyeriaCarmen … PalacioCostado. Acera poniente (Block_Centro_02) desde
Mariano Jiménez: JoyeriaVerde … EsquinaCasual, que ya mira a la plazuela. Frente al jardín (Block_Centro_07) desde
Madero: CasonaPilastras, CasonaCantera, CasaLaja y EsquinaFarmacias. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, CREMA = (0.98, 0.97, 0.94), (0.82, 0.74, 0.58), (0.9, 0.72, 0.44)
OCRE, CANT, ROSADA = (0.6, 0.4, 0.14), (1.0, 0.86, 0.78), (0.82, 0.56, 0.46)
ROJO, AZUL, VERDE, AMARILLO = (0.6, 0.03, 0.03), (0.03, 0.09, 0.33), (0.04, 0.3, 0.13), (0.92, 0.68, 0.1)
CLARA, TINTA, ORO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.72, 0.5, 0.12)
BEIGE, PUERTA, NOGAL = (0.72, 0.66, 0.54), (0.3, 0.14, 0.07), (0.4, 0.16, 0.08)
LIMA = (0.38, 0.52, 0.12)
abierto = lambda cols=3, baja=0.35: media_cortina(baja, CLARA, cols=cols)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)
balconera = de_vidrio(PUERTA, 2)


def casona(us, puertas, ancho=1.25, y0=0.85, y1=4.35):
    """Ventanas enrejadas y puertas con dintel labrado."""
    sal = []
    for u in us:
        if u in puertas:
            sal.append(Pu(u - ancho / 2 - 0.08, u + ancho / 2 + 0.08, 4.35, puertas[u]))
        else:
            sal.append(V(u - ancho / 2, u + ancho / 2, y0, y1, hoja=de_tablas(PUERTA), reja=True))
        sal.append(Dintel(u - ancho / 2 - 0.35, u + ancho / 2 + 0.35, 4.62, CANT))
    return sal


def pilastras(us, y1, color=CANT, ancho=0.62):
    return [Pil(u, ancho, None, y1, 0.16, color) for u in us]


def pozo(m, f, n):
    """Cortinas rotuladas."""
    for x in (2.6, 7.3):
        letras(m, f, "DEL POZO", x + 0.3, n.piso + 1.35, 0.42, -0.2, LIMA, NEGRITA, 2.4)
        letras(m, f, "JOYERÍA", x + 0.9, n.piso + 0.9, 0.24, -0.2, LIMA, NEGRITA)


balcon_largo = lambda L: Barandal(0, L, 4.1, 1.1, (1.15, 1.0, 0.82), 0.55)
CONCRETO = (0.85, 0.74, 0.55)
ventanales = lambda *us: [V(a, b, 4.9, 6.9, hoja=de_vidrio((0.6, 0.6, 0.6), 3), marco=0) for a, b in us]

RECETAS = {
    # ---- acera oriente
    "JoyeriaQuiebro": casa("JoyeriaQuiebro", 7.6, CREMA, [Pu(0.9, 5.2, 2.9, corre(BLANCA)), T(0.4, 6.0, 2.95, 0.8, (0.9, 0.88, 0.82), "PLATA FINA", 0.45, tinta=TINTA), V(1.2, 2.8, 5.0, 6.6, marco=0, hoja=aluminio), V(3.8, 5.4, 5.0, 6.6, marco=0, hoja=aluminio)], marco=CANT, cornisa_=0.6, fajas=((3.85, 3.97, 0.06, CANT),)),
    "JoyeriaCarmen": casa("JoyeriaCarmen", 7.6, CREMA, [Pu(0.6, 5.4, 2.9, corre(BLANCA)), T(0.2, 6.0, 2.95, 0.9, (0.9, 0.88, 0.82), "JOYERÍA EL CARMEN", 0.45, tinta=TINTA), L("El Carmen", 3.0, 4.35, 0.7, ORO, MANO, 3.2, 0.08), V(0.9, 2.7, 5.0, 6.6, marco=0, hoja=aluminio), V(3.6, 5.4, 5.0, 6.6, marco=0, hoja=aluminio)], marco=CANT, cornisa_=0.6, fajas=((3.85, 3.97, 0.06, CANT),)),
    "CasaCambio": casa("CasaCambio", 7.6, CREMA, [Pu(0.4, 1.9, 2.95, vitrina(cols=2)), V(2.1, 5.9, 1.2, 2.95, marco=0, hoja=aluminio), Pu(7.2, 8.8, 2.95, vitrina(cols=2)), V(8.9, 11.9, 1.2, 2.95, marco=0, hoja=aluminio), Pil(0.15, 0.35, None, 3.6, 0.12, CANT), Pil(6.5, 0.75, None, 3.6, 0.12, CANT), Pil(13.2, 0.6, None, 3.6, 0.12, CANT), Fr(0, 13.5, 3.6, 3.78, 0.12, CANT),
        L("CASA  DE  CAMBIO", 6.4, 4.35, 0.62, (0.3, 0.3, 0.32), NEGRITA, 8.6, 0.1), *[V(u, u + 2.9, 5.1, 6.8, marco=0, hoja=aluminio) for u in (0.8, 5.2, 9.6)]], marco=0, bajo=(1.2, (0.9, 0.66, 0.3)), cornisa_=0.6, c_cornisa=CANT, faroles=((12.4, 5.0),), medidores=((6.5, 1.7),)),
    "NaturistaOptica": casa("NaturistaOptica", 7.3, HUESO, [Pu(1.0, 3.4, 2.85, abierto()), T(0.3, 3.5, 2.6, 1.0, (0.8, 0.82, 0.72), "LA PANZA CONTENTA", 0.5, tinta=VERDE), R(0.3, 3.7, 3.15, 3.75, (0.75, 0.6, 0.35), ("NATURISTA", 0.5, 0.34, ROJO, NEGRITA, 2.6), d=0.05), Pu(4.4, 7.9, 2.75, vitrina((0.7, 0.65, 0.5), 3)), R(4.3, 8.0, 2.95, 3.65, (0.22, 0.12, 0.06), ("ÓPTICA DELFÍN", 0.5, 0.32, ORO, NEGRITA, 2.9), d=0.05), M(0, 8.4, 3.95, 4.35, 1.1, (1.0, 0.95, 0.85), "concreto"),
        V(0.6, 3.6, 4.9, 6.4, marco=0, hoja=aluminio), V(4.6, 7.8, 4.9, 6.4, marco=0, hoja=aluminio), R(0.6, 2.1, 4.95, 6.35, (0.1, 0.35, 0.5), ("ESTILISTAS", 0.5, 0.2, BLANCA), d=0.03)], marco=0, medidores=((3.9, 1.5),)),
    "JoyeriaPozo": casa("JoyeriaPozo", 7.5, CREMA, [Pu(0.5, 4.7, 2.75, corre(BLANCA)), Pu(5.4, 9.6, 2.75, corre(BLANCA)), X(pozo), R(0.2, 10.0, 2.95, 4.0, (0.85, 0.84, 0.78), ("DEL POZO", 0.66, 0.46, VERDE, NEGRITA, 3.6), ("JOYERÍA · ORO Y PLATA", 0.24, 0.24, VERDE, NEGRITA, 3.2), d=0.08), M(0, 10.6, 4.1, 4.4, 1.0, (1.0, 0.95, 0.85), "concreto"), V(5.2, 7.2, 5.2, 6.6, marco=CANT, hoja=aluminio), Pil(5.05, 0.5, None, 2.9, 0.08, CANT)], marco=0, manchas=((2.2, 5.6, 0.4),)),
    "PuertaForja": casa("PuertaForja", 7.5, CREMA, [Pu(0.7, 2.1, 2.9, de_tableros((0.34, 0.12, 0.07), 0.3, 5)), V(2.2, 3.4, 5.2, 6.6, marco=CANT, hoja=aluminio)], marco=CANT, faroles=((1.4, 4.0),), medidores=((2.8, 1.5),), zocalo=(1.0, OCRE), manchas=((3.6, 3.9, 0.3),)),
    "PalacioCostado": casa("PalacioCostado", 8.3, CREMA, [Pu(1.2, 2.7, 3.3, de_reja((0.1, 0.1, 0.1))), V(5.2, 6.2, 4.9, 7.0, hoja=balconera, balcon=True), V(9.4, 10.4, 4.9, 7.0, hoja=balconera, balcon=True), V(5.2, 6.2, 1.3, 2.9, reja=True, hoja=de_tablas(PUERTA)), X(lambda m, f, n: [mufa(m, f, u, n.piso + 0.9, n.piso + 5.4) for u in (8.1, 8.35, 8.6)])], marco=CANT, zocalo=(1.35, OCRE), cornisa_=0.9, medidores=((8.0, 1.2), (8.7, 1.2)), manchas=((3.9, 3.6, 0.4), (7.4, 6.2, 0.35), (11.4, 2.6, 0.3)), faroles=((11.6, 4.4),)),
    # ---- acera poniente
    "JoyeriaVerde": casa("JoyeriaVerde", 5.9, LIMA, [Pu(0.6, 4.0, 2.9, corre(CLARA)), R(0.5, 4.1, 2.95, 3.35, NOGAL, ("ORO", 0.5, 0.24, ORO)), L("JOYERÍA DEL CENTRO", 2.3, 1.35, 0.3, TINTA, NEGRITA, 2.7, -0.2), M(0, 4.5, 3.7, 4.2, 0.9, (0.7, 0.7, 0.68), "concreto")],
        lados={3: [Pu(0.8, 4.6, 2.9, vitrina(NOGAL, 4)), M(0, 5.4, 3.7, 4.2, 0.9, (0.7, 0.7, 0.68), "concreto"), L("ORO", 2.7, 3.35, 0.3, ORO)], 4: [M(0, 2.93, 3.7, 4.2, 0.9, (0.7, 0.7, 0.68), "concreto"), L("JOYERÍA", 1.45, 4.9, 0.34, BLANCA, d=0.05)], 5: [Pu(0.3, 1.7, 2.9, vitrina(NOGAL, 2)), M(0, 1.98, 3.7, 4.2, 0.9, (0.7, 0.7, 0.68), "concreto")], 6: [M(0, 1.5, 3.7, 4.2, 0.9, (0.7, 0.7, 0.68), "concreto")]}, marco=0),
    "CasaAbogado": casa("CasaAbogado", 7.8, HUESO, [Pu(1.1, 3.5, 3.3, corre(BEIGE)), Pu(4.6, 6.6, 3.2, corre(BEIGE)), V(1.0, 3.8, 5.0, 6.7, hoja=aluminio), V(4.8, 6.6, 5.0, 6.7, hoja=aluminio), R(1.5, 3.3, 6.25, 6.7, (0.2, 0.15, 0.1), ("ABOGADO", 0.5, 0.26, BLANCA), d=0.05)], marco=(0.7, 0.55, 0.42), fajas=((4.2, 4.32, 0.05, (0.7, 0.55, 0.42)),), medidores=((0.6, 2.0),), manchas=((6.9, 3.8, 0.35),)),
    "AgenciaViajes": casa("AgenciaViajes", 7.9, CREMA, [Pu(0.6, 3.9, 2.7, corre(BEIGE)), Pu(4.4, 5.2, 2.5, de_tableros(NOGAL, 0.3, 3)), R(0.2, 4.5, 3.15, 4.15, AMARILLO, ("MORSÍN", 0.65, 0.36, AZUL, NEGRITA, 2.2), ("Agencia de Viajes", 0.26, 0.24, AZUL, NEGRITA, 2.9), d=0.5), V(0.8, 2.0, 5.5, 7.1, reja=True), V(3.2, 4.4, 5.5, 7.1, reja=True)], marco=CANT, zocalo=(0.6, (0.06, 0.1, 0.3)), g=0.2),
    "ZapateriaCrema": casa("ZapateriaCrema", 8.2, CREMA, [Pu(1.5, 4.9, 2.7, corre(BEIGE)), Pu(5.6, 6.8, 2.8, de_reja((0.7, 0.68, 0.62))), Pu(7.6, 11.3, 3.5, corre(BEIGE)), T(1.2, 5.2, 2.75, 0.6, (0.75, 0.66, 0.5), None, 0.35), L("ZAPATERÍA ALBA", 3.2, 4.1, 0.4, (0.62, 0.35, 0.28), NEGRITA, 3.4, 0.01), V(2.2, 3.9, 5.5, 7.2, hoja=aluminio, marco=ROSADA), V(7.6, 9.3, 5.5, 7.2, hoja=aluminio, marco=ROSADA)], marco=(0.62, 0.42, 0.32), g=0.26, cornisa_=0.6, manchas=((5.8, 4.6, 0.4), (10.9, 6.4, 0.35))),
    "BalconJoyas": casa("BalconJoyas", 8.1, CONCRETO, [Pu(0.6, 4.6, 2.9, corre(BLANCA)), R(0.2, 5.0, 3.05, 3.7, (0.22, 0.24, 0.26), ("JOYAS  Finas", 0.5, 0.36, BLANCA, SERIF, 3.0), d=0.08), Pil(0.3, 0.5, None, 3.1, 0.12, (0.25, 0.27, 0.3)), Pil(4.9, 0.4, None, 3.1, 0.12, (0.25, 0.27, 0.3)), Pu(5.5, 7.9, 2.8, vitrina(cols=2)), balcon_largo(8.5), *ventanales((0.8, 2.6), (3.0, 4.8), (6.6, 8.2))], marco=0),
    "BalconOptica": casa("BalconOptica", 8.1, CONCRETO, [Pu(0.7, 3.4, 2.8, vitrina(cols=3)), R(0.5, 3.5, 3.0, 3.6, BLANCA, ("Óptica Visual", 0.5, 0.3, (0.08, 0.2, 0.4), SERIF, 2.3)), Pu(4.3, 8.4, 2.75, abierto(4, 0.1)), R(4.0, 8.7, 2.9, 3.8, ROJO, d=0.12), L("G+", 4.6, 3.35, 0.55, AMARILLO, NEGRITA, 0.75, 0.13), L("Farmacia Genérica", 6.9, 3.4, 0.3, BLANCA, NEGRITA, 2.7, 0.13), *[R(u, u + 0.45, 0.1, 2.7, AMARILLO, ("%", 0.8, 0.26, ROJO), ("2x1", 0.45, 0.16, ROJO), d=0.04) for u in (3.75, 8.5)], balcon_largo(9.2), *ventanales((0.5, 2.4), (3.4, 5.8))], marco=0),
    "BalconJugos": casa("BalconJugos", 8.1, CONCRETO, [Pu(0.4, 3.9, 2.8, abierto(3, 0.1)), R(0.2, 4.2, 2.95, 3.6, (0.66, 0.2, 0.15), ("JUGOS · LICUADOS · TORTAS", 0.5, 0.24, BLANCA, NEGRITA, 3.5)), Pu(5.6, 6.7, 2.4, de_tableros(NOGAL, 0.0, 1)), V(7.1, 8.0, 0.9, 2.5, marco=0, hoja=lambda m, f, h, d: m.plano(lambda u, y: f(u, y, d), *h, f.dir(0, 0, 1), "celosia", (0.5, 0.25, 0.14))), Pu(8.5, 9.9, 2.4, de_tableros(NOGAL, 0.0, 1)), balcon_largo(11.4), *ventanales((3.6, 6.0), (6.6, 9.0), (9.4, 11.0)), Clima(10.8, 2.7)], marco=0, bajo=(1.1, (0.62, 0.54, 0.4)), medidores=((4.6, 1.5), (5.1, 1.5))),
    "EsquinaCasual": casa("EsquinaCasual", 8.1, CONCRETO, [Pu(1.5, 5.2, 2.7, corre(CLARA)), T(0.6, 6.2, 2.9, 0.5, (0.42, 0.12, 0.1), None, 0.5), Pu(7.0, 11.0, 2.8, abierto(4)), T(6.5, 11.6, 2.7, 1.1, (0.07, 0.24, 0.16), "MODAS CASUAL", 0.5), balcon_largo(11.9), *ventanales((1.0, 3.4), (4.2, 6.6), (7.6, 10.6))],
        lados={1: [balcon_largo(2.95), Pu(0.5, 2.4, 2.7, abierto(2))], 2: [Pu(0.7, 5.2, 2.8, abierto(4)), T(0.2, 5.7, 2.7, 1.1, (0.72, 0.62, 0.1), "ELENA CARLOTA", 0.5, tinta=TINTA), balcon_largo(5.8), *ventanales((0.8, 2.6), (3.2, 5.0))]}, marco=0, tinacos=((6.0, 5.0),)),
    # ---- frente al jardín
    "CasonaPilastras": casa("CasonaPilastras", 6.9, BLANCA, [*casona((2.9, 7.3, 12.2, 16.9), {12.2: de_tableros((0.85, 0.82, 0.74), 0.8, 4)}), *pilastras((0.35, 5.1, 9.7, 14.6, 19.2), 6.1), Graf(9.0, 1.9, "Rbs", (0.1, 0.4, 0.6)), Fr(0, 20.5, 6.1, 6.28, 0.1, CANT)],
        lados={3: [X(lambda m, f, n: descarapelado(m, f, [(1.5, n.piso + 3.2, 0.7), (2.6, n.piso + 1.6, 0.55)], 5))], 4: [], 5: [Pil(1.2, 0.6, None, 6.1, 0.14, CANT)], 6: [], 7: [Pil(1.0, 0.6, None, 6.1, 0.14, CANT)]}, marco=CANT, zocalo=(0.75, (0.85, 0.6, 0.48), "cantera"), cornisa_=1.3, g=0.2, gargola=((4.0, 8.5, 13.4, 18.0), 6.4), manchas=((1.0, 2.6, 0.45), (18.3, 2.2, 0.5), (10.6, 3.6, 0.4), (5.9, 1.3, 0.35)), medidores=((19.9, 1.7),)),
    "CasonaCantera": casa("CasonaCantera", 7.3, (1.0, 0.9, 0.82), [*casona((2.9, 7.2, 11.6), {2.9: vitrina(PUERTA, 2), 7.2: de_tableros(PUERTA, 0.9, 4)}, 1.5), *pilastras((0.45, 5.0, 9.4, 13.4), 6.5, CANT, 0.75), R(2.0, 3.8, 3.3, 4.2, (0.75, 0.85, 0.9), ("Delfines", 0.65, 0.3, (0.05, 0.3, 0.55), MANO), ("escuela de natación", 0.25, 0.13, AZUL, FINA)), R(6.6, 7.8, 3.4, 4.0, (0.8, 0.84, 0.9), ("ACADEMIA", 0.5, 0.18, AZUL)), Fr(0, 13.9, 6.5, 6.7, 0.12, CANT)], piedra="silleria", marco=CANT, cornisa_=1.3, faroles=((12.6, 5.0),), g=0.24),
    "CasaLaja": casa("CasaLaja", 7.0, BLANCA, [Laja(0, 10.2, -0.7, 3.9), V(0.4, 4.2, 4.5, 6.2, marco=0, hoja=de_vidrio((0.6, 0.6, 0.6), 4)), V(5.0, 8.8, 4.5, 6.2, marco=0, hoja=de_vidrio((0.6, 0.6, 0.6), 4)), V(10.4, 14.0, 4.5, 6.2, marco=0, hoja=de_vidrio((0.6, 0.6, 0.6), 4)), Fr(0, 16.1, 3.9, 4.1, 0.1, (0.8, 0.72, 0.6)), Pu(11.0, 14.8, 2.6, de_tablas((0.22, 0.1, 0.05))), X(lambda m, f, n: tejadillo(m, f, 10.3, 15.6, n.piso + 3.0, 1.0, (0.45, 0.14, 0.07))), Pil(15.7, 0.7, None, 6.9, 0.12, HUESO)], marco=0, medidores=((10.5, 1.5),)),
    "EsquinaFarmacias": casa("EsquinaFarmacias", 7.3, BLANCA, [Pu(0.8, 4.2, 3.1, abierto(3)), Pu(5.2, 8.8, 3.1, corre(CLARA)), R(0.9, 4.4, 4.0, 4.7, (0.86, 0.9, 0.94), ("FARMACIA ABASTO", 0.5, 0.28, (0.06, 0.2, 0.5), NEGRITA, 2.9)), R(5.6, 8.8, 3.9, 5.3, (0.12, 0.36, 0.72), ("Confía", 0.6, 0.55, BLANCA, FINA, 2.0), ("medicina para todos", 0.25, 0.18, BLANCA, FINA), d=0.2), Fr(0, 9.67, 5.7, 5.85, 0.06, CANT), Pil(4.7, 0.5, None, 3.5, 0.08, CANT)],
        lados={1: [R(0.2, 1.7, 3.9, 4.9, (0.1, 0.12, 0.45), ("EMPEÑO", 0.64, 0.24, AMARILLO), ("FÁCIL", 0.3, 0.24, BLANCA), d=0.15)], 2: [], 3: [], 4: [], 5: [Pu(0.8, 3.9, 3.1, corre(CLARA)), R(0.7, 4.2, 3.6, 4.5, (0.1, 0.12, 0.45), ("EMPEÑO FÁCIL", 0.5, 0.32, AMARILLO, NEGRITA, 2.9))]}, marco=0, cornisa_=0.7, c_cornisa=CANT, faroles=((0.3, 5.0),)),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("25_de_julio").construir(RECETAS)
