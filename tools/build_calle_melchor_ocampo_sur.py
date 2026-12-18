"""Calle melchor_ocampo_sur: Melchor Ocampo, de Juárez al límite del mapa. Referencias: refs/calles/09_melchor_ocampo_sur.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_melchor_ocampo_sur.py [-- ObraGris ...]

Acera oriente (Block_Centro_13): CafeConsultorio … MueblesModerna. Acera poniente (Block_Centro_12), desde el límite
sur: Estacionamiento … ConsultorioAzul. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, CREMA = (0.98, 0.97, 0.94), (0.82, 0.74, 0.6), (0.85, 0.68, 0.42)
CANT, PIEDRA, ROSADA = (1.0, 0.86, 0.76), (1.0, 0.95, 0.88), (0.78, 0.55, 0.48)
ROJO, AZUL, AMARILLO, ALMAGRE = (0.6, 0.03, 0.03), (0.03, 0.08, 0.36), (0.92, 0.6, 0.07), (0.42, 0.1, 0.06)
CLARA, TINTA, NOGAL, FIERRO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.34, 0.13, 0.06), (0.07, 0.07, 0.08)
CEMENTO = (0.95, 0.93, 0.9)
abierto = lambda cols=3, baja=0.35: media_cortina(baja, CLARA, cols=cols)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)


def garage(m, f, h, d):
    de_tableros((0.82, 0.82, 0.8), 0.6, 5)(m, f, h, d)


def ruedas(u0, u1, y, color=(1.4, 1.2, 1.0)):
    """Antepecho de herrería con medias ruedas."""
    def f_(m, f, n):
        if lejos():
            return
        Y = n.piso + y
        for yy in (Y, Y + 0.36):
            caja(m, f, u0, u1, yy - 0.02, yy + 0.02, 0.02, 0.06, "hierro", HIERRO, "uUyYD")
        for u in np.arange(u0 + 0.35, u1 - 0.3, 0.72):
            for a in np.linspace(0, math.pi, 7):
                P.tubo(m, [f(u, Y, 0.04), f(u + 0.32 * math.cos(a), Y + 0.32 * math.sin(a), 0.04)], 0.009, 3, "hierro", HIERRO)
            q = [f(u + 0.32 * math.cos(a), Y + 0.32 * math.sin(a), 0.04) for a in np.linspace(0, math.pi, 10)]
            P.tubo(m, q, 0.012, 4, "hierro", HIERRO)
    return X(f_)


def nave(m, f, n):
    """Frontón de lámina de la nave, sobre la barda, y vano techado del acceso."""
    y, L = n.piso + 5.3, n.ancho
    for a, b in (((0.2, y), (7.6, y + 2.6)), ((7.6, y + 2.6), (L, y + 0.2))):
        k = 1 if lejos() else max(1, round((b[0] - a[0]) / 0.7))
        for i in range(k):
            p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / k, (i + 1) / k)]
            m.doble([f(p[0], y - 0.3, -0.4), f(q[0], y - 0.3, -0.4), f(q[0], q[1], -0.4), f(p[0], p[1], -0.4)], f.dir(0, 0, 1), "aluminio", (1.5 - 0.15 * (i % 2), 1.5 - 0.15 * (i % 2), 1.55), [(0.1, 0.1), (0.2, 0.1), (0.2, 0.9), (0.1, 0.9)])
        m.doble([f(a[0], a[1], -0.3), f(b[0], b[1], -0.3), f(b[0], b[1], -7.6), f(a[0], a[1], -7.6)], f.dir(0, 1, 0), "aluminio", (1.3, 1.3, 1.35), [(0, 0), (1, 0), (1, 1), (0, 1)])


flecha = X(lambda m, f, n: [caja(m, f, 8.6, 8.78, n.piso + 1.7, n.piso + 2.5, 0, 0.005, "liso", TINTA, "D"), caja(m, f, 8.6, 9.3, n.piso + 1.6, n.piso + 1.78, 0, 0.005, "liso", TINTA, "D"), m.cara([f(9.3, n.piso + 1.42, 0.005), f(9.65, n.piso + 1.69, 0.005), f(9.3, n.piso + 1.96, 0.005)], f.dir(0, 0, 1), "liso", TINTA, [(0.3, 0.3)] * 3)])
hueco = lambda m, f, h, d: m.plano(lambda u, y: f(u, y, d), *h[:4], f.dir(0, 0, 1), "liso", (0.03, 0.03, 0.035))
varillas = X(lambda m, f, n: None if lejos() else [P.tubo(m, [f(u + e, n.piso + 10.4, -0.3), f(u + e * 1.6, n.piso + 11.3, -0.3 + e)], 0.012, 3, "hierro", (2.5, 1.4, 0.9)) for u in (0.5, 3.2, 6.0, 8.5) for e in (-0.1, 0.1)])

RECETAS = {
    "CafeConsultorio": casa("CafeConsultorio", 9.2, (0.86, 0.64, 0.56), [], marco=0),
    "CasaAlmagre": casa("CasaAlmagre", 6.0, ALMAGRE, [V(1.3, 2.5, 1.2, 3.5, reja=True, hoja=de_tablas(BLANCA)), V(4.3, 5.5, 1.2, 3.5, reja=True, hoja=de_tablas(BLANCA)), Pu(7.0, 8.4, 3.3, de_tableros(NOGAL, 0.5, 4)), Pu(9.7, 10.8, 3.2, de_reja((0.8, 0.8, 0.78)))], marco=CANT, g=0.2, cornisa_=0.9, zocalo=(0.9, (0.8, 0.78, 0.74)), medidores=((11.2, 1.7),), manchas=((3.4, 4.6, 0.5), (6.2, 2.4, 0.4), (8.9, 1.0, 0.45), (11.0, 3.9, 0.35))),
    "CasaPiedraRoja": casa("CasaPiedraRoja", 6.6, PIEDRA, [Pu(1.0, 3.3, 3.5, abierto(2, 0.1)), V(5.4, 7.1, 1.2, 4.1, hoja=de_tablas((0.36, 0.05, 0.03)), reja=True), Copete(0.5, 3.8, 3.95, CANT), Copete(4.9, 7.6, 4.5, CANT), V(9.4, 10.7, 1.2, 4.1, hoja=de_tablas((0.36, 0.05, 0.03)), reja=True), Copete(8.9, 11.2, 4.5, CANT), percha(1.1, 3.2, 2.6, 4, 1),
        X(lambda m, f, n: muro(m, f, 3.75, n.ancho, n.bajo, n.piso + 1.15, color=(0.88, 0.82, 0.68), d=0.02))], piedra="mamposteria", marco=CANT, g=0.3, cornisa_=0.9, medidores=((4.3, 1.9),)),
    "MueblesModerna": casa("MueblesModerna", 8.2, HUESO, [Pu(0.6, 5.9, 3.1, vitrina((0.75, 0.75, 0.73), 5, 0.4, HUESO)), Pu(6.8, 8.6, 2.9, de_vidrio(BLANCA, 2), marco=BLANCA), Pu(9.4, 14.6, 3.1, vitrina((0.75, 0.75, 0.73), 5, 0.4, HUESO)), M(0, 15.1, 3.7, 4.2, 0.45, BLANCA), M(0, 15.1, 4.2, 4.35, 0.55, BLANCA), *[V(u, u + 1.3, 4.9, 7.2, marco=BLANCA, hoja=de_vidrio((0.3, 0.3, 0.3), 2)) for u in (1.0, 3.9, 6.9, 10.0, 12.9)]], marco=0, pretil=0.6, cornisa_=0.5, c_cornisa=BLANCA),
    "Estacionamiento": casa("Estacionamiento", 5.3, BLANCA, [Pu(10.4, 15.6, 3.5, corre((0.35, 0.36, 0.37))), Fr(0, 9.9, 4.95, 5.05, 0.1, CEMENTO), L("ESTACIONAMIENTO CATEDRAL", 4.95, 4.1, 0.62, TINTA, NEGRITA, 9.2, 0.02), flecha, X(nave), R(10.2, 15.8, 3.65, 4.0, (0.4, 0.4, 0.4), d=0.2)], marco=0, manchas=((2.3, 1.2, 0.5), (6.7, 2.7, 0.35))),
    "ObraGris": casa("ObraGris", 10.5, CEMENTO, [Pu(0.4, 2.0, 2.9, de_tablas((0.7, 0.52, 0.32))), Pu(3.3, 7.4, 2.9, de_reja(FIERRO)), *[V(a, b, y, y + 1.7, marco=0, hoja=hueco) for y in (4.6, 7.8) for a, b in ((0.9, 2.1), (3.7, 5.0), (6.5, 7.7))], varillas, R(5.2, 5.9, 1.4, 2.1, BLANCA, ("E", 0.5, 0.4, ROJO), d=0.05)], marco=0, reg="concreto", pretil=0.2),
    "CasaLuz": casa("CasaLuz", 9.8, CREMA, [Pu(0.5, 1.7, 2.8, de_tableros(NOGAL, 0.3, 3)), Pu(2.5, 5.0, 2.7, abierto(2, 0.1)), R(1.9, 7.3, 2.95, 3.6, ROJO, ("CASA LUZ", 0.5, 0.36, BLANCA, NEGRITA, 2.2), d=0.12), *[V(u, u + 0.5, 4.5, 8.9, marco=HUESO, hoja=aluminio) for u in (1.9, 2.75)], V(5.2, 5.7, 4.5, 8.9, marco=HUESO, hoja=aluminio), Pil(0.35, 0.5, 3.8, 9.5, 0.2, CREMA), Pil(7.2, 0.5, 3.8, 9.5, 0.2, CREMA)], marco=0, bajo=(2.95, (0.5, 0.05, 0.04))),
    "BoutiqueCanal": casa("BoutiqueCanal", 6.7, CREMA, [Pu(0.3, 4.4, 2.7, garage), Pu(5.4, 8.5, 2.6, abierto(3, 0.1)), Pu(9.4, 12.9, 2.6, abierto(3, 0.1)), T(4.9, 13.3, 2.7, 0.9, HUESO, None, 0.4), R(5.6, 12.4, 3.6, 4.6, (0.8, 0.78, 0.74), ("CANAL", 0.6, 0.66, TINTA, NEGRITA, 3.6), ("BOUTIQUE", 0.14, 0.16, TINTA, FINA), d=0.15), *[V(a, b, 4.8, 6.0, marco=0, reja=True, hoja=aluminio) for a, b in ((3.0, 6.0), (6.8, 10.4), (11.0, 13.0))], percha(8.6, 9.3, 2.3, 3), percha(4.95, 5.35, 2.3, 1)], marco=0, medidores=((4.65, 1.5),)),
    "ConsultorioAzul": casa("ConsultorioAzul", 6.9, (0.8, 0.84, 0.88), [Pu(0.3, 3.5, 2.8, corre(BLANCA)), Pu(4.7, 7.4, 2.8, abierto(3, 0.1)), Pu(8.1, 9.6, 2.6, de_tableros(NOGAL, 0.2, 3)), R(0.0, 10.4, 3.0, 4.2, AZUL, ("CONSULTORIO MÉDICO", 0.5, 0.5, CREMA, NEGRITA, 6.6), d=0.12), *[V(u, u + 2.0, 4.6, 5.7, marco=0, reja=True, hoja=aluminio) for u in (0.9, 4.2, 7.4)]], marco=0, bajo=(3.0, AZUL), tinacos=((3.0, 4.5),)),
    "Mobiliario": mobiliario,
}


def cafe(c):
    """El largo de este predio sale del mapa: las piezas se reparten desde su extremo derecho."""
    e = c.negocios["CafeConsultorio"]["ancho"]
    q = e - 14.8  # 0 = arranque previsto en u = 6
    ps = [Pu(1.1, 3.1, 2.7, vitrina(cols=2, zocalo=0.3)), R(0.5, 3.6, 2.85, 3.8, (0.85, 0.36, 0.03), ("CONSULTORIO", 0.6, 0.3, (0.5, 0.03, 0.02), NEGRITA, 2.6), ("médico general", 0.25, 0.16, AZUL, FINA), d=0.12),
          Pu(3.6 + q, 5.9 + q, 2.5, de_tableros((0.5, 0.16, 0.07), 0.0, 2)), V(1.1 + q, 3.3 + q, 1.75, 3.0, marco=0, hoja=aluminio), ruedas(1.0 + q, 3.4 + q, 1.1), R(3.4 + q, 6.2 + q, 2.75, 3.6, TINTA, ("Café Roberto", 0.5, 0.42, (0.8, 0.3, 0.05), MANO, 2.3), d=0.5),
          V(6.4 + q, 10.4 + q, 1.75, 3.0, marco=0, hoja=aluminio), ruedas(6.3 + q, 10.5 + q, 1.1), R(6.3 + q, 9.6 + q, 2.4, 3.6, BLANCA, ("ORTODONCIA", 0.72, 0.26, TINTA, NEGRITA, 2.4), ("y ortopedia maxilofacial", 0.35, 0.15, TINTA, FINA), d=0.6), Pu(11.4 + q, 14.1 + q, 3.2, garage, arco=0.7), Pil(10.95 + q, 0.5, None, 3.8, 0.12, ROSADA), Pil(14.55 + q, 0.45, None, 3.8, 0.12, ROSADA), Pil(6.15 + q, 0.35, None, 3.8, 0.1, ROSADA),
          M(0.3, e, 4.0, 5.0, 1.0, (0.95, 0.72, 0.64), "concreto"), *[V(u + q, u + 1.9 + q, 5.5, 7.3, marco=0, hoja=aluminio) for u in (1.6, 6.8, 11.2)], M(0.3, e, 7.9, 8.6, 0.7, (0.95, 0.72, 0.64), "concreto")]
    return casa("CafeConsultorio", 9.2, (0.86, 0.64, 0.56), ps, marco=0)(c)


RECETAS["CafeConsultorio"] = cafe

if __name__ == "__main__":
    Calle("melchor_ocampo_sur").construir(RECETAS)
