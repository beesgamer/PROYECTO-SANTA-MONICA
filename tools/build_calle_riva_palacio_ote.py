"""Calle riva_palacio_ote: Riva Palacio de Nicolás Bravo al Eje Cavadas (zona 2). Referencias: refs/calles/10_riva_palacio, a06 a a13.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_riva_palacio_ote.py [-- CoralCantera ...]

Acera norte (Block_Cuestas_02) y acera sur (Block_Cuestas_04); dentro de CasaTejaVerde va la CasaSegura del juego (tools/place_interiores.gd). Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

PALIDA, MENTA, CORAL_C, OCRE = (0.82, 0.55, 0.5), (0.45, 0.7, 0.52), (0.88, 0.42, 0.32), (0.72, 0.46, 0.14)
GRIS_C, GRIS_V, ROJA, NARANJA_V, BEIGE = (0.52, 0.52, 0.52), (0.28, 0.33, 0.33), (0.6, 0.14, 0.1), (0.75, 0.24, 0.12), (0.85, 0.62, 0.42)
blanca_v = de_vidrio((0.85, 0.85, 0.82), 3)
lamina = corre(CLARA)
blanca_l = de_tableros((0.85, 0.86, 0.86), 0.45, 1)
parda = corre((0.2, 0.14, 0.11))
E_ = lambda u, y=1.6: R(u - 0.28, u + 0.28, y, y + 0.56, BLANCA, ("E", 0.5, 0.34, ROJA), d=0.03)

VERDE_AGUA, PORTON = (0.56, 0.8, 0.64), (0.36, 0.22, 0.09)


def altos_teja(m, f, n):
    """Segundo piso remetido tras la terraza: teja corrida, ventanal, chimenea de piedra, macetas y el costado alto."""
    Y, atras = n.piso + 3.7, lambda k: Frente(tuple(np.array(f.a) - np.array(f.n) * k), tuple(np.array(f.b) - np.array(f.n) * k))
    g = atras(3.4)
    hs = [(5.0, 6.6, Y + 0.5, Y + 1.9), (7.0, 9.4, Y + 0.5, Y + 1.9)]
    muro(m, g, 4.0, 10.28, Y - 0.4, Y + 2.5, hs, color=VERDE_AGUA)
    for u, e in ((4.0, -1), (10.28, 1)):
        m.plano(lambda k, y: g(u, y, -k), 0, 5.55, Y - 0.4, Y + 2.5, g.dir(e, 0, 0), "estuco", VERDE_AGUA)
    m.plano(lambda u, y: g(u, y, -5.55), 4.0, 10.28, Y - 0.4, Y + 2.5, g.dir(0, 0, -1), "estuco", VERDE_AGUA)
    m.plano(lambda u, k: g(u, Y + 2.5, -k), 4.0, 10.28, 0, 5.55, g.dir(0, 1, 0), "azotea", (0.9, 0.86, 0.8))
    for h in hs:
        derrame(m, g, h, 0.15, "estuco", VERDE_AGUA)
        blanca_v(m, g, h, -0.14)
    Tejas(3.7, 10.28, 5.85, 0.9, 0.5)["f"](m, g, n)
    caja(m, g, 3.0, 4.0, Y - 0.4, Y + 2.9, -0.9, 0.1, "concreto", (0.3, 0.29, 0.28), "uUYdD")  # chimenea de piedra negra
    if not lejos():
        al = np.random.default_rng(4)
        for i in range(5):
            for j in range(9):
                u, y, t = 3.05 + 0.19 * i, Y - 0.3 + 0.35 * j, al.uniform(0.6, 1.2)
                caja(m, g, u, u + 0.16, y, y + 0.3, 0.1, 0.1 + 0.05 * t, "concreto", [0.28 * t] * 3, "uUyYD")
    # Costado alto del vecino: escalonado hacia el fondo.
    for k0, k1, alto in ((0.0, 2.2, 0.55), (2.2, 9.0, 2.3)):
        b = atras(k0)
        caja(m, b, 0.0, 0.22, Y - 0.2, Y + alto, -(k1 - k0), 0, "estuco", VERDE_AGUA, "uUYdD")
    tinaco(m, f, 8.4, -6.6, Y + 2.5)
    Seto(1.0, 3.8, 3.5, 4.5, 0.4, 5)["f"](m, atras(1.6), n)
    Seto(4.4, 9.8, 3.6, 4.1, 0.3, 9)["f"](m, atras(2.4), n)


RECETAS = {
    # ---------------------------------------------- acera norte
    "RosaPalida": casa("RosaPalida", 6.0, PALIDA, [Pu(0.9, 2.0, 2.9, madera), Copete(0.5, 2.4, 3.15, CANT), Sillar(2.9, 3.4, 0, 5.8, CANT)], marco=CANT, g=0.2, cornisa_=0.4, c_cornisa=CANT),
    "VerdeTejasAzules": casa("VerdeTejasAzules", 9.4, MENTA, [Pu(0.8, 3.2, 2.7, de_reja((0.75, 0.7, 0.5)), arco=0.3), Pu(3.6, 4.5, 2.7, de_reja((0.75, 0.7, 0.5)), arco=0.2), V(4.9, 6.1, 1.1, 2.7, marco=0, hoja=oscura, reja=True, arco=0.2), Tejas(0.0, 2.0, 3.2, 0.7, 0.5, (0.2, 0.3, 0.42)), M(2.0, 4.8, 3.7, 6.9, 0.55, MENTA), *[R(u, u + 0.85, 4.4, 5.9, (0.03, 0.05, 0.07), d=0.56) for u in (2.35, 3.55)], *[X(lambda m, f, n, u=u: reja(m, f, (u, u + 0.85, n.piso + 4.4, n.piso + 5.9), 0.6)) for u in (2.35, 3.55)], M(1.9, 4.9, 3.6, 3.75, 0.7, BLANCA), Balaustrada(4.9, 6.5, 3.6, CANT), V(5.2, 6.2, 3.7, 5.7, marco=0, hoja=oscura, arco=0.3), Tejas(2.0, 6.6, 6.9, 0.8, 0.4, (0.3, 0.16, 0.12)), V(5.0, 6.0, 7.4, 8.6, marco=0, hoja=oscura, reja=True, arco=0.3), V(0.5, 1.3, 4.6, 5.8, marco=0, hoja=oscura, arco=0.25), Seto(4.8, 6.6, -0.2, 2.2, 0.45, 6)], marco=0),
    "CoralCantera": casa("CoralCantera", 5.9, CORAL_C, [Pu(1.6, 2.6, 3.1, de_tableros((0.3, 0.12, 0.07), 0.8, 3)), Dintel(1.2, 3.0, 3.3, CANT, 0.45), V(4.2, 5.3, 0.4, 3.1, hoja=oscura, reja=True), Dintel(3.8, 5.7, 3.3, CANT, 0.45), Pu(6.8, 10.2, 3.4, de_tableros((0.2, 0.09, 0.05), 0.0, 4)), Copete(6.3, 10.7, 3.75, CANT), Pu(11.2, 12.2, 3.1, de_tableros((0.2, 0.09, 0.05), 0.8, 3)), Dintel(10.85, 12.55, 3.3, CANT, 0.45), R(9.0, 9.7, 2.3, 2.75, TINTA, ("NO ESTACIONARSE", 0.5, 0.08, BLANCA, NEGRITA, 0.6), d=-0.12), R(5.95, 6.3, 2.4, 2.7, CANT, d=0.05), *[Fr(a, b, 1.2, 5.3, 0.015, (0.62, 0.46, 0.4)) for a, b in ((0.1, 0.4), (12.6, 12.9))], Fr(0.1, 12.9, 5.2, 5.4, 0.015, (0.62, 0.46, 0.4))], marco=CANT, g=0.24, cornisa_=0.7, c_cornisa=CANT, zocalo=(1.2, (0.85, 0.36, 0.28)), medidores=((0.7, 1.7), (1.0, 1.7))),
    "CocheraAbierta": casa("CocheraAbierta", 6.2, (0.74, 0.7, 0.66), [Pu(0.3, 1.3, 2.4, de_tableros(BLANCA, 0.0, 3)), Pu(1.6, 5.8, 2.6, corre((0.45, 0.35, 0.3))), *[M(0.2, 6.0, 2.75 + 0.24 * i, 2.95 + 0.24 * i, 0.3, (0.45, 0.35, 0.3), "liso") for i in range(5)], Pil(6.3, 0.4, None, 6.1, 0.05, BLANCA), M(6.2, 6.4, 3.2, 5.8, 0.6, BLANCA, "liso")], marco=0, manchas=((3.2, 5.3, 0.4),)),
    "AzulBarandal": casa("AzulBarandal", 7.0, (0.05, 0.16, 0.24), [Pu(0.3, 2.8, 2.7, lamina), Pu(3.1, 3.9, 2.6, de_vidrio((0.75, 0.75, 0.75), 1)), M(0, 4.3, 3.05, 3.4, 0.7, GRIS_C), Barandal(0.05, 4.25, 3.45, 0.75, BLANCA), V(0.5, 1.5, 4.3, 5.5, marco=0, hoja=oscura), V(2.3, 3.4, 4.3, 5.5, marco=0, hoja=oscura), M(0, 4.3, 6.4, 6.7, 0.7, (0.05, 0.16, 0.24))], marco=0, bajo=(3.1, GRIS_C)),
    "OcrePorton": casa("OcrePorton", 7.2, OCRE, [Pu(0.8, 4.1, 2.9, de_tableros((0.13, 0.08, 0.06), 0.6, 1)), Arquivolta(2.45, 2.2, 1.9, (0.13, 0.08, 0.06), 0.1), M(0, 4.5, 3.2, 4.5, 0.4, OCRE), Pil(0.35, 0.7, None, 3.2, 0.04, BLANCA), corrida(0.8, 2.6, 4.6, 6.3), corrida(3.0, 4.1, 4.6, 6.3)], marco=0, bajo=(3.2, BLANCA), medidores=((0.6, 1.5), (4.3, 1.5))),
    "PasoPatio": casa("PasoPatio", 3.6, BLANCA, [Pu(0.4, 4.0, 2.9, cancel), M(4.4, 6.6, 2.2, 3.6, 0.03, (0.6, 0.28, 0.16), "concreto"), Lamina(0.3, 4.2, 3.1, 3.55, (0.4, 0.42, 0.42)), RejaAlta(0.1, 6.5, 3.6, 0.5)], marco=0, pretil=0.1, manchas=((5.4, 1.2, 0.5),)),
    "VerdeCocheras": casa("VerdeCocheras", 7.2, (0.28, 0.5, 0.32), [Pu(0.2, 1.9, 2.6, blanca_l), Pu(2.4, 5.1, 2.6, blanca_l), V(0.5, 2.0, 4.2, 5.4, marco=0, hoja=blanca_v), V(3.3, 4.9, 4.2, 5.4, marco=0, hoja=blanca_v), R(5.2, 5.75, 1.1, 1.9, BLANCA, d=0.1)], marco=0),
    "BlancaAzulVieja": casa("BlancaAzulVieja", 7.4, (0.8, 0.76, 0.72), [Pu(1.5, 3.4, 2.6, parda), V(0.3, 3.4, 4.5, 6.2, marco=(0.4, 0.2, 0.12), hoja=de_vidrio((0.35, 0.18, 0.1), 3)), M(0, 3.8, 3.5, 4.4, 0.4, (0.75, 0.72, 0.68)), M(0.05, 1.3, -0.3, 1.9, 0.015, (0.05, 0.22, 0.6))], marco=0, manchas=((2.0, 3.2, 0.5), (0.8, 2.6, 0.4), (3.3, 6.8, 0.4))),
    "GrisJardinera": casa("GrisJardinera", 7.0, (0.34, 0.33, 0.32), [Pu(1.6, 3.2, 2.6, cancel), V(3.5, 5.5, 0.9, 2.5, marco=0, hoja=oscura, reja=True), M(0.1, 7.7, 2.95, 3.9, 0.55, (0.34, 0.33, 0.32)), V(0.4, 2.0, 4.0, 5.8, marco=0, hoja=blanca_v), Barandal(2.6, 6.8, 3.95, 0.6), Seto(2.8, 6.6, 3.9, 4.7, 0.6, 8), V(3.2, 6.2, 4.1, 6.0, marco=0, hoja=oscura)], marco=0, bajo=(2.95, BLANCA), zocalo=(0.75, (0.85, 0.6, 0.25)), medidores=((6.9, 1.6),), manchas=((6.4, 6.5, 0.4),)),
    "NaranjaPorton": casa("NaranjaPorton", 5.2, (0.75, 0.42, 0.12), [Pu(0.2, 3.1, 2.7, parda), M(0, 3.4, 2.8, 3.1, 0.25, (0.5, 0.28, 0.1)), *Grafos([("KOZ", 1.2, 1.3, 0.4, CLARA, REDONDA)])], marco=0, manchas=((1.4, 4.4, 0.4),)),
    "RosaBelleza": casa("RosaBelleza", 7.4, (0.9, 0.66, 0.74), [Pu(1.0, 2.5, 2.5, aluminio), V(4.2, 7.2, 0.9, 2.2, marco=0, hoja=oscura, reja=True), R(4.1, 7.4, 2.35, 3.2, BLANCA, ("Aura Rosa", 0.62, 0.34, (0.6, 0.42, 0.15), MANO, 1.9), ("ESTUDIO DE BELLEZA", 0.2, 0.12, (0.6, 0.42, 0.15), FINA, 1.6), d=0.18), Pu(7.8, 8.6, 2.5, de_reja(BLANCA)), M(0, 9.6, 3.35, 3.8, 0.9, (0.9, 0.66, 0.74)), Barandal(0.05, 9.55, 3.85, 0.9, BLANCA), M(0.02, 9.58, 3.8, 7.3, 0.015, (0.12, 0.5, 0.48)), V(0.8, 1.7, 3.9, 6.0, marco=0, hoja=aluminio), V(2.8, 4.4, 4.5, 6.0, marco=0, hoja=blanca_v), V(5.8, 8.2, 4.5, 6.0, marco=0, hoja=blanca_v)], marco=0, medidores=((0.6, 1.6),)),
    # ---------------------------------------------- acera sur (u = 0 al oriente)
    "EstacionamientoMalla": casa("EstacionamientoMalla", 3.4, (0.72, 0.7, 0.67), [Pu(2.2, 7.2, 2.8, cancel), Malla_(7.6, 23.8, 0.1, 2.5, 3.2), Malla_(0.1, 1.9, 0.1, 2.5, 1.8), R(9.0, 14.0, 1.9, 2.6, (0.12, 0.35, 0.6), ("ESTACIONAMIENTO PÚBLICO", 0.5, 0.3, BLANCA, NEGRITA, 4.4), d=0.14), Lamina(15.0, 23.6, 3.0, 3.4, (0.4, 0.42, 0.44))], marco=0, reg="concreto", pretil=0.1, manchas=((10.2, 1.0, 0.6), (17.0, 1.6, 0.7), (21.0, 0.8, 0.6))),
    "CasaTejaVerde": casa("CasaTejaVerde", 4.0, VERDE_AGUA, [Pu(7.9, 9.1, 2.45, de_tablas(PORTON), libre=True), Lamina(0.45, 7.85, -0.3, 2.95, PORTON), Lamina(9.15, 9.75, -0.3, 2.95, PORTON), Lamina(7.85, 9.15, 2.5, 2.95, PORTON), *[Fr(a, b, -0.3, 2.5, 0.09, [0.7 * k for k in PORTON]) for a, b in ((4.05, 4.15), (7.8, 7.9), (9.1, 9.2))], Fr(0.4, 9.8, 2.95, 3.05, 0.1, [0.7 * k for k in PORTON]), Tejas(0.1, 10.2, 3.05, 0.85, 0.75), X(altos_teja)], marco=0, pretil=0.3, sube=0.06, medidores=((9.98, 1.6),)),
    "EdificioGrisRejas": casa("EdificioGrisRejas", 11.6, GRIS_V, [Pu(0.8, 5.0, 3.0, cancel), Pu(6.6, 9.6, 3.0, cancel), R(2.4, 4.4, 2.0, 2.7, BLANCA, ("Daniela Luna", 0.6, 0.22, TINTA, MANO, 1.5), ("BEAUTY STUDIO", 0.22, 0.1, TINTA, FINA, 1.1), d=0.05), Pil(5.8, 0.9, None, 11.4, 0.18, (0.2, 0.24, 0.25)), *[corrida(a, b, y, y + 2.2) for y in (4.0, 7.6) for a, b in ((0.7, 5.1), (6.6, 10.3))], M(0, 11.0, 3.2, 3.5, 0.12, GRIS_V), M(0, 11.0, 6.7, 7.1, 0.35, (0.2, 0.24, 0.25)), M(0, 11.0, 10.4, 10.8, 0.35, (0.2, 0.24, 0.25))], marco=0),
    "BlancaRojaVolada": casa("BlancaRojaVolada", 7.2, BLANCA, [Pu(0.4, 7.4, 2.7, de_reja((0.3, 0.14, 0.08))), M(0, 8.0, 2.9, 3.3, 0.5, ROJA), M(0, 8.0, 3.4, 4.3, 0.5, BLANCA), corrida(3.6, 7.4, 4.4, 5.7), V(1.2, 2.2, 4.4, 5.7, marco=0, hoja=aluminio), M(0, 8.0, 6.2, 7.2, 0.6, ROJA)], marco=0),
    "NaranjaCubos": casa("NaranjaCubos", 9.8, NARANJA_V, [Pu(0.5, 1.5, 2.6, de_tableros(BLANCA, 0.5, 3), arco=0.2), V(2.2, 4.5, 0.9, 2.6, marco=0, hoja=blanca_v, reja=True), M(0.05, 2.1, 3.2, 8.4, 0.5, (0.85, 0.34, 0.2)), V(2.6, 3.9, 3.4, 5.8, marco=0, hoja=oscura), V(2.6, 3.9, 6.6, 8.8, marco=0, hoja=oscura), M(2.3, 4.9, 6.1, 6.4, 0.6, NARANJA_V), Barandal(2.3, 4.9, 6.4, 0.6, BLANCA), M(4.2, 4.95, 3.2, 5.9, 0.35, (0.85, 0.34, 0.2)), Seto(2.2, 4.7, -0.1, 0.7, 0.35, 7)], marco=0),
    "BeigeCochera": casa("BeigeCochera", 7.2, BEIGE, [Pu(0.6, 1.5, 2.6, de_reja(BLANCA)), Pu(2.1, 5.0, 2.6, de_tableros((0.82, 0.7, 0.55), 0.0, 4)), V(0.7, 1.5, 3.7, 5.6, hoja=de_reja(BLANCA), arco=0.3), V(2.8, 4.5, 4.1, 5.4, hoja=blanca_v, reja=True), M(0.2, 2.0, 3.1, 3.4, 0.35, CANT), *[Pil(u, 0.28, None, 3.1, 0.12, CANT) for u in (0.25, 1.85, 5.35)]], marco=CANT, g=0.14, cornisa_=0.3, c_cornisa=BEIGE, medidores=((5.1, 1.7),)),
    "EncaladaOndas": casa("EncaladaOndas", 6.6, (0.82, 0.8, 0.78), [Pu(0.8, 1.9, 2.7, cancel), Pu(2.6, 4.6, 2.5, lamina), E_(3.4, 1.6), V(1.8, 3.2, 4.2, 5.2, marco=0, hoja=cancel), Ondas(0, 5.6, 6.5, 3, (0.82, 0.8, 0.78), 0.45, (0.7, 0.66, 0.62)), Pil(5.0, 0.12, None, 3.0, 0.1, GRIS_C)], marco=0, bajo=(3.1, (0.36, 0.39, 0.42)), manchas=((4.2, 5.4, 0.5), (0.9, 4.0, 0.5), (3.4, 3.6, 0.4)), medidores=((0.4, 1.7),)),
    "PasoLadrillo": casa("PasoLadrillo", 3.9, (0.6, 0.5, 0.4), [Pu(0.4, 3.5, 2.5, de_reja((0.12, 0.1, 0.09))), Pu(3.75, 4.6, 2.5, de_reja((0.12, 0.1, 0.09))), M(0, 4.95, 2.7, 3.9, 0.25, (0.62, 0.5, 0.36), "concreto")], marco=0, reg="concreto", pretil=0.1, manchas=((0.2, 1.2, 0.2),)),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("riva_palacio_ote").construir(RECETAS)
