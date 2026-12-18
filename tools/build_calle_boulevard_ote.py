"""Calle boulevard_ote: Blvd. Lázaro Cárdenas, acera sur, de Riva Palacio al Eje Cavadas. Referencias: refs/calles/27_boulevard_2.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_ote.py [-- VeterinariaAzul ...]

Block_Cuestas_01. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *

MOST, ROJA_A, AZ, MOR, FRANJA = (0.6, 0.42, 0.16), (0.65, 0.04, 0.06), (0.06, 0.22, 0.58), (0.56, 0.45, 0.7), (0.72, 0.24, 0.1)


def huacal(u, semilla, n_=6):
    """Huacales de fruta apilados delante del puesto."""
    def f_(m, f, n):
        al = np.random.default_rng(semilla)
        for k in range(n_):
            a, h = u + 0.62 * (k % 3), n.piso + 0.34 * (k // 3)
            c = [(0.12, 0.35, 0.16), (0.65, 0.16, 0.06), (0.15, 0.15, 0.16)][int(al.integers(3))]
            caja(m, f, a, a + 0.56, h, h + 0.3, 0.1, 0.5, "liso", c, "uUDYy")
            if k >= n_ - 3:
                caja(m, f, a + 0.05, a + 0.51, h + 0.3, h + 0.38, 0.14, 0.46, "liso", [(0.8, 0.4, 0.05), (0.35, 0.5, 0.1), (0.7, 0.1, 0.06)][int(al.integers(3))], "uUDY")
    return X(f_)


RECETAS = {
    "CosturaMaquinas": casa("CosturaMaquinas", 8.6, (0.72, 0.7, 0.66), [Pu(0.4, 3.6, 2.7, abierto(3)), R(0.1, 5.0, 2.9, 3.4, (0.8, 0.74, 0.7), ("COSTURA FINA", 0.5, 0.3, ROJA, NEGRITA, 3.0), d=0.05), R(0.1, 5.0, 3.6, 4.7, (0.06, 0.16, 0.36), ("REPARACIÓN DE MÁQUINAS DE COSER", 0.66, 0.24, BLANCA, NEGRITA, 4.6), ("industriales y familiares", 0.28, 0.18, (0.6, 0.8, 0.9), FINA, 3.2), d=0.16), volado(0, 5.1, 4.9, 0.8, 0.7, (0.74, 0.72, 0.68)), V(1.2, 2.2, 6.0, 7.6, marco=0, hoja=blanca_v), V(2.8, 4.2, 6.0, 7.6, marco=0, hoja=aluminio)], marco=0, medidores=((4.4, 1.6),)),
    "BlancaBalconArco": casa("BlancaBalconArco", 7.4, (0.86, 0.83, 0.82), [Pu(0.3, 1.2, 2.7, cuadros), Pu(1.5, 4.8, 2.8, blanca_l), L("DENTISTA", 2.6, 3.05, 0.26, (0.1, 0.14, 0.16), NEGRITA, 1.8, 0.02), volado(1.0, 5.1, 3.5, 0.2, 0.7), Barandal(1.0, 5.1, 3.7, 0.8), V(1.6, 3.8, 3.8, 6.2, marco=BLANCA, hoja=blanca_v, arco=0.9), V(0.3, 0.9, 5.0, 5.8, marco=BLANCA, hoja=blanca_v, arco=0.25), Balaustrada(0.2, 5.0, 6.8, (0.6, 0.55, 0.5))], marco=0, g=0.12, bajo=(3.3, (0.4, 0.62, 0.72))),
    "VeterinariaAzul": casa("VeterinariaAzul", 5.6, AZ, [Pu(0.4, 4.2, 2.6, abierto(3)), Pu(4.5, 5.3, 2.5, parda), L("VETERINARIA", 2.3, 2.78, 0.2, ROJA, NEGRITA, 2.4, 0.03), R(0.1, 5.45, 2.95, 5.4, (0.1, 0.32, 0.7), ("+Veterinaria", 0.64, 0.8, BLANCA, NEGRITA, 4.6), ("EL CORRAL", 0.3, 0.34, BLANCA, SERIF, 2.4), ("vacunas · alimento · estética canina", 0.1, 0.18, BLANCA, FINA, 4.4), d=0.22), R(0.8, 5.0, 5.75, 6.9, (0.6, 0.58, 0.55), ("Veterinaria", 0.5, 0.6, AZ, SERIF, 3.2), d=0.1), L("VETERINARIA", 2.8, 5.45, 0.3, ROJA, NEGRITA, 3.4, 0.05)], marco=0, zocalo=(0.6, (0.55, 0.1, 0.06)), pretil=0.2),
    "NaranjaPuertaHierro": casa("NaranjaPuertaHierro", 4.4, (0.84, 0.58, 0.4), [Pu(0.5, 2.4, 2.5, negra), Fr(0.3, 2.6, 2.6, 2.75, 0.06, (0.36, 0.1, 0.06))], marco=0, zocalo=(0.5, (0.5, 0.14, 0.08)), cornisa_=0.15, c_cornisa=(0.4, 0.2, 0.14), manchas=((2.6, 1.2, 0.3),)),
    "FloreriaMorada": casa("FloreriaMorada", 4.5, MOR, [Pu(0.5, 3.4, 2.5, abierto(2)), T(0.3, 3.7, 2.6, 0.8, (0.3, 0.14, 0.45), "Florería Azahar", 0.7, faldon=0.3), R(0.4, 3.9, 3.2, 4.2, (0.7, 0.3, 0.4), ("FLORERÍA", 0.72, 0.22, BLANCA, NEGRITA, 1.8), ("Azahar", 0.35, 0.44, (0.9, 0.8, 0.2), MANO, 1.9), d=0.08), X(lambda m, f, n: [disco(m, f, n, u, y, 0.3, c, 0.5, lob=8) for u, y, c in ((0.3, 1.4, BLANCA), (4.3, 1.3, (0.8, 0.5, 0.55)), (4.4, 0.6, (0.85, 0.7, 0.2)))])], marco=0),
    "PizarraVentanal": casa("PizarraVentanal", 7.6, (0.12, 0.13, 0.15), [Pu(0.5, 3.6, 2.8, abierto(3)), Pu(4.0, 7.2, 2.8, abierto(3)), R(0.1, 4.0, 3.0, 4.0, (0.85, 0.85, 0.85), ("AUTOPARTES RG", 0.5, 0.3, ROJA, NEGRITA, 3.0), d=0.15), R(4.1, 8.9, 3.0, 4.0, (0.55, 0.75, 0.82), ("ORTOPEDIA", 0.64, 0.34, TINTA, NEGRITA, 3.0), ("El Paso", 0.25, 0.28, TINTA, MANO, 1.6), d=0.15), Pu(7.6, 8.6, 2.7, blanca_p), corrida(3.2, 8.8, 4.4, 6.6), V(0.8, 2.6, 4.6, 6.2, marco=0, hoja=oscura), *[Pil(u, 0.2, 4.2, 6.8, 0.08, BLANCA) for u in (3.1, 6.0, 8.9)]], marco=0, bajo=(4.1, (0.85, 0.85, 0.83))),
    "AmarillaCelulares": casa("AmarillaCelulares", 6.8, (0.78, 0.55, 0.16), [Pu(0.4, 3.4, 2.5, abierto(3, 0.3)), R(0.2, 3.7, 2.6, 3.4, BLANCA, ("REPARACIÓN DE CELULARES", 0.6, 0.2, AZ, NEGRITA, 3.2), ("Kirotek", 0.24, 0.22, AZ, MANO, 1.2), d=0.1), Tejas(0.1, 3.8, 3.5, 0.4, 0.25, (0.45, 0.2, 0.12)), Pu(4.0, 6.8, 2.7, de_tableros((0.82, 0.64, 0.34), 0.0, 4)), E_(5.4, 1.8), V(0.9, 3.2, 4.6, 5.9, marco=0, hoja=oscura, reja=True), V(4.2, 6.2, 4.6, 5.9, marco=0, hoja=oscura, reja=True), M(0, 7.1, 6.4, 6.7, 0.2, (0.7, 0.48, 0.14))], marco=0, bajo=(3.4, (0.8, 0.62, 0.3))),
    "ObraBlockGris": casa("ObraBlockGris", 8.6, (0.5, 0.46, 0.43), [Ladrillo(0.1, 6.8, 3.6, 8.4, (0.5, 0.45, 0.42), 0.0), Pu(0.4, 1.3, 2.7, negra), Pu(1.8, 5.2, 2.9, blanca_l), M(0, 6.8, 3.2, 3.6, 0.2, (0.46, 0.43, 0.4), "concreto"), V(0.6, 2.2, 4.4, 7.4, marco=0, hoja=oscura), V(3.4, 5.6, 5.4, 7.2, marco=0, hoja=oscura), M(5.8, 6.8, -0.3, 3.2, 0.03, (0.44, 0.41, 0.38), "concreto")], marco=0, reg="concreto"),
    "LadrilloEncalado": casa("LadrilloEncalado", 5.6, (0.66, 0.6, 0.55), [Ladrillo(0.1, 6.5, 3.0, 5.5, (0.72, 0.68, 0.64)), Ladrillo(0.1, 6.5, -0.2, 1.4, (0.62, 0.42, 0.34)), V(2.8, 4.2, 1.0, 2.0, marco=0, hoja=oscura, reja=True)], marco=0, reg="concreto", manchas=((1.2, 2.2, 0.5), (5.4, 2.0, 0.5))),
    "AmarillaPuertita": casa("AmarillaPuertita", 7.0, (0.86, 0.84, 0.82), [M(0.1, 4.6, -0.3, 3.3, 0.3, (0.75, 0.48, 0.06)), V(1.4, 3.4, 3.9, 6.0, marco=0, hoja=oscura), R(1.2, 2.4, 0.0, 2.5, (0.14, 0.08, 0.05), d=0.32), R(1.2, 2.4, 2.6, 2.9, TINTA, d=0.32), L("54", 0.8, 2.2, 0.2, TINTA, MANO, None, 0.32)], marco=0),
    "AgropecuariaFranjas": casa("AgropecuariaFranjas", 7.0, (0.86, 0.85, 0.82), [copa(9.6, 4, 2.6, 2.0), Pu(0.6, 3.4, 2.7, lamina), Pu(4.0, 6.9, 2.7, lamina), Pu(7.5, 10.4, 2.7, lamina), L("AGROPECUARIA DEL RÍO", 6.0, 6.1, 0.5, AZ, NEGRITA, 7.6, 0.02), V(0.8, 3.0, 3.9, 5.6, marco=0, hoja=oscura), V(6.8, 8.2, 4.2, 5.6, marco=0, hoja=oscura), Fr(0, 12.28, 3.1, 3.4, 0.05, FRANJA), Fr(0, 12.28, 0.9, 1.0, 0.02, TINTA), Fr(0, 12.28, 1.1, 1.2, 0.02, FRANJA), *Grafos([("aves · cerdos", 5.0, 5.2, 0.24, TINTA, MANO), ("ganado", 9.8, 5.0, 0.3, TINTA, NEGRITA)])], marco=0, zocalo=(0.8, FRANJA)),
    "LocalVerdeChico": casa("LocalVerdeChico", 4.6, (0.84, 0.84, 0.8), [Pu(0.8, 4.2, 2.6, abierto(2)), T(0.7, 4.4, 2.65, 0.5, (0.02, 0.2, 0.08), faldon=0.25), R(0.6, 4.8, 3.3, 4.3, (0.04, 0.09, 0.08), ("La Hoja", 0.5, 0.36, (0.6, 0.7, 0.3), SERIF, 1.8), d=0.08)], marco=0, zocalo=(0.4, (0.3, 0.55, 0.2)), pretil=0.3),
    "MostazaRejilla": casa("MostazaRejilla", 4.6, MOST, [V(0.5, 3.4, 2.0, 2.9, marco=0, hoja=blanca_v), Pu(0.5, 4.2, 1.9, de_tablas((0.66, 0.48, 0.2))), Celosia(0.5, 4.2, 0.0, 1.9), M(4.6, 5.6, -0.3, 3.0, 0.5, MOST), Pu(8.2, 12.0, 2.8, corre((0.6, 0.45, 0.22))), M(0, 12.4, 3.3, 4.5, 0.4, (0.55, 0.38, 0.14)), R(7.2, 7.9, 1.2, 2.8, (0.45, 0.16, 0.08), ("E", 0.7, 0.4, BLANCA), ("P", 0.3, 0.4, BLANCA), d=0.03)], marco=0, pretil=0.3),
    "ZapateriaRoja": casa("ZapateriaRoja", 4.6, (0.85, 0.83, 0.8), [Pu(2.2, 4.4, 2.6, abierto(2)), R(0.1, 5.7, 2.95, 4.5, ROJA_A, ("·amelia·", 0.52, 0.8, BLANCA, SERIF, 4.0), d=0.3), T(1.8, 5.0, 2.85, 0.6, ROJA_A, "catálogos", 0.6, faldon=0.2), R(0.4, 1.9, 0.5, 2.6, (0.16, 0.12, 0.3), ("calzado", 0.5, 0.24, BLANCA, MANO, 1.2), d=0.03)], marco=0, zocalo=(0.6, ROJA_A), pretil=0.2),
    "FruteriaAzul": casa("FruteriaAzul", 7.8, (0.78, 0.76, 0.72), [Pu(0.4, 2.6, 2.6, abierto(2)), Pu(3.2, 6.4, 2.6, abierto(3)), T(0.1, 2.8, 2.7, 1.6, (0.22, 0.55, 0.16), faldon=0.2), R(0.3, 2.8, 3.3, 4.3, (0.85, 0.6, 0.2), ("La Frutería", 0.5, 0.34, (0.55, 0.2, 0.05), MANO, 2.1), d=0.05), volado(0, 6.8, 3.0, 0.2, 0.4, AZ), V(0.4, 2.4, 4.8, 6.4, marco=0, hoja=blanca_v), Celosia(3.0, 3.9, 3.6, 7.4), V(4.1, 6.4, 3.8, 6.4, marco=0, hoja=oscura), huacal(0.3, 3), huacal(4.2, 7, 9), copa(3.4, 8, 2.8, 1.5)], marco=0, medidores=((2.9, 1.6),)),
    "DulceriaToldos": casa("DulceriaToldos", 7.2, (0.86, 0.85, 0.86), [Pu(0.8, 3.6, 2.6, abierto(2, 0.3)), Pu(4.0, 6.8, 2.6, abierto(2, 0.3)), Rayas(0.6, 3.8, 2.6, 1.3, [(0.82, 0.6, 0.5), (0.9, 0.86, 0.82)], curvo=True), Rayas(3.8, 7.2, 2.6, 1.3, [(0.82, 0.6, 0.5), (0.9, 0.86, 0.82)], curvo=True), M(7.1, 7.8, -0.3, 2.9, 0.04, (0.82, 0.4, 0.5)), Fr(0, 7.8, 3.3, 3.5, 0.06, AZ), V(0.5, 3.4, 4.2, 5.8, marco=AZ, hoja=aluminio), V(4.0, 7.0, 4.2, 5.8, marco=AZ, hoja=aluminio), volado(0, 7.8, 6.1, 0.2, 0.6, AZ), R(0.5, 7.0, 6.4, 7.1, (0.75, 0.42, 0.45), ("PASTELES Y DULCES", 0.5, 0.36, BLANCA, MANO, 4.4), d=0.1)], marco=0, zocalo=(0.7, AZ), g=0.08),
    "BeigeCeldas": casa("BeigeCeldas", 9.4, (0.72, 0.6, 0.48), [Pu(0.4, 2.4, 2.8, lamina), Pu(2.9, 5.0, 2.8, lamina), M(0, 5.5, 3.1, 3.35, 0.7, (0.14, 0.14, 0.15)), Celosia(1.6, 3.4, 4.2, 5.4), Celosia(1.6, 3.4, 6.8, 8.2), Fr(0, 5.5, 5.9, 6.0, 0.03, (0.6, 0.48, 0.38))], marco=0, zocalo=(1.0, (0.4, 0.16, 0.12))),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard_ote").construir(RECETAS)
