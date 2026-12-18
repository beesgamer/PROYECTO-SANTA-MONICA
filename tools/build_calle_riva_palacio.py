"""Calle riva_palacio: Riva Palacio, de Hidalgo a Nicolás Bravo. Referencias: refs/calles/10_riva_palacio.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_riva_palacio.py [-- CineMuro ...]

Acera norte (Block_Centro_11): CineMuro, CineEsquina (el costado ciego del antiguo cine). Acera sur (Block_Centro_17),
desde Nicolás Bravo: CiberEsquina, CasaQuince, CasaGuardapolvo, CasaPuertaTurquesa. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

BLANCA, HUESO, ARENA = (0.95, 0.93, 0.88), (0.82, 0.74, 0.6), (0.72, 0.56, 0.38)  # ARENA: la de FarmaciaTapatia
ARENA_B = (0.6, 0.43, 0.27)
CANT = (0.92, 0.78, 0.68)
ROJO, AZUL, AMARILLO, GRIS = (0.5, 0.06, 0.04), (0.03, 0.07, 0.3), (0.85, 0.62, 0.05), (0.3, 0.3, 0.31)
CLARA, TINTA, NOGAL, FIERRO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.3, 0.13, 0.06), (0.07, 0.07, 0.08)
oscura = de_tableros((0.2, 0.1, 0.06), 0.5, 4)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)
turquesa = de_tableros((0.2, 0.5, 0.48), 0.5, 4)


def contrafuertes(us, top, ancho=0.85):
    return [M(u - ancho / 2, u + ancho / 2, 3.2, top, 0.16, ARENA, "estuco") for u in us] + [M(u - ancho / 2 - 0.02, u + ancho / 2 + 0.02, -0.7, 3.2, 0.19, ARENA_B, "estuco") for u in us]


def barda(u0, u1, alto, color):
    """Pretil macizo con reja de puntas, pegado a la fachada."""
    def f_(m, f, n):
        Y = n.piso
        caja(m, f, u0, u1, n.bajo, Y + alto, 0, 0.12, "estuco", color, "uUYD")
        if lejos():
            return
        for y in (alto + 0.15, alto + 1.25):
            caja(m, f, u0, u1, Y + y, Y + y + 0.04, 0.04, 0.08, "hierro", HIERRO, "yYD")
        for u in np.arange(u0 + 0.06, u1, 0.14):
            caja(m, f, u, u + 0.022, Y + alto, Y + alto + 1.45, 0.05, 0.07, "hierro", HIERRO, "uUD")
    return X(f_)


RECETAS = {
    "CineMuro": casa("CineMuro", 12.2, ARENA, [Pu(7.6, 9.5, 2.6, de_tablas(ARENA_B)), *contrafuertes((1.6, 6.2, 10.9, 15.4), 12.2), M(0, 16.9, 3.2, 3.28, 0.05, ARENA, "estuco")], marco=0, bajo=(3.2, ARENA_B), c_cornisa=ARENA, manchas=((10.0, 7.0, 0.5), (13.4, 1.4, 0.4), (4.8, 9.5, 0.5))),
    "CineEsquina": casa("CineEsquina", 12.2, ARENA, [Pu(1.2, 3.0, 2.6, de_tablas(ARENA_B)), *contrafuertes((4.6, 8.6, 14.0), 12.2), M(0, 17.4, 3.2, 3.28, 0.05, ARENA, "estuco"), M(11.6, 13.0, 1.0, 2.5, 0.12, ARENA_B), R(11.85, 12.75, 1.25, 2.25, CLARA, d=0.15), M(10.8, 11.3, 1.7, 2.3, 0.16, (0.5, 0.5, 0.48), "liso"), Pu(15.2, 16.6, 2.7, de_tablas((0.6, 0.55, 0.45)))],
        lados={1: [M(0, 2.97, 3.2, 3.28, 0.05, ARENA, "estuco")], 2: [M(0, 2.0, 3.2, 3.28, 0.05, ARENA, "estuco"), R(0.3, 1.5, 3.5, 3.9, (0.08, 0.2, 0.33), ("N. BRAVO", 0.5, 0.16, BLANCA, FINA), d=0.02)], 3: [M(0, 2.49, 3.2, 3.28, 0.05, ARENA, "estuco")], 4: contrafuertes((4.6,), 12.2) + [M(0, 8.0, -0.8, 4.4, 0.2, (0.55, 0.1, 0.06), "estuco"), L("NO TIRAR BASURA", 5.4, 1.7, 0.2, BLANCA, NEGRITA, 1.8, 0.21)]}, marco=0, bajo=(3.2, ARENA_B), c_cornisa=ARENA, manchas=((6.5, 8.5, 0.6), (12.4, 5.2, 0.5))),
    "CiberEsquina": casa("CiberEsquina", 6.9, BLANCA, [Pu(0.4, 1.5, 2.7, de_reja(CLARA)), V(2.1, 6.0, 1.2, 2.9, marco=0, hoja=de_vidrio((0.6, 0.6, 0.6), 5)), barda(1.75, 6.7, 1.15, GRIS), R(2.7, 4.9, 1.7, 2.4, AZUL, ("CIBER", 0.5, 0.5, AMARILLO, NEGRITA, 1.8), d=0.11), M(-0.0, 6.9, 3.3, 3.6, 0.5, BLANCA, "concreto"), V(0.6, 1.0, 4.6, 6.2, marco=0, hoja=aluminio), V(1.6, 2.0, 4.6, 6.2, marco=0, hoja=aluminio), Pil(5.0, 0.12, 4.2, 6.9, 0.5, BLANCA), Pil(5.6, 0.12, 4.2, 6.9, 0.5, BLANCA)],
        lados={3: [V(1.0, 4.6, 2.0, 2.9, marco=0, hoja=aluminio, reja=True), V(0.8, 2.4, 4.4, 5.8, marco=0, hoja=aluminio), R(2.8, 4.4, 4.2, 6.0, (0.5, 0.14, 0.07), d=0.03)], 4: [Pu(0.5, 2.5, 2.7, corre(GRIS))], 5: [], 6: []}, marco=0, bajo=(3.3, GRIS), faroles=()),
    "CasaQuince": casa("CasaQuince", 6.0, BLANCA, [V(1.0, 2.5, 1.2, 3.9, hoja=oscura, reja=True, marco=0), Copete(0.8, 2.7, 4.1, CANT), Pu(3.6, 5.4, 3.5, oscura), V(7.0, 8.6, 1.2, 3.9, hoja=oscura, reja=True, marco=0), Copete(6.8, 8.8, 4.1, CANT), R(6.0, 6.6, 3.2, 3.65, CANT, ("15", 0.5, 0.26, TINTA, SERIF), d=0.04), M(4.9, 4.98, 4.4, 6.0, 0.8, FIERRO, "liso")], marco=CANT, g=0.22, cornisa_=0.6, c_cornisa=BLANCA, manchas=((9.7, 3.4, 0.5), (3.0, 3.2, 0.35), (5.9, 1.6, 0.4), (0.5, 2.2, 0.3)), medidores=((10.0, 1.6),)),
    "CasaGuardapolvo": casa("CasaGuardapolvo", 6.0, BLANCA, [V(0.9, 2.2, 1.35, 3.8, hoja=oscura, reja=True), Copete(0.5, 2.6, 4.1, CANT), Pu(4.0, 5.2, 3.3, oscura), V(6.8, 8.2, 1.35, 3.8, hoja=oscura, reja=True), Copete(6.4, 8.6, 4.1, CANT)], marco=CANT, g=0.18, cornisa_=0.6, c_cornisa=BLANCA, zocalo=(1.2, ROJO), manchas=((3.2, 0.6, 0.5), (4.5, 4.6, 0.4), (5.9, 0.5, 0.35), (5.9, 2.8, 0.3))),
    "CasaPuertaTurquesa": casa("CasaPuertaTurquesa", 6.2, BLANCA, [V(2.2, 3.5, 1.35, 3.8, hoja=oscura, reja=True), Copete(1.8, 3.9, 4.1, CANT), V(6.4, 7.7, 1.35, 3.8, hoja=oscura, reja=True), Copete(6.0, 8.1, 4.1, CANT), Pu(11.3, 12.6, 3.4, turquesa), Copete(10.9, 13.0, 3.75, CANT), Clima(9.4, 4.6)],
        lados={1: [Pil(0.95, 1.0, None, 6.2, 0.12, CANT), R(0.45, 1.45, 4.2, 4.6, (0.08, 0.2, 0.33), ("RIVA PALACIO", 0.5, 0.12, BLANCA, FINA), d=0.14)], 2: [], 3: [L("INSTITUTO", 1.2, 4.55, 0.3, (0.75, 0.42, 0.05), SERIF, 1.8, 0.06)], 4: [Pu(0.95, 2.2, 3.1, turquesa), Copete(0.55, 2.6, 3.5, CANT)]}, marco=CANT, g=0.22, cornisa_=0.8, c_cornisa=CANT, faroles=((13.6, 4.4),), manchas=((5.0, 1.2, 0.5), (9.4, 2.6, 0.45), (0.8, 4.8, 0.4))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("riva_palacio").construir(RECETAS)
