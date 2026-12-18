"""Calle nicolas_bravo: acera poniente de Nicolás Bravo. Referencias: refs/calles/12_nicolas_bravo.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_nicolas_bravo.py [-- CocheraTejas ...]

De sur a norte: CasaFajasSalmon … ModernaGris (Block_Centro_19), EsquinaBeige … CasaGrisPiedra (Block_Centro_17) y
MuroRojoGrafiti … VoladoRojo (Block_Centro_11). La acera oriente pertenece a la zona 2. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, CREMA, GRISACEA = (0.95, 0.93, 0.88), (0.82, 0.74, 0.6), (0.86, 0.68, 0.46), (0.6, 0.57, 0.52)
CANT, ROJA, SALMON, ROSA = (0.95, 0.8, 0.7), (0.55, 0.1, 0.06), (0.9, 0.45, 0.3), (0.85, 0.42, 0.38)
BEIGE, GRIS, PIZARRA, AZUL, NARANJA = (0.75, 0.52, 0.32), (0.55, 0.56, 0.55), (0.12, 0.14, 0.16), (0.1, 0.22, 0.5), (0.85, 0.32, 0.05)
CLARA, TINTA, NOGAL, CAFE, FIERRO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.3, 0.13, 0.06), (0.2, 0.08, 0.05), (0.07, 0.07, 0.08)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)
oscura = de_vidrio((0.1, 0.1, 0.1), 3)
madera = de_tableros(NOGAL, 0.5, 4)
cancel = de_reja(FIERRO)
blanca_v = de_vidrio((0.85, 0.85, 0.82), 3)
E_ = lambda u, y=1.6: R(u - 0.3, u + 0.3, y, y + 0.6, BLANCA, ("E", 0.5, 0.36, ROJA), d=0.03)


def lamina_(color):
    """Portón de lámina acanalada."""
    return corre(color)


REDONDA = "Arial Rounded Bold.ttf"
arcada = lambda u: V(u, u + 1.5, 3.7, 5.0, hoja=oscura, reja=True, arco=0.2)

RECETAS = {
    # ---------------------------------------------- Block_Centro_11
    "MuroRojoGrafiti": casa("MuroRojoGrafiti", 8.0, ROJA, [arcada(1.6), arcada(5.2), arcada(9.0), arcada(12.4), *Grafos([("ZAK", 2.4, 1.7, 1.1, (0.75, 0.75, 0.75), REDONDA), ("SIROC", 6.4, 1.8, 0.95, (0.7, 0.7, 0.6), REDONDA), ("omar", 9.6, 2.2, 0.5, TINTA, MANO), ("lucas", 11.6, 2.4, 0.45, TINTA, MANO), ("90", 14.2, 1.6, 1.2, (0.25, 0.1, 0.4), REDONDA)])],
        marco=0, cornisa_=0.0, faroles=((0.6, 4.9),), manchas=((4.2, 0.8, 0.7), (8.4, 1.0, 0.6), (12.0, 0.7, 0.6), (3.5, 6.6, 0.8), (7.6, 7.0, 0.7), (11.2, 6.8, 0.8), (14.6, 7.2, 0.6))),
    "CocheraRoja": casa("CocheraRoja", 7.2, ROJA, [*[Pu(a, b, 2.25, de_tableros((0.55, 0.3, 0.14), 0.0, 4), marco=0) for a, b in ((0.7, 3.9), (4.3, 7.2), (7.6, 10.7))], Fr(0.4, 11.0, 2.3, 2.55, 0.04, BLANCA), *[V(u, u + 1.3, 3.8, 4.9, hoja=oscura, marco=CANT) for u in (0.9, 2.5, 4.4, 6.0, 7.9, 9.6)], *Grafos([("FABES", 2.2, 1.2, 0.9, (0.1, 0.4, 0.18), REDONDA)]), L("COCHERA EN SERVICIO", 5.75, 1.75, 0.14, BLANCA, NEGRITA, 1.6, -0.12), L("COCHERA EN SERVICIO", 9.1, 1.75, 0.14, BLANCA, NEGRITA, 1.6, -0.12)],
        marco=0, g=0.1, faroles=((9.3, 5.6),), manchas=((1.6, 6.3, 0.8), (4.6, 6.5, 0.9), (7.4, 6.2, 0.7), (10.0, 6.4, 0.8))),
    "CasaBalconBlanca": casa("CasaBalconBlanca", 7.4, ROJA, [Pu(0.9, 1.9, 2.6, madera), Pu(3.0, 6.0, 2.7, de_tableros(BLANCA, 0.0, 5)), Pu(7.0, 8.0, 2.6, cancel), Barandal(0.2, 8.4, 3.5, 0.9, BLANCA, 0.45), V(1.4, 2.6, 3.6, 5.8, marco=BLANCA, hoja=oscura), V(5.6, 6.8, 3.6, 5.8, marco=BLANCA, hoja=oscura)], marco=0, bajo=(3.3, BLANCA), cornisa_=0.5, c_cornisa=BLANCA, manchas=((4.0, 4.6, 0.5),)),
    "VoladoRojo": casa("VoladoRojo", 8.6, (0.5, 0.3, 0.2), [Pu(1.0, 2.2, 2.8, madera), M(2.9, 8.2, 0.75, 3.35, 0.02, (0.75, 0.1, 0.05)), M(0, 13.3, 3.5, 4.8, 0.9, BLANCA), *[V(u, u + 1.7, 5.7, 7.1, marco=0, hoja=oscura) for u in (0.8, 3.4, 7.2, 10.4)], R(9.3, 10.1, 1.3, 2.1, BLANCA, d=0.04), R(11.7, 12.6, 2.2, 2.6, (0.5, 0.06, 0.05), ("N. BRAVO", 0.5, 0.14, BLANCA), d=0.03)], marco=0, bajo=(3.5, (0.86, 0.72, 0.62)), zocalo=(0.75, (0.62, 0.5, 0.42)), medidores=((8.6, 1.6),)),
    # ---------------------------------------------- Block_Centro_17
    "CasaRosaVentanas": casa("CasaRosaVentanas", 7.2, ROSA, [Pu(0.95, 1.9, 2.7, de_tableros((0.85, 0.85, 0.82), 0.6, 3)), V(2.5, 4.5, 1.1, 2.8, marco=BLANCA, hoja=blanca_v, reja=True), V(2.5, 4.5, 4.4, 5.9, marco=BLANCA, hoja=blanca_v)], marco=CANT, g=0.14, cornisa_=0.5, c_cornisa=(0.6, 0.25, 0.2), zocalo=(0.75, BLANCA), medidores=((0.45, 1.6),)),
    "CocheraTejas": casa("CocheraTejas", 3.5, GRISACEA, [Pu(0.6, 4.2, 2.35, lamina_(CAFE)), Pu(5.0, 7.3, 2.35, lamina_(CAFE)), Pu(7.75, 8.7, 2.35, de_tablas(CAFE)), *[M(a, b, -0.4, 2.45, 0.12, (0.65, 0.28, 0.16), "concreto") for a, b in ((0.1, 0.55), (4.3, 4.9), (7.35, 7.7))], Tejas(0, 8.3, 2.75, 0.9, 0.7), RejaAlta(0.1, 9.1, 3.5, 1.4)], marco=0, pretil=0.1),
    "PortonBlanco": casa("PortonBlanco", 3.6, BLANCA, [Pu(0.3, 2.9, 2.5, de_reja((0.8, 0.8, 0.78))), E_(1.6, 2.6), RejaAlta(0.1, 3.1, 3.6, 0.5, (0.7, 0.7, 0.68))], marco=0, pretil=0.1),
    "CasaGrisPiedra": casa("CasaGrisPiedra", 7.2, BLANCA, [V(0.5, 3.2, 2.1, 3.1, marco=0, hoja=oscura, reja=True), Pu(3.8, 4.8, 3.0, madera), M(0, 5.7, 3.35, 3.55, 0.3, BLANCA), V(1.0, 2.2, 4.7, 6.2, marco=0, hoja=oscura), R(3.4, 4.7, 4.6, 6.3, (0.6, 0.18, 0.1), d=0.02)], marco=0, bajo=(3.4, (0.36, 0.4, 0.42)), faroles=((2.8, 4.6),)),
    "EsquinaBeige": casa("EsquinaBeige", 6.6, BEIGE, [Pu(10.4, 16.6, 2.6, de_tablas((0.35, 0.14, 0.06))), Tejas(9.8, 17.3, 2.95, 1.0, 0.6), M(0, 9.6, 3.6, 3.95, 0.25, BEIGE), *[V(a, b, 4.3, 5.8, marco=0, hoja=oscura) for a, b in ((0.7, 4.2), (5.0, 8.6), (9.5, 10.6), (11.6, 14.0), (14.6, 16.8))], M(0, 17.4, 5.95, 6.6, 0.5, BEIGE), E_(12.0, 1.9), E_(15.0, 1.9)],
        lados={4: [V(1.2, 4.6, 4.3, 5.8, marco=0, hoja=oscura), V(5.6, 9.4, 4.3, 5.8, marco=0, hoja=oscura), M(0, 11.5, 5.95, 6.6, 0.4, BEIGE), M(0, 11.5, 3.6, 3.95, 0.2, BEIGE)], 5: [M(0, 2.0, 5.95, 6.6, 0.4, BEIGE)], 6: [], 7: []}, marco=0, medidores=((9.2, 1.6),)),
    "BardaGris": casa("BardaGris", 3.7, GRIS, [*Grafos([("jasli", 6.6, 2.6, 0.5, (0.75, 0.65, 0.4), MANO)]), R(5.0, 5.8, 2.6, 2.9, CLARA, ("NO ANUNCIAR", 0.5, 0.09, TINTA), d=0.02), RejaAlta(0.1, 16.3, 3.7, 0.7)], marco=0, faroles=((0.7, 3.0), (15.6, 3.0)), pretil=0.1),
    "LadrilloTres": casa("LadrilloTres", 11.6, (0.62, 0.25, 0.12), [Pu(0.95, 2.2, 2.8, madera), Pu(3.4, 6.6, 2.9, de_tablas((0.45, 0.2, 0.1))), M(7.2, 8.0, 0.0, 2.9, 0.02, GRIS, "liso"), Pu(9.4, 13.2, 2.9, corre((0.35, 0.36, 0.38))), M(0, 14.2, 3.2, 3.55, 0.6, BLANCA), *[V(a, b, y, y + 1.6, marco=0, hoja=oscura) for y in (4.7, 8.0) for a, b in ((0.8, 4.8), (5.6, 9.6), (11.0, 13.4))], M(0, 14.2, 6.9, 7.2, 0.15, BLANCA), M(0, 14.2, 10.2, 10.5, 0.15, BLANCA), *[Pil(u, 0.35, None, 3.2, 0.1, BLANCA) for u in (0.2, 2.9, 8.5, 13.9)], E_(11.3, 1.5)], marco=0, bajo=(3.3, (0.7, 0.62, 0.52)), medidores=((2.6, 1.6),)),
    "CasaTablas": casa("CasaTablas", 5.8, (0.68, 0.46, 0.36), [Pu(0.95, 1.9, 2.4, de_tablas(TINTA)), V(2.3, 4.5, 1.2, 2.5, marco=0, hoja=blanca_v, reja=True), V(2.3, 4.3, 3.6, 4.9, marco=0, hoja=blanca_v, reja=True), M(0, 2.1, 2.7, 2.9, 0.6, BLANCA), *[Fr(u, u + 0.03, 0, 5.7, 0.015, (0.5, 0.35, 0.28)) for u in (0.6, 2.1, 3.0, 3.6, 4.6)]], marco=0),
    "CasaBlancaLaja": casa("CasaBlancaLaja", 6.4, BLANCA, [Pu(0.6, 3.4, 2.5, de_tableros((0.85, 0.85, 0.82), 0.35, 4), marco=(0.75, 0.5, 0.4)), Laja(3.75, 5.7, 0, 2.9), Laja(9.75, 11.1, 0, 2.9), Laja(12.75, 13.3, 0, 2.9), Pu(6.0, 9.4, 2.5, de_tableros((0.85, 0.85, 0.82), 0.35, 4), marco=(0.75, 0.5, 0.4)), Pu(11.4, 12.4, 2.5, de_tablas(TINTA), marco=(0.75, 0.5, 0.4)), M(0, 13.4, 2.95, 6.4, 0.3, BLANCA),
        *[q for u in (1.5, 5.4, 8.4, 11.3) for q in (R(u, u + 0.95, 4.0, 5.6, (0.03, 0.05, 0.07), d=0.31), Fr(u - 0.18, u, 3.9, 5.7, 0.38, CANT), Fr(u + 0.95, u + 1.13, 3.9, 5.7, 0.38, CANT), Fr(u - 0.25, u + 1.2, 3.65, 3.95, 0.46, CANT), Fr(u - 0.22, u + 1.17, 5.65, 5.8, 0.4, CANT))], E_(2.0, 1.6), E_(7.7, 1.6)], marco=0, g=0.22),
    "BardaCrema": casa("BardaCrema", 5.2, CREMA, [*[V(u, u + 0.95, 1.2, 2.8, marco=0, hoja=oscura, reja=True) for u in (1.8, 4.9, 13.8, 16.5)], Pu(7.4, 12.5, 3.4, de_tablas(TINTA)), E_(10.6, 2.0), L("LAS 24 HRS.", 10.6, 1.85, 0.16, BLANCA, NEGRITA, 1.1, -0.15), R(3.5, 4.0, 2.0, 2.5, NOGAL, d=0.04)], marco=0, zocalo=(0.95, BLANCA), faroles=((6.2, 4.0), (13.6, 4.0), (2.6, 4.0)), manchas=((3.2, 1.0, 0.3), (15.6, 0.9, 0.3))),
    "PuertaVerde": casa("PuertaVerde", 7.6, HUESO, [Pu(0.95, 3.8, 3.0, de_tableros((0.03, 0.38, 0.16), 0.55, 4)), M(0, 4.7, 3.4, 7.6, 0.25, (0.88, 0.86, 0.7)), R(0.6, 4.0, 4.6, 6.2, (0.03, 0.05, 0.07), d=0.27), *[Fr(0.6 + i * 0.85, 0.65 + i * 0.85, 4.6, 6.2, 0.33, (0.12, 0.3, 0.14)) for i in range(5)], E_(3.2, 1.8)], marco=0),
    "MuroGrisViejo": casa("MuroGrisViejo", 5.3, GRISACEA, [*Grafos([("SPARK", 2.0, 2.3, 0.7, (0.4, 0.4, 0.42), MANO), ("ONES", 5.4, 1.9, 1.4, (0.42, 0.6, 0.3), REDONDA), ("Arete", 11.5, 1.9, 0.6, TINTA, MANO)]), V(8.6, 10.0, 0.9, 3.0, hoja=blanca_v, reja=True), Pu(12.4, 13.3, 2.8, madera)], marco=CANT, g=0.18, cornisa_=0.0, manchas=((3.6, 0.8, 0.5), (7.4, 3.8, 0.6), (10.9, 4.2, 0.5), (0.9, 4.1, 0.4))),
    "CasaOcreZaragoza": casa("CasaOcreZaragoza", 6.0, (0.82, 0.58, 0.26), [Pu(1.0, 2.1, 2.5, de_tablas(NOGAL)), Pu(7.0, 9.9, 2.6, de_tablas(CAFE)), V(3.2, 5.2, 1.1, 2.5, marco=0, hoja=oscura, reja=True), V(2.0, 3.6, 3.9, 5.2, marco=0, hoja=oscura), V(6.4, 8.4, 3.9, 5.2, marco=0, hoja=oscura)], marco=0, medidores=((2.6, 1.6),)),
    # ---------------------------------------------- Block_Centro_19
    "CasaFajasSalmon": casa("CasaFajasSalmon", 5.0, (0.8, 0.68, 0.48), [V(0.9, 2.6, 0.4, 2.8, marco=SALMON, hoja=cancel), Pu(3.9, 5.0, 2.6, cancel), V(6.2, 8.4, 1.1, 2.7, marco=SALMON, hoja=oscura, reja=True), V(11.1, 12.1, 2.4, 3.1, marco=0, hoja=de_tablas((0.4, 0.2, 0.16))), R(5.4, 5.7, 2.4, 2.6, AZUL, ("194", 0.5, 0.12, BLANCA), d=0.02)], marco=SALMON, g=0.2, fajas=((1.0, 1.2, 0.015, SALMON), (4.75, 5.0, 0.02, SALMON)), manchas=((9.6, 3.9, 0.3),)),
    "CocheraAmarilla": casa("CocheraAmarilla", 4.6, (0.9, 0.66, 0.26), [Pu(0.5, 3.1, 2.5, de_tableros((0.85, 0.85, 0.82), 0.4, 2)), Pu(3.5, 4.4, 2.5, de_tableros((0.85, 0.85, 0.82), 0.4, 2)), Tejas(0, 4.8, 2.9, 0.8, 0.5)], marco=0),
    "CasaNaranjaBalcon": casa("CasaNaranjaBalcon", 6.6, NARANJA, [Pu(0.9, 1.9, 2.5, madera), Pu(2.8, 6.4, 2.6, de_tableros((0.85, 0.85, 0.82), 0.0, 5)), Barandal(0.3, 6.9, 3.3, 0.9), V(2.8, 5.8, 3.4, 5.5, marco=0, hoja=oscura), M(0, 7.2, 5.9, 6.6, 0.9, NARANJA)], marco=0),
    "CasaAzulJardin": casa("CasaAzulJardin", 6.2, AZUL, [V(0.6, 2.3, 4.2, 5.8, marco=0, hoja=blanca_v), V(3.6, 5.2, 1.4, 2.8, marco=BLANCA, hoja=blanca_v, reja=True, arco=0.25), Tejas(0, 5.8, 3.1, 0.5, 0.25), Pu(6.2, 7.2, 2.5, de_reja(BLANCA)), V(7.6, 9.6, 1.0, 2.7, marco=0, hoja=cancel), M(5.8, 10.2, 0, 0.95, 0.03, (0.75, 0.42, 0.34), "concreto"), Tejas(5.8, 7.4, 2.8, 0.5, 0.25), Pil(10.0, 0.35, None, 4.2, 0.05, AZUL)], marco=0, medidores=((5.6, 1.5),)),
    "CasonaEncalada": casa("CasonaEncalada", 7.0, BLANCA, [Pu(0.95, 3.3, 2.7, lamina_((0.22, 0.07, 0.04)), marco=0), V(4.8, 6.4, 1.3, 3.4, hoja=madera, reja=True, marco=BLANCA), Copete(4.4, 6.8, 3.75, BLANCA), Pu(10.6, 12.0, 2.9, madera), Copete(10.1, 12.5, 4.1, BLANCA), L("170", 10.0, 2.2, 0.3, TINTA, MANO, None, 0.008)], marco=BLANCA, g=0.2, cornisa_=0.4, c_cornisa=BLANCA, manchas=((9.2, 5.8, 0.6), (12.9, 1.9, 0.6), (8.6, 0.6, 0.5), (3.8, 4.8, 0.5), (13.5, 5.0, 0.5), (7.8, 3.3, 0.3)), medidores=((3.7, 1.7),)),
    "ModernaGris": casa("ModernaGris", 11.5, (0.7, 0.72, 0.72), [Pu(1.0, 5.6, 2.8, de_tablas(PIZARRA)), M(0, 7.2, 3.0, 3.7, 0.3, PIZARRA), Pil(0.4, 0.5, None, 3.0, 0.28, PIZARRA), Pil(6.3, 0.6, None, 3.0, 0.28, PIZARRA), *[V(u, u + 0.6, 4.2, 10.8, marco=0, hoja=de_tablas((0.3, 0.31, 0.31))) for u in (1.4, 5.8)]],
        lados={1: [], 2: [], 3: [], 4: [], 5: [V(a, a + 2.6, y, y + 1.6, marco=0, hoja=aluminio) for y in (4.4, 6.8, 9.2) for a in (0.8, 4.2, 7.6, 11.0)]}, marco=0, bajo=(3.7, (0.5, 0.5, 0.48))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("nicolas_bravo").construir(RECETAS)
