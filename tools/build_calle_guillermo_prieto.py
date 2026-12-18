"""Calle guillermo_prieto: de Pedro Chavolla a Morelos. Referencias: refs/calles/13_guillermo_prieto.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_guillermo_prieto.py [-- Esoterico ...]

Acera poniente (Block_Centro_05) desde Pedro Chavolla: CocheraConcreto … CortinaAmarilla. Acera oriente (Block_Centro_06)
desde Morelos: CremaVerde … CasaTerracota; y su frente a Pedro Chavolla: EsquinaCortinaNegra … EdificioGrisPaso.
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

def Zapatos(u0, u1, y0, y1, semilla=0):
    """Tablero con calzado colgado."""
    def f_(m, f, n):
        Y = n.piso
        caja(m, f, u0, u1, Y + y0, Y + y1, 0, 0.03, "liso", (0.1, 0.1, 0.1), "uUyYD")
        if lejos():
            return
        al = np.random.default_rng(semilla)
        for y in np.arange(y0 + 0.12, y1 - 0.15, 0.27):
            for u in np.arange(u0 + 0.12, u1 - 0.1, 0.24):
                c = [(0.5, 0.05, 0.2), (0.1, 0.1, 0.12), (0.1, 0.3, 0.4), (0.6, 0.55, 0.5), (0.35, 0.2, 0.1), (0.3, 0.1, 0.4)][al.integers(6)]
                for e in (-0.05, 0.05):
                    caja(m, f, u + e - 0.04, u + e + 0.04, Y + y, Y + y + 0.2, 0.03, 0.09, "liso", c, "uUyYD")
    return X(f_)


def Sombreros(u0, u1, y0, y1):
    def f_(m, f, n):
        if lejos():
            return
        al = np.random.default_rng(5)
        for y in np.arange(y0, y1, 0.38):
            for u in np.arange(u0 + 0.2, u1, 0.42):
                c = [(0.85, 0.65, 0.35), (0.75, 0.55, 0.28), (0.5, 0.3, 0.14)][al.integers(3)]
                for r, d in ((0.19, 0.05), (0.1, 0.16)):
                    k = [f(u + r * math.cos(i * math.pi / 5), n.piso + y + 0.85 * r * math.sin(i * math.pi / 5), d) for i in range(10)]
                    m.cara(k, f.dir(0, 0, 1), "liso", c if r > 0.15 else [0.8 * x for x in c], [(0.3, 0.3)] * 10)
    return X(f_)


RECETAS = {
    # ------------------------------------------------ acera poniente
    "CocheraConcreto": casa("CocheraConcreto", 6.6, (0.75, 0.72, 0.68), [Pu(0.6, 4.2, 2.8, de_reja((0.8, 0.8, 0.78))), Pu(5.2, 6.4, 2.6, de_tablas((0.6, 0.6, 0.58))), V(0.8, 2.9, 4.0, 5.5, marco=0, hoja=aluminio, reja=True), V(4.4, 6.5, 4.0, 5.5, marco=0, hoja=aluminio, reja=True), M(0, 7.5, 3.1, 3.4, 0.3, (0.8, 0.77, 0.72), "concreto")], marco=0, reg="concreto"),
    "CasaRosaPortonGris": casa("CasaRosaPortonGris", 5.6, (0.95, 0.62, 0.48), [Pu(0.6, 2.3, 2.6, de_tablas((0.6, 0.62, 0.64))), Pu(4.0, 5.1, 2.5, corre((0.14, 0.15, 0.15))), M(3.7, 4.0, 0, 2.75, 0.015, ACERO), M(5.1, 5.4, 0, 2.75, 0.015, ACERO), V(3.6, 5.0, 4.0, 5.0, marco=0, hoja=oscura, reja=True)], marco=0, manchas=((3.1, 1.2, 0.4), (1.8, 4.2, 0.4))),
    "CantinaCabana": casa("CantinaCabana", 5.2, (0.72, 0.85, 0.74), [Pu(0.9, 3.9, 2.4, abierto(3, 0.1)), R(0.7, 4.2, 2.55, 3.3, (0.08, 0.04, 0.05), ("CABAÑA 17", 0.5, 0.42, (0.7, 0.3, 0.5), SERIF, 2.8)), Pil(0.3, 0.4, None, 3.4, 0.05, BLANCA), Pil(4.7, 0.4, None, 3.4, 0.05, BLANCA)], marco=0, bajo=(0.9, (0.45, 0.08, 0.1))),
    "BazarAzul": casa("BazarAzul", 5.8, (0.72, 0.82, 0.9), [Pu(0.9, 3.2, 2.7, abierto(2, 0.1)), Pu(4.6, 6.0, 3.0, abierto(1, 0.05)), Dintel(4.2, 6.4, 3.3, CANT, 0.8), Zapatos(3.45, 4.35, 0.5, 2.7, 1), Zapatos(6.2, 7.2, 0.5, 2.7, 2), percha(3.5, 4.4, 3.0, 3, 1), T(0.4, 3.6, 2.9, 1.0, AZUL, None, 0.5), T(6.3, 7.7, 2.9, 1.0, AZUL, None, 0.5)], marco=CANT, g=0.2, cornisa_=0.8, bajo=(1.5, AZUL), faroles=((3.9, 3.7), (6.8, 3.7))),
    "EstacionamientoMalla": casa("EstacionamientoMalla", 3.4, (0.62, 0.45, 0.33), [Pu(8.2, 13.0, 3.0, cancel), M(0, 21.4, 1.1, 1.22, 0.05, GRISACEA, "concreto"), Malla_(0.2, 7.9, 3.4, 4.9), Malla_(8.0, 13.2, 3.4, 4.5), Malla_(13.3, 21.2, 3.4, 4.9), R(8.6, 12.6, 3.05, 3.65, (0.1, 0.3, 0.55), ("ESTACIONAMIENTO", 0.5, 0.34, BLANCA, NEGRITA, 3.4), d=0.12), *Grafos([("PENSIÓN 24 H", 4.0, 2.0, 0.5, (0.5, 0.08, 0.05), NEGRITA), ("AUTOS", 17.0, 2.0, 0.6, (0.5, 0.08, 0.05), NEGRITA)])], marco=0, reg="concreto", pretil=0.1, manchas=((2.0, 0.6, 0.6), (6.8, 2.4, 0.5), (15.0, 0.8, 0.6), (19.6, 2.2, 0.5))),
    "VestidosOcre": casa("VestidosOcre", 5.4, (0.82, 0.62, 0.34), [Pu(0.8, 5.6, 2.8, abierto(5, 0.05)), percha(1.0, 5.4, 2.4, 6, 1), Pu(6.5, 7.5, 2.6, madera), R(1.4, 5.0, 3.3, 4.1, BLANCA, ("Vestidos Aurora", 0.5, 0.4, (0.6, 0.1, 0.3), MANO, 2.8))], marco=0, zocalo=(0.5, GRISACEA)),
    "CortinasPintas": casa("CortinasPintas", 5.6, (0.72, 0.55, 0.55), [Pu(1.9, 6.9, 3.0, corre((0.55, 0.55, 0.53))), Pu(8.4, 13.6, 3.0, corre((0.5, 0.5, 0.5))), *[L(t, u, y, h, c, fu, None, d) for t, u, y, h, c, fu, d in (("SAK", 0.9, 0.9, 0.6, TINTA, MANO, 0.008), ("mora", 4.4, 1.5, 1.0, (0.6, 0.05, 0.06), MANO, -0.19), ("RK", 14.5, 1.2, 0.7, (0.2, 0.08, 0.4), MANO, 0.008))], M(0, 15.4, 3.4, 3.7, 0.4, GRISACEA, "concreto"), V(2.4, 4.6, 4.2, 5.1, marco=0, hoja=oscura), V(10.0, 12.2, 4.2, 5.1, marco=0, hoja=oscura)], marco=0, manchas=((7.7, 1.2, 0.4), (14.7, 4.2, 0.5))),
    "CasaTejadilloVieja": casa("CasaTejadilloVieja", 5.2, CREMA, [Pu(1.0, 2.1, 2.8, madera), V(3.4, 4.7, 1.0, 2.9, hoja=madera, reja=True), Pu(6.0, 9.2, 2.7, corre(CLARA)), T(5.7, 9.6, 2.8, 1.0, NARANJA, "LA ECONÓMICA", 0.5)], marco=CANT, g=0.16, cornisa_=0.6, zocalo=(0.7, (0.5, 0.2, 0.1)), manchas=((2.7, 4.0, 0.5), (5.3, 1.4, 0.4))),
    "ElectronicaNaranja": casa("ElectronicaNaranja", 6.0, BLANCA, [Pu(0.8, 4.9, 2.7, media_cortina(0.4, NARANJA, cols=3)), R(0.4, 5.6, 3.2, 4.5, (0.08, 0.12, 0.2), ("REPARACIÓN", 0.66, 0.36, CLARA, NEGRITA, 3.0), ("audio y video", 0.3, 0.28, AMARILLO, MANO), d=0.5)], marco=0, zocalo=(0.8, NARANJA), medidores=((5.5, 1.6),)),
    "CortinaAmarilla": casa("CortinaAmarilla", 5.2, (0.92, 0.8, 0.4), [Pu(0.8, 5.0, 2.7, corre(CLARA)), Pu(5.6, 6.7, 2.6, cancel), M(0.3, 7.3, 2.9, 3.1, 0.7, (0.9, 0.78, 0.42), "concreto"), M(0, 7.6, 3.1, 4.2, 0.1, (0.85, 0.7, 0.62))], marco=0, manchas=((3.0, 4.6, 0.4),)),
    # ------------------------------------------------ acera oriente
    "CremaVerde": casa("CremaVerde", 7.4, (0.1, 0.28, 0.16), [Pu(0.9, 3.0, 2.8, de_tablas(VERDE)), Pu(4.4, 6.6, 3.0, cancel), M(0, 7.98, 3.4, 4.0, 0.35, (0.1, 0.3, 0.18)), V(1.2, 3.2, 4.8, 6.3, marco=0, hoja=oscura), V(4.6, 6.6, 4.8, 6.3, marco=0, hoja=oscura), T(0.3, 3.4, 3.0, 1.0, HUESO, None, 0.5), percha(3.2, 4.2, 2.5, 8)],
        lados={3: [Pu(1.2, 3.6, 2.8, abierto(2, 0.1)), T(0.8, 4.0, 3.0, 1.0, ROJO, "ARTESANÍAS", 0.5), V(1.4, 3.4, 4.8, 6.3, marco=0, hoja=oscura)], 4: [], 5: [], 6: [], 7: [], 8: [], 9: []}, marco=0, bajo=(3.4, (0.88, 0.72, 0.5)), zocalo=(1.5, VERDE)),
    "FondaGris": casa("FondaGris", 6.6, (0.66, 0.64, 0.6), [Pu(1.2, 5.0, 2.6, abierto(4, 0.05)), Pu(6.0, 7.1, 2.6, de_tablas((0.7, 0.68, 0.66))), V(7.9, 10.6, 0.9, 2.6, marco=0, hoja=oscura, reja=True), T(0.2, 5.6, 2.7, 1.3, (0.5, 0.1, 0.09), None, 0.6), T(5.8, 11.6, 2.6, 1.3, (0.5, 0.1, 0.09), None, 0.6), M(6.0, 8.2, 3.5, 3.75, 0.6, GRISACEA, "concreto"), V(2.4, 3.8, 4.4, 5.6, marco=0, hoja=oscura), V(9.4, 10.8, 4.4, 5.6, marco=0, hoja=oscura)], marco=0, faroles=((4.7, 4.4),), bajo=(1.2, (0.42, 0.08, 0.08)), manchas=((6.8, 5.0, 0.7), (2.0, 3.6, 0.4), (8.8, 5.2, 0.5))),
    "TiendaLuz": casa("TiendaLuz", 7.0, (0.5, 0.1, 0.06), [Pu(0.9, 2.2, 2.7, abierto(1, 0.05)), Pu(2.9, 5.2, 2.7, abierto(2, 0.05)), V(5.8, 7.6, 1.0, 2.7, marco=0, hoja=oscura), T(0.0, 8.1, 2.9, 0.8, (0.6, 0.48, 0.2), "MODA LUZ · MODA LUZ", 0.35), Barandal(0.1, 8.1, 3.7, 0.5), V(1.6, 2.7, 3.8, 5.8, marco=0, hoja=oscura, arco=0.45), V(4.4, 5.5, 3.8, 5.8, marco=0, hoja=oscura, arco=0.45), M(0, 8.2, 6.4, 7.0, 0.5, (0.5, 0.1, 0.06)), percha(3.0, 5.0, 2.2, 4, 1)], marco=0, bajo=(3.3, TINTA)),
    "PasajeTurquesa": casa("PasajeTurquesa", 6.0, ROSA, [Pu(0.9, 2.6, 2.6, de_vidrio((0.1, 0.3, 0.3), 3)), M(3.0, 4.38, -0.2, 3.4, 0.03, TURQUESA), M(8.02, 10.2, -0.2, 3.4, 0.03, TURQUESA), M(4.38, 8.02, 2.62, 3.4, 0.03, TURQUESA), Pu(4.4, 8.0, 2.6, abierto(4, 0.05)), T(3.4, 8.6, 3.4, 0.5, TURQUESA, None, 0.4), R(4.1, 8.2, 2.65, 3.4, (0.2, 0.5, 0.08), ("TOSTADAS", 0.64, 0.32, (0.75, 0.1, 0.3), NEGRITA, 2.8), ("GIGANTES", 0.24, 0.26, (0.75, 0.1, 0.3), NEGRITA, 2.4), d=0.55), V(5.6, 6.5, 4.2, 5.2, marco=0, hoja=oscura, reja=True, arco=0.4), V(7.0, 7.9, 4.2, 5.2, marco=0, hoja=oscura, reja=True, arco=0.4)], marco=0, faroles=((1.7, 3.7),), manchas=((2.0, 4.6, 0.4),)),
    "RestauranteRosa": casa("RestauranteRosa", 6.0, ROSA, [*[q for u in (0.9, 4.6, 9.4, 13.2) for q in (V(u, u + 2.1, 0.9, 3.0, marco=0, hoja=de_vidrio((0.35, 0.55, 0.55), 3), reja=True), Visera(u - 0.15, u + 2.25, 3.05), M(u - 0.2, u + 2.3, 0.75, 0.9, 0.2, (0.5, 0.68, 0.66), "concreto"))], L("RESTAURANT", 2.0, 3.45, 0.24, (0.5, 0.2, 0.15), NEGRITA, 1.9, 0.36), Clima(7.7, 3.3), Clima(12.2, 3.4), *Grafos([("HUG", 8.0, 1.4, 0.7, TINTA, MANO), ("kero", 12.3, 1.2, 0.5, TINTA, MANO)]), Pu(15.9, 16.9, 2.6, madera)], marco=0, faroles=((3.8, 3.5), (15.6, 3.6))),
    "SombrerosVerde": casa("SombrerosVerde", 5.4, LIMA, [Pu(1.0, 5.6, 2.7, abierto(4, 0.05)), Zapatos(1.2, 3.2, 0.2, 2.2, 3), Sombreros(3.3, 6.8, 2.2, 3.4), percha(5.75, 6.8, 2.0, 5), T(0.0, 6.9, 3.5, 1.5, (0.04, 0.08, 0.3), None, 0.7)], marco=0),
    "Esoterico": casa("Esoterico", 5.0, LIMA, [Pu(0.95, 2.1, 2.6, cancel), R(0.4, 2.6, 2.75, 3.5, (0.05, 0.1, 0.12), ("CENTRO ESOTÉRICO", 0.64, 0.17, AMARILLO, NEGRITA, 2.0), ("velas y tarot", 0.28, 0.16, BLANCA, MANO), d=0.3), R(2.3, 3.3, 0.5, 2.7, ROJO, *[(t, y, 0.13, BLANCA, NEGRITA, 0.85) for t, y in (("VELADORAS", 0.9), ("LOCIONES", 0.76), ("ESENCIAS", 0.62), ("INCIENSOS", 0.48), ("CUARZOS", 0.34), ("SPRAY", 0.2))], d=0.03)], marco=0),
    "CafeToldo": casa("CafeToldo", 7.6, (0.62, 0.6, 0.5), [Pu(1.0, 4.8, 2.6, abierto(3, 0.05)), T(0.3, 5.5, 2.9, 1.2, (0.62, 0.22, 0.14), None, 0.5), M(0, 5.8, 3.9, 4.1, 0.12, GRISACEA, "concreto"), V(2.1, 3.7, 4.9, 6.2, marco=0, hoja=aluminio), Pil(0.3, 0.4, None, 7.5, 0.1, (0.62, 0.6, 0.5)), Pil(5.5, 0.4, None, 7.5, 0.1, (0.62, 0.6, 0.5))], marco=0, manchas=((2.4, 4.5, 0.6), (4.6, 6.6, 0.5))),
    "CasaTerracota": casa("CasaTerracota", 6.8, TERRACOTA, [Pu(0.7, 3.7, 2.7, de_tablas((0.36, 0.45, 0.45))), L("WAWI", 2.2, 1.3, 0.5, AZUL, MANO, None, -0.16), Pu(6.6, 7.6, 2.7, de_tablas((0.36, 0.45, 0.45))), V(4.6, 6.1, 2.5, 2.95, marco=0, hoja=oscura, reja=True), V(8.0, 8.5, 2.4, 2.8, marco=0, hoja=oscura, reja=True), V(5.8, 7.6, 5.4, 5.8, marco=0, hoja=aluminio), *[Fr(u, u + 0.03, 0, 6.7, 0.015, (0.6, 0.25, 0.12)) for u in (4.2, 6.3, 7.8)]], marco=0, zocalo=(0.35, (0.4, 0.35, 0.3)), faroles=((2.2, 3.6),)),
    # ------------------------------------------------ Pedro Chavolla
    "EsquinaCortinaNegra": casa("EsquinaCortinaNegra", 5.6, (0.8, 0.62, 0.48), [Pu(1.2, 3.6, 2.7, corre((0.2, 0.2, 0.2))), T(0.7, 4.2, 2.9, 0.9, (0.15, 0.15, 0.15), None, 0.5, curvo=True), Pu(5.0, 5.9, 2.6, madera), L("CK", 2.4, 1.2, 0.9, CLARA, MANO, None, -0.19)], lados={3: [Pu(1.3, 2.5, 2.6, de_tablas(TINTA))], 4: [], 5: []}, marco=CANT, g=0.14, cornisa_=0.7, manchas=((4.6, 4.4, 0.4),)),
    "CasaLimonAzul": casa("CasaLimonAzul", 6.6, (0.62, 0.68, 0.08), [Pu(1.4, 3.6, 2.6, corre((0.85, 0.68, 0.52)), marco=(0.95, 0.7, 0.5)), Pu(6.2, 8.4, 2.6, corre((0.85, 0.68, 0.52)), marco=(0.95, 0.7, 0.5))], marco=CANT, g=0.2, bajo=(3.3, (0.12, 0.22, 0.6)), faroles=((4.9, 4.6),), cornisa_=0.0),
    "CasaPergolaVerde": casa("CasaPergolaVerde", 6.4, (0.35, 0.62, 0.25), [Pu(1.0, 3.8, 2.6, abierto(3, 0.1)), Pu(5.0, 7.0, 2.6, corre(CLARA)), M(0, 8.0, 3.0, 3.5, 0.7, (0.1, 0.3, 0.6)), V(1.2, 3.4, 4.2, 5.6, marco=0, hoja=aluminio), V(4.6, 6.8, 4.2, 5.6, marco=0, hoja=aluminio), X(lambda m, f, n: [caja(m, f, u, u + 0.12, n.piso + 6.4, n.piso + 6.65, -2.2, 0.7, "liso", (0.35, 0.65, 0.2), "uUyYD") for u in np.arange(0.3, 7.8, 0.6)] + [caja(m, f, 0, 8.0, n.piso + 6.25, n.piso + 6.4, 0.4, 0.55, "liso", (0.3, 0.58, 0.18), "uUyYDd")])], marco=0),
    "CasaCenefaAzul": casa("CasaCenefaAzul", 5.0, BLANCA, [Pu(1.0, 2.1, 2.7, madera), V(3.6, 4.9, 1.0, 2.8, hoja=oscura, reja=True), Pu(5.8, 7.2, 2.7, cancel)], marco=CANT, g=0.16, cornisa_=0.6, zocalo=(1.0, (0.12, 0.25, 0.55)), manchas=((2.9, 3.8, 0.4),)),
    "EdificioGrisPaso": casa("EdificioGrisPaso", 8.8, (0.66, 0.64, 0.6), [Pu(1.0, 4.6, 2.8, corre(CLARA)), Pu(5.6, 8.0, 2.8, abierto(2, 0.1)), Pu(9.0, 10.1, 2.7, madera), R(5.4, 8.2, 3.05, 3.7, ROJO, ("ABARROTES", 0.5, 0.34, BLANCA, NEGRITA, 2.2)), *[V(u, u + 2.0, y, y + 1.4, marco=0, hoja=aluminio) for y in (4.6, 6.8) for u in (1.2, 4.6, 7.9)], M(0, 11, 4.0, 4.2, 0.25, GRISACEA, "concreto")], marco=0),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("guillermo_prieto").construir(RECETAS)
