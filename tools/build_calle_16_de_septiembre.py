"""Calle 16_de_septiembre (y Manuel Doblado). Referencias: refs/calles/15_16_de_septiembre.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_16_de_septiembre.py [-- ColegioAzul ...]

Manuel Doblado: CasaLosetaLila … CasaRosaCelosia (Block_Centro_15) y RuinaEncalada … CocheraConcretoAlta (Block_Centro_18).
16 de Septiembre: CasaGrisObra … LoteGrafiti (Block_Centro_18) y NotariaZigzag … RuinaBalconRosa (Block_Centro_20).
Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

OCRE, AZUL_REY, LILA, LIMON = (0.72, 0.36, 0.12), (0.04, 0.2, 0.6), (0.62, 0.6, 0.68), (0.36, 0.55, 0.06)


def Zigzag(u0, u1, y0, y1, color=(0.72, 0.52, 0.38)):
    """Panel de concreto con relieve en zigzag."""
    def f_(m, f, n):
        Y, p = n.piso, 0.42
        caja(m, f, u0, u1, Y + y0, Y + y1, 0, 0.05, "concreto", color, "uUyYD")
        if lejos():
            return
        for i in range(int((u1 - u0) / p)):
            u = u0 + p * (i + 0.5)
            for j in range(int((y1 - y0) / 0.3)):
                y, s = Y + y0 + 0.3 * j, 0.1 if j % 2 else -0.1
                q = [(u - s, y), (u - s + 0.07, y), (u + s + 0.07, y + 0.3), (u + s, y + 0.3)]
                m.cara([f(a, b, 0.09) for a, b in q], f.dir(0, 0, 1), "concreto", [1.15 * c for c in color])
                m.cara([f(q[1][0], q[1][1], 0.05), f(q[2][0], q[2][1], 0.05), f(q[2][0], q[2][1], 0.09), f(q[1][0], q[1][1], 0.09)], f.dir(1, 0, 0), "concreto", [0.5 * c for c in color])
    return X(f_)


def Tachones(u0, u1, y0, y1, color, semilla=3):
    """Muro con tabletas y discos en relieve."""
    def f_(m, f, n):
        if lejos():
            return
        al = np.random.default_rng(semilla)
        for u in np.arange(u0 + 0.5, u1 - 0.3, 0.75):
            for y in np.arange(y0 + 0.3, y1 - 0.2, 0.55):
                a, b = u + al.uniform(-0.15, 0.15), n.piso + y + al.uniform(-0.08, 0.08)
                if al.random() < 0.3:
                    k = [f(a + 0.14 * math.cos(i * math.pi / 5), b + 0.14 * math.sin(i * math.pi / 5), 0.08) for i in range(10)]
                    m.cara(k, f.dir(0, 0, 1), "concreto", [0.75 * c for c in color])
                else:
                    caja(m, f, a - 0.2, a + 0.2, b - 0.11, b + 0.11, 0, 0.06, "concreto", color, "uUyYD")
    return X(f_)


def Lamas(u0, u1, y0, y1, d=0.5, color=(0.3, 0.2, 0.18)):
    """Antepecho volado de tablillas horizontales."""
    def f_(m, f, n):
        Y = n.piso
        caja(m, f, u0, u1, Y + y0, Y + y1, 0, d, "concreto", color, "uUyYD")
        if not lejos():
            for y in np.arange(y0 + 0.04, y1 - 0.06, 0.16):
                caja(m, f, u0, u1, Y + y, Y + y + 0.09, d, d + 0.04, "concreto", [1.5 * c for c in color], "uUyYD")
    return X(f_)


def Loseta(u0, u1, y0, y1, color=LILA, semilla=1, paso=0.3):
    """Recubrimiento de loseta en varios tonos."""
    def f_(m, f, n):
        k, j = max(1, round((u1 - u0) / paso)), max(1, round((y1 - y0) / paso))
        if lejos():
            k = j = 1
        al = np.random.default_rng(semilla)
        for i in range(k):
            for o in range(j):
                p, q, r, t = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k, n.piso + y0 + (y1 - y0) * o / j, n.piso + y0 + (y1 - y0) * (o + 1) / j
                m.cara([f(p, r, 0.02), f(q, r, 0.02), f(q, t, 0.02), f(p, t, 0.02)], f.dir(0, 0, 1), "liso", [c * al.uniform(0.7, 1.1) for c in color])
    return X(f_)


rolada = lambda c=BLANCA: de_tableros(c, 0, 5)
RECETAS = {
    # ------------------------------------------------ Manuel Doblado, B15
    "CasaLosetaLila": casa("CasaLosetaLila", 6.8, HUESO, [Pu(1.4, 3.2, 2.7, de_reja(BLANCA)), Loseta(0.05, 4.0, 3.1, 4.3), Loseta(0.05, 4.0, 5.9, 6.75, semilla=2), V(0.4, 3.7, 4.4, 5.8, marco=0, hoja=aluminio)],
        lados={3: [V(1.2, 3.0, 1.0, 2.5, marco=0, hoja=aluminio, reja=True), V(4.4, 6.2, 1.0, 2.5, marco=0, hoja=aluminio), Loseta(3.4, 6.95, 3.1, 4.3, semilla=4), V(3.8, 6.6, 4.4, 5.8, marco=0, hoja=aluminio)], 4: [Loseta(0.02, 3.0, 3.1, 4.3, semilla=5)], 5: [Loseta(0.02, 2.95, 3.1, 4.3, semilla=6)]}, marco=0),
    "CasaRejaRombos": casa("CasaRejaRombos", 6.6, (0.82, 0.66, 0.38), [Pu(0.4, 3.8, 2.8, de_reja(BLANCA)), *[M(a, b, 1.0 + c, 1.35 + c, -0.1, BLANCA) for a, b, c in ((0.9, 1.9, 0), (1.2, 1.6, 0.35), (1.2, 1.6, -0.35), (2.3, 3.3, 0), (2.6, 3.0, 0.35), (2.6, 3.0, -0.35))], V(0.15, 0.8, 3.4, 6.2, marco=0, hoja=oscura, reja=True), V(3.3, 3.95, 3.4, 6.2, marco=0, hoja=oscura, reja=True), M(0.95, 3.15, 3.2, 6.5, 0.35, (0.82, 0.62, 0.34))], marco=0),
    "CasaCremaCochera": casa("CasaCremaCochera", 6.6, (0.9, 0.74, 0.42), [Pu(0.6, 1.55, 2.7, de_reja(BLANCA)), Pu(2.2, 4.8, 2.5, rolada()), V(0.6, 1.5, 4.3, 5.3, marco=0, hoja=oscura, reja=True), V(2.5, 4.3, 4.3, 5.3, marco=0, hoja=aluminio, reja=True)], marco=0, medidores=((1.85, 1.7),), manchas=((4.7, 4.0, 0.4),)),
    "CocheraOcre": casa("CocheraOcre", 6.4, (0.75, 0.42, 0.1), [Pu(0.35, 2.65, 2.4, rolada()), V(0.35, 2.65, 2.55, 2.9, marco=0, hoja=oscura, reja=True)], marco=0, manchas=((1.6, 4.8, 0.6),)),
    "CasaAmarillaRejas": casa("CasaAmarillaRejas", 4.2, (0.9, 0.55, 0.08), [Pu(0.4, 1.4, 2.7, de_reja(BLANCA)), V(2.0, 3.7, 1.2, 2.6, marco=(0.5, 0.3, 0.2), hoja=aluminio, reja=True), V(4.2, 5.9, 1.2, 2.6, marco=(0.5, 0.3, 0.2), hoja=aluminio, reja=True), M(0, 6.4, 3.75, 4.0, 0.25, (0.7, 0.4, 0.06)), RejaAlta(0.1, 6.3, 4.2, 1.4, BLANCA)], marco=0, g=0.12),
    "MuroBlancoModerno": casa("MuroBlancoModerno", 3.9, BLANCA, [Pu(0.4, 3.1, 2.7, de_tableros((0.42, 0.38, 0.34), 0, 3)), Pu(3.7, 4.65, 3.1, de_tablas((0.38, 0.35, 0.32))), Fr(6.9, 7.1, 0.2, 3.6, 0.02, (0.7, 0.52, 0.36)), *[Fr(u, u + 0.14, 3.3, 3.6, 0.04, (0.6, 0.5, 0.4)) for u in (1.2, 5.4, 6.2)]], marco=0),
    "CasaRosaCelosia": casa("CasaRosaCelosia", 6.4, (0.95, 0.5, 0.36), [Pu(0.4, 3.1, 2.7, de_tablas((0.2, 0.06, 0.04))), V(3.5, 7.0, 1.0, 2.6, marco=0, hoja=de_vidrio((0.5, 0.5, 0.5), 6)), M(0, 7.5, 3.0, 3.2, 0.25, (0.8, 0.36, 0.25)), V(0.4, 2.8, 4.2, 5.6, marco=0, hoja=aluminio), Celosia(3.0, 4.2, 3.4, 5.9, (0.95, 0.5, 0.3)), V(4.3, 5.9, 4.2, 5.6, marco=0, hoja=aluminio), Celosia(6.1, 7.4, 3.4, 5.9, (0.4, 0.08, 0.04))], marco=0),
    # ------------------------------------------------ Manuel Doblado, B18
    "RuinaEncalada": casa("RuinaEncalada", 5.0, BLANCA, [V(0.9, 1.6, 2.9, 3.7, hoja=oscura, reja=True), Laja(3.0, 3.38, 0, 4.9, (0.6, 0.5, 0.4))], marco=CANTERA, g=0.14, manchas=((2.4, 1.0, 0.6), (2.5, 3.4, 0.5), (0.6, 1.2, 0.4))),
    "PensionOcre": casa("PensionOcre", 4.2, OCRE, [Pu(4.9, 8.9, 2.9, cancel), R(3.4, 4.8, 3.2, 4.1, (0.75, 0.4, 0.05), ("PENSIÓN", 0.65, 0.28, TINTA, NEGRITA, 1.2), ("24 h", 0.28, 0.24, TINTA, NEGRITA), d=0.7)], marco=0, manchas=((11.4, 3.8, 0.4),)),
    "OficinaRegional": casa("OficinaRegional", 6.6, (0.92, 0.76, 0.46), [Pu(2.2, 3.5, 2.6, de_reja((0.05, 0.1, 0.1))), V(0.6, 1.7, 1.1, 2.5, marco=0, hoja=oscura, reja=True), V(4.8, 6.2, 1.1, 2.5, marco=0, hoja=oscura, reja=True), R(1.9, 3.9, 2.7, 3.7, BLANCA, ("OFICINA REGIONAL", 0.66, 0.2, TINTA, NEGRITA, 1.8), ("de educación", 0.36, 0.2, TINTA, MANO), d=0.06), V(1.8, 3.6, 4.4, 5.8, marco=0, hoja=oscura), V(4.8, 6.4, 4.4, 5.8, marco=0, hoja=oscura)], marco=0, manchas=((5.6, 3.4, 0.5), (1.2, 4.2, 0.4))),
    "CasaGrisArcos": casa("CasaGrisArcos", 6.6, (0.6, 0.6, 0.62), [Pu(0.45, 1.5, 2.7, cancel, arco=0.5), V(1.9, 2.95, 0.9, 2.6, marco=0, hoja=oscura, reja=True, arco=0.5), V(3.25, 4.2, 0.9, 2.6, marco=0, hoja=oscura, reja=True, arco=0.5), Barandal(0.1, 4.3, 3.3, 1.0), V(0.6, 1.8, 3.4, 5.6, marco=0, hoja=aluminio, arco=0.5), V(2.6, 3.8, 3.4, 5.6, marco=0, hoja=aluminio, arco=0.5)], marco=0),
    "CasaAzulRey": casa("CasaAzulRey", 6.4, AZUL_REY, [V(0.3, 1.0, 1.1, 2.4, marco=0, hoja=oscura, reja=True), V(1.4, 2.2, 1.1, 2.4, marco=0, hoja=oscura, reja=True), Pu(2.6, 3.6, 2.7, de_tableros((0.2, 0.09, 0.05), 0.7, 3), arco=0.45), M(0, 4.1, 3.0, 3.5, 0.4, AZUL_REY), V(0.4, 1.4, 4.6, 5.6, marco=0, hoja=oscura, reja=True), V(2.7, 3.6, 4.6, 5.6, marco=0, hoja=oscura, reja=True)], marco=0, medidores=((3.8, 1.8),)),
    "PiedraMirador": casa("PiedraMirador", 7.0, (0.85, 0.75, 0.68), [V(2.7, 4.0, 4.2, 6.2, hoja=aluminio, balcon=True), V(11.6, 14.8, 1.1, 2.9, hoja=oscura, reja=True), Dintel(11.2, 15.2, 3.1, (0.75, 0.4, 0.3), 0.3), Pu(7.6, 8.8, 2.7, madera)], marco=CANTERA, g=0.2, piedra="mamposteria", pretil=0.25, manchas=((4.6, 1.2, 0.9), (9.6, 0.9, 0.8), (16.2, 1.1, 0.6))),
    "CocheraConcretoAlta": casa("CocheraConcretoAlta", 6.6, (0.72, 0.7, 0.66), [Pu(1.0, 2.0, 2.8, de_tablas(TINTA)), Pu(2.6, 8.6, 2.9, rolada()), M(2.4, 8.8, 3.0, 3.25, 0.12, (0.3, 0.3, 0.3), "concreto")], lados={1: []}, marco=0, reg="concreto", manchas=((9.8, 3.4, 0.5),)),
    # ------------------------------------------------ 16 de Septiembre, B18
    "CasaGrisObra": casa("CasaGrisObra", 6.0, (0.5, 0.5, 0.52), [Pu(0.95, 1.9, 2.5, de_tablas(TINTA)), Pu(2.15, 4.9, 2.5, rolada()), Laja(5.5, 6.85, 0, 5.4, (0.8, 0.62, 0.35), 8)], marco=0, reg="concreto", manchas=((5.7, 3.8, 0.6), (5.8, 1.8, 0.5))),
    "CanteraLamas": casa("CanteraLamas", 7.2, (0.85, 0.66, 0.55), [Pu(0.95, 2.4, 2.7, madera), V(4.0, 10.6, 1.0, 2.8, marco=CANTERA, hoja=de_vidrio(BLANCA, 8), reja=True), Pu(14.4, 16.5, 2.5, corre(BLANCA)), Lamas(0.1, 11.4, 3.3, 4.7), *[V(u, u + 2.4, 4.8, 6.0, marco=0, hoja=aluminio) for u in (0.8, 4.4, 8.4)], Lamas(0.1, 11.4, 6.2, 7.2, 0.25), V(13.6, 16.0, 5.0, 6.0, marco=CANTERA, hoja=aluminio), RejaAlta(12.0, 17.2, 7.2, 0.9)], marco=0, g=0.18, piedra="silleria"),
    "PrepaBalcones": casa("PrepaBalcones", 7.0, (0.93, 0.78, 0.46), [V(1.0, 3.1, 1.3, 2.8, hoja=oscura, reja=True), V(9.5, 11.6, 1.3, 2.8, hoja=oscura, reja=True), Pu(5.6, 7.0, 2.9, cancel), R(4.6, 8.0, 3.3, 3.8, (0.03, 0.06, 0.3), ("PREPA INSTITUTO LERMA", 0.5, 0.26, BLANCA, NEGRITA, 3.1), d=0.06), V(1.5, 2.7, 3.9, 5.9, hoja=oscura, balcon=True), V(9.9, 11.1, 3.9, 5.9, hoja=oscura, balcon=True), V(5.9, 6.7, 4.6, 5.4, hoja=oscura, arco=0.3), Copete(1.2, 3.0, 6.1), Copete(9.6, 11.4, 6.1), Ondas(4.8, 7.8, 7.0, 1, CANTERA, 0.45)], marco=CANTERA, g=0.22, cornisa_=0.5, zocalo=(1.1, CANTERA, "cantera"), faroles=((5.2, 4.8), (7.4, 4.8))),
    "PensionCafe": casa("PensionCafe", 3.9, (0.42, 0.2, 0.07), [Pu(6.2, 10.7, 2.9, cancel)], marco=CANTERA, g=0.26),
    "LoteGrafiti": casa("LoteGrafiti", 2.7, (0.6, 0.42, 0.32), [Lamina(0.05, 0.9, 0, 2.75), Lamina(2.3, 5.65, 0, 2.75), Lamina(0.9, 2.3, 2.45, 2.75), Pu(0.95, 2.25, 2.4, de_tablas((0.62, 0.62, 0.62))), L("SOUD", 4.0, 0.9, 0.9, TINTA, MANO, 2.2, 0.07)], marco=0, pretil=0.1),
    # ------------------------------------------------ 16 de Septiembre, B20
    "NotariaZigzag": casa("NotariaZigzag", 4.6, BLANCA, [Zigzag(0.5, 8.2, 0.5, 2.7), Pu(8.6, 14.6, 2.7, de_tablas((0.66, 0.66, 0.64))), M(5.4, 14.9, 2.95, 3.4, 0.6, (0.6, 0.55, 0.48), "concreto"), M(0, 14.9, 4.4, 4.6, 0.1, BLANCA), R(1.0, 3.2, 3.3, 4.2, (0.7, 0.74, 0.76), ("NOTARÍA", 0.62, 0.36, AZUL, NEGRITA, 1.8), ("pública", 0.25, 0.22, AZUL, FINA), d=0.8), R(7.0, 8.2, 3.6, 4.1, (0.25, 0.1, 0.06), d=0.04)], marco=0),
    "CocheraMarquesina": casa("CocheraMarquesina", 4.8, BLANCA, [Pu(0.8, 6.9, 2.6, rolada((0.85, 0.82, 0.76))), M(0.1, 7.6, 2.85, 3.4, 0.7, (0.6, 0.55, 0.48), "concreto"), Pil(0.35, 0.5, None, 2.85, 0.35, (0.55, 0.45, 0.36)), Pil(7.35, 0.5, None, 2.85, 0.35, (0.55, 0.45, 0.36))], marco=0, medidores=((0.35, 1.8),)),
    "ColegioAzul": casa("ColegioAzul", 5.0, BLANCA, [V(0.9, 3.1, 1.3, 2.9, hoja=aluminio, reja=True), Copete(0.5, 3.5, 3.2), Pu(4.7, 7.5, 3.1, de_tablas((0.36, 0.13, 0.05))), Copete(4.2, 8.0, 3.5), M(0, 0.5, 1.15, 1.25, 0.02, AMARILLO), M(3.5, 4.3, 1.15, 1.25, 0.02, AMARILLO), L("COLEGIO LERMA", 2.1, 3.9, 0.34, ACERO, NEGRITA, 3.0, 0.04), RejaAlta(0.2, 8.0, 5.1, 0.9, BLANCA)], marco=CANTERA, g=0.3, cornisa_=0.5, zocalo=(1.1, (0.04, 0.1, 0.25))),
    "CasaVerdeLima": casa("CasaVerdeLima", 7.6, (0.6, 0.85, 0.7), [Pu(0.35, 1.4, 2.7, de_tablas(LIMON)), Pu(1.6, 4.2, 2.7, de_tablas(LIMON)), V(0.4, 4.2, 3.3, 7.0, marco=LIMON, hoja=de_vidrio(LIMON, 4)), M(0.3, 4.3, 2.8, 3.1, 0.06, LIMON)], marco=0, g=0.1),
    "CasaRosaTachones": casa("CasaRosaTachones", 6.6, (0.95, 0.68, 0.55), [Pu(0.9, 11.4, 2.7, de_tablas((0.12, 0.07, 0.05))), Pu(11.9, 13.2, 2.6, de_tablas((0.1, 0.03, 0.04))), M(0, 14.2, 3.0, 3.2, 0.5, (0.8, 0.55, 0.42)), Tachones(0.1, 14.1, 3.3, 6.5, (0.95, 0.68, 0.55)), Fr(2.4, 11.0, 5.0, 5.1, 0.12, (0.5, 0.3, 0.25))], marco=0),
    "ConsultoriaGris": casa("ConsultoriaGris", 8.0, (0.75, 0.78, 0.8), [Pu(1.7, 4.0, 2.8, oscura), R(1.6, 4.1, 3.0, 4.3, BLANCA, ("Asesores", 0.64, 0.4, (0.25, 0.08, 0.4), MANO), ("CONSULTORÍA", 0.3, 0.24, (0.25, 0.08, 0.4), NEGRITA, 2.0), d=0.3), V(1.6, 4.1, 4.6, 6.4, marco=0, hoja=aluminio), Pu(4.9, 5.9, 2.6, oscura), V(0.4, 1.1, 0.5, 2.5, marco=0, hoja=aluminio, reja=True), Clima(0.8, 3.2), Pil(1.35, 0.3, None, 8.0, 0.3, BLANCA), Pil(4.4, 0.3, None, 8.0, 0.3, BLANCA)], marco=0),
    "RuinaBalconRosa": casa("RuinaBalconRosa", 5.0, BLANCA, [Pu(1.0, 2.7, 2.9, cancel), Pu(4.9, 5.9, 2.5, cancel), V(7.3, 8.3, 1.4, 2.9, hoja=oscura, reja=True), Copete(7.0, 8.6, 3.1)], marco=CANTERA, g=0.2, cornisa_=0.3, zocalo=(1.2, (0.72, 0.5, 0.34)), manchas=((3.8, 3.4, 0.8), (4.6, 4.3, 0.6), (6.6, 3.6, 0.6), (9.4, 3.2, 0.7), (9.9, 1.6, 0.5), (3.6, 1.6, 0.5))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("16_de_septiembre").construir(RECETAS)
