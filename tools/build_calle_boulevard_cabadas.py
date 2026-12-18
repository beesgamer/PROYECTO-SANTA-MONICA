"""Calle boulevard_cabadas: Blvd. Lázaro Cárdenas, acera norte, al poniente del Puente Cabadas. Referencias: refs/calles/17_boulevard (*_der).

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_cabadas.py [-- ArcosGuindas ...]

Block_Ribera_09 (boulevard y plazuela) y la esquina redondeada de Block_Ribera_08; el resto de la 08 es boulevard_mercado. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *

AZ, GUINDA, VERDE, PIZ, ROJA_B, MARINO = (0.03, 0.2, 0.62), (0.36, 0.05, 0.06), (0.06, 0.4, 0.3), (0.1, 0.11, 0.12), (0.68, 0.03, 0.04), (0.08, 0.14, 0.34)
BVD, HID = "BLVD. L. CÁRDENAS", "PADRE HIDALGO"
PARED = (0.84, 0.84, 0.82)
VERDE_AGUA = de_vidrio((0.5, 0.75, 0.62), 5)


def rombos(u0, u1, y0, y1, d):
    """Antepecho de balcón con rombos de mosaico rojo sobre crema, como los del edificio de tres pisos."""
    def f_(m, f, n):
        Y = n.piso
        caja(m, f, u0, u1, Y + y0, Y + y1, 0.0, d, "estuco", (0.82, 0.76, 0.66), "uUDYy")
        if lejos():
            return
        k, h = int((u1 - u0) / 0.55), (y1 - y0) / 2
        for i in range(k):
            a = u0 + (u1 - u0) * (i + 0.5) / k
            for b in (0, 1):
                c = Y + y0 + h * (b + 0.5)
                r, s = 0.2, h * 0.42
                m.cara([f(a - r, c, d + 0.012), f(a, c - s, d + 0.012), f(a + r, c, d + 0.012), f(a, c + s, d + 0.012)], f.dir(0, 0, 1), "liso", (0.62, 0.36, 0.3) if (i + b) % 2 else (0.74, 0.58, 0.48))
    return X(f_)


def arcos(u0, u1, y0, y1, n_, color, fondo):
    """Arquería de frente plano: pilastras guindas en punta y arcos con vidrio detrás."""
    p = (u1 - u0) / n_
    q = []
    for i in range(n_):
        a = u0 + p * i
        q += [V(a + 0.24, a + p - 0.24, y0, y1, marco=0, hoja=aluminio, arco=(p - 0.48) / 2), Arco_(a + 0.14, a + p - 0.14, y1, color)]
    for i in range(n_ + 1):
        a = min(max(u0 + p * i, u0 + 0.13), u1 - 0.13)
        q.append(Punta(a, y0 - 1.5, y1 - 0.2, color))
    return q


def Arco_(u0, u1, y, color, grueso=0.16, sale=0.3):
    """Rosca de medio punto que arranca bajo `y`."""
    def f_(m, f, n):
        c, R, Y = (u0 + u1) / 2, (u1 - u0) / 2, n.piso + y - (u1 - u0) / 2 + 0.12
        k = 6 if lejos() else 14
        for i in range(k):
            A = [math.pi * (i + j) / k for j in (0, 1)]
            P = lambda r, a, d: f(c - r * math.cos(a), Y + r * math.sin(a), d)
            m.cara([P(R, A[0], sale), P(R - grueso, A[0], sale), P(R - grueso, A[1], sale), P(R, A[1], sale)], f.dir(0, 0, 1), "estuco", color)
            w = (A[0] + A[1]) / 2
            m.cara([P(R, A[0], sale), P(R, A[1], sale), P(R, A[1], 0), P(R, A[0], 0)], f.dir(-math.cos(w), math.sin(w), 0), "estuco", color)
            m.cara([P(R - grueso, A[0], sale), P(R - grueso, A[1], sale), P(R - grueso, A[1], 0), P(R - grueso, A[0], 0)], f.dir(math.cos(w), -math.sin(w), 0), "estuco", color)
    return X(f_)


def Punta(u, y0, y1, color, w=0.26, sale=0.42):
    """Pilastra volada que acaba en punta por abajo."""
    def f_(m, f, n):
        Y, a, b = n.piso, u - w / 2, u + w / 2
        caja(m, f, a, b, Y + y0 + 0.9, Y + y1, 0.0, sale, "estuco", color, "uUDY")
        m.cara([f(a, Y + y0 + 0.9, sale), f(b, Y + y0 + 0.9, sale), f(b, Y + y0, 0.02), f(a, Y + y0, 0.02)], f.dir(0, -0.4, 1), "estuco", color)
        for x, s in ((a, -1), (b, 1)):
            m.cara([f(x, Y + y0 + 0.9, 0.0), f(x, Y + y0 + 0.9, sale), f(x, Y + y0, 0.02)], f.dir(s, 0, 0), "estuco", color)
    return X(f_)


RECETAS = {
    "TelefoniaAzul": casa("TelefoniaAzul", 7.6, PARED, [Pu(0.5, 2.5, 2.8, abierto(2)), Pu(3.0, 5.0, 2.8, abierto(2)), M(0, 5.5, 3.0, 3.9, 0.3, AZ, "liso"), L("CELULAR LERMA", 2.7, 3.3, 0.42, BLANCA, NEGRITA, 4.4, 0.32), V(0.6, 2.6, 4.7, 6.0, marco=0, hoja=oscura), M(0, 5.5, 6.9, 7.1, 0.2, AZ, "liso")],
        lados={3: [M(0.0, 8.0, 3.0, 3.9, 0.3, AZ, "liso"), Pu(1.0, 3.6, 2.8, abierto(3)), Pu(4.4, 7.0, 2.8, abierto(3)), corrida(0.8, 7.2, 4.6, 5.9), M(0, 8.0, 6.9, 7.1, 0.2, AZ, "liso")],
               4: [M(0, 2.0, 3.0, 3.9, 0.3, AZ, "liso")], 5: [M(0, 3.7, 3.0, 3.9, 0.3, AZ, "liso"), Pu(0.5, 3.2, 2.8, abierto(3)), Placa(1.8, 4.3, HID)],
               6: [M(0, 6.3, 3.0, 3.9, 0.3, AZ, "liso"), Pu(0.5, 2.9, 2.8, abierto(3)), Pu(3.4, 5.8, 2.8, abierto(3)), L("telefonía y accesorios", 3.1, 3.3, 0.34, BLANCA, NEGRITA, 5.4, 0.32), corrida(0.5, 5.8, 4.6, 5.9), R(0.4, 5.9, 7.7, 9.6, AZ, ("5G", 0.6, 0.8, BLANCA, NEGRITA, None), ("en todo el Bajío", 0.22, 0.34, BLANCA, FINA, 4.6), d=0.15)],
               7: [M(0, 2.3, 3.0, 3.9, 0.3, AZ, "liso"), Placa(1.1, 4.3, BVD)], 8: [M(0, 2.5, 3.0, 3.9, 0.3, AZ, "liso")]}, marco=0, zocalo=(0.7, AZ)),
    "NaturistaAmarilla": casa("NaturistaAmarilla", 7.2, PARED, [Pu(0.4, 3.0, 2.5, abierto(2)), M(0.1, 3.3, 2.6, 4.0, 0.15, VERDE, "liso"), L("TIENDA NATURISTA", 1.7, 3.5, 0.28, BLANCA, NEGRITA, 2.8, 0.17), L("LA PRIMAVERA", 1.7, 2.95, 0.34, (0.9, 0.75, 0.1), NEGRITA, 2.8, 0.17), V(0.6, 2.8, 4.7, 6.0, marco=0, hoja=oscura), M(0, 3.4, 6.6, 7.2, 0.1, AZ, "liso")], marco=0, zocalo=(0.9, (0.8, 0.6, 0.08))),
    "BancoRojo": casa("BancoRojo", 7.6, (0.86, 0.85, 0.84), [Pu(0.6, 2.6, 2.8, de_vidrio((0.7, 0.2, 0.2), 1)), Pu(3.2, 5.6, 2.8, abierto(2)), V(6.0, 7.4, 1.0, 2.7, marco=0, hoja=oscura), M(0.1, 7.8, 3.1, 4.4, 0.3, ROJA_B, "liso"), L("BANCO LERMA", 4.0, 3.55, 0.6, BLANCA, NEGRITA, 5.6, 0.32), *[V(a, a + 2.0, 5.0, 6.2, marco=0, hoja=oscura) for a in (0.6, 3.0, 5.4)], M(0, 7.9, 7.0, 7.6, 0.5, (0.86, 0.85, 0.84))], marco=0, zocalo=(0.5, ROJA_B)),
    "BlancaVentanaAncha": casa("BlancaVentanaAncha", 7.4, (0.82, 0.83, 0.84), [Pu(0.5, 3.4, 2.8, lamina), Pu(5.2, 6.3, 2.4, blanca_l), M(0.3, 3.6, 3.0, 3.5, 0.15, ROJA_B, "liso"), V(4.0, 6.2, 4.4, 6.0, marco=0, hoja=aluminio), V(0.6, 2.6, 4.4, 6.0, marco=0, hoja=aluminio), M(0, 6.7, 6.5, 7.4, 0.5, (0.3, 0.42, 0.6))], marco=0),
    "MosaicoRombos": casa("MosaicoRombos", 10.6, (0.74, 0.66, 0.54), [Pu(0.4, 3.9, 3.0, abierto(1, 1.4)), M(0.0, 0.3, -0.3, 3.2, 0.1, (0.6, 0.2, 0.14)), *local(4.2, 8.2, "R D", BLANCA, (0.4, 0.2, 0.5)), *local(8.4, 12.0, "PRÉSTAMOS", (0.4, 0.62, 0.78), BLANCA), Pu(12.3, 14.6, 2.6, abierto(1, 0.4)), percha(12.3, 14.6, 2.2, 1), T(12.2, 18.3, 2.8, 1.2, (0.66, 0.6, 0.48), faldon=0.3), Pu(15.0, 18.0, 2.6, abierto(3)), R(12.4, 16.2, 3.6, 4.7, BLANCA, ("Rico's", 0.5, 0.6, TINTA, MANO, 2.6), d=0.35),
        *[q for y in (4.7, 7.7) for q in (rombos(0.1, 18.4, y, y + 0.95, 1.0), *[V(a, a + 2.6, y + 0.1, y + 2.4, marco=0, hoja=aluminio) for a in (0.8, 4.3, 7.8, 11.3, 14.8)])], M(0, 18.5, 10.1, 10.6, 1.05, (0.7, 0.62, 0.5))], marco=0),
    "ArcosGuindas": casa("ArcosGuindas", 8.6, (0.86, 0.84, 0.8), [Pu(0.6, 4.3, 2.7, abierto(3)), T(0.4, 4.5, 2.7, 1.1, (0.82, 0.8, 0.5), "TIENDA NATURAL", 0.5, faldon=0.35), R(0.5, 4.4, 3.5, 4.3, (0.8, 0.72, 0.14), ("EL MEZQUITE", 0.5, 0.36, VERDE, NEGRITA, 3.2), d=0.15), M(4.7, 12.0, -0.3, 4.5, 0.06, PIZ), Pu(5.0, 8.1, 2.7, blanca_l), Pu(8.6, 11.8, 2.7, blanca_l), T(4.8, 12.0, 2.8, 0.9, (0.7, 0.7, 0.7), faldon=0.15), R(5.6, 11.2, 3.5, 4.8, (0.6, 0.62, 0.64), ("MÓVIL SUR", 0.5, 0.6, MARINO, NEGRITA, 4.4), d=0.5),
        Pu(12.4, 16.2, 3.4, abierto(1, 2.0)), Pu(16.7, 21.0, 2.6, lamina), Rayas(16.4, 21.2, 2.7, 0.9, [BLANCA, PIZ]), R(16.6, 21.1, 3.4, 4.3, (0.86, 0.84, 0.8), ("Pacífico", 0.5, 0.62, (0.2, 0.16, 0.1), MANO, 3.6), d=0.12), *arcos(0.1, 21.2, 5.0, 7.5, 9, GUINDA, None), M(0, 21.3, 8.1, 8.6, 0.5, (0.86, 0.84, 0.8))], marco=0),
    "BardaBlancaPlazuela": casa("BardaBlancaPlazuela", 5.2, PARED, [*Grafos([("RENOX", 4.6, 2.0, 0.6, (0.6, 0.16, 0.12), MANO), ("Suriel", 7.4, 1.9, 0.7, (0.3, 0.5, 0.64), MANO)])],
        lados={1: [], 2: [], 3: [Placa(0.8, 3.0, BVD)], 4: [], 5: [], 6: [R(1.0, 1.5, 2.8, 3.2, TINTA, d=0.05)]}, marco=0, zocalo=(0.8, (0.6, 0.42, 0.34)), pretil=0.0, c_cornisa=(0.66, 0.56, 0.5), cornisa_=0.5),
    "BardaPlazuela": casa("BardaPlazuela", 4.8, PARED, [Pu(8.6, 9.8, 2.4, blanca_p)], marco=0, zocalo=(0.8, (0.6, 0.42, 0.34)), c_cornisa=(0.66, 0.56, 0.5), cornisa_=0.5),
    "BlancoTerrazas": casa("BlancoTerrazas", 11.0, (0.88, 0.88, 0.87), [Pu(1.0, 4.4, 2.9, blanca_l), Pu(5.4, 7.0, 2.6, cuadros), Pu(8.2, 12.0, 2.9, parda), volado(0, 20.6, 3.6, 0.3, 1.2, (0.88, 0.88, 0.87)), T(0.4, 12.6, 3.4, 1.1, (0.5, 0.4, 0.34), faldon=0.25), Barandal(0.2, 20.2, 3.9, 0.9, (0.5, 0.5, 0.52)), corrida(1.0, 12.0, 4.2, 6.4), *[V(a, a + 1.0, 8.2, 9.2, marco=0, hoja=oscura) for a in (1.4, 4.0, 6.6, 9.2, 11.8, 14.4, 17.0)], M(0, 20.6, 7.0, 7.3, 0.5, (0.88, 0.88, 0.87)), V(14.0, 18.6, 1.2, 2.6, marco=0, hoja=oscura, reja=True)], marco=0),
    "BardaGrisPoste": casa("BardaGrisPoste", 6.4, (0.66, 0.67, 0.68), [Pu(0.5, 3.5, 2.8, lamina)], marco=0),
    "BoutiqueCatalogo": casa("BoutiqueCatalogo", 9.4, (0.82, 0.78, 0.66), [Pu(0.5, 4.9, 2.6, abierto(1, 0.4)), percha(0.5, 4.9, 2.2, 2), T(0.3, 5.1, 2.7, 1.1, BLANCA, "BOUTIQUE ADELA", 0.5, faldon=0.35, tinta=TINTA), R(0.2, 5.2, 4.0, 5.8, (0.86, 0.85, 0.82), ("Calzado", 0.66, 0.5, (0.7, 0.12, 0.2), MANO, 3.2), ("VENTA POR CATÁLOGO", 0.2, 0.28, TINTA, NEGRITA, 4.2), d=0.14), V(0.8, 2.4, 6.8, 8.4, marco=0, hoja=oscura, arco=0.5), V(3.0, 4.6, 6.8, 8.4, marco=0, hoja=oscura, arco=0.5)], marco=0),
    "PinturasRoja": casa("PinturasRoja", 9.0, (0.72, 0.52, 0.38), [Pu(0.4, 5.0, 2.8, abierto(3)), M(0.1, 5.3, 2.9, 3.4, 0.16, (0.7, 0.04, 0.05), "liso"), R(0.1, 5.3, 3.4, 4.8, ROJA_B, ("Pinturas Bahía", 0.6, 0.5, BLANCA, NEGRITA, 4.2), ("esmaltes · impermeabilizantes", 0.2, 0.24, BLANCA, FINA, 4.4), d=0.18), V(0.8, 4.4, 5.8, 7.4, marco=0, hoja=oscura, reja=True), X(lambda m, f, n: disco(m, f, n, 4.4, 8.9, 0.75, ROJA_B, 0.4, k=24))], marco=0),
    "ToldoVerdeBlanca": casa("ToldoVerdeBlanca", 7.8, PARED, [Pu(0.5, 5.2, 2.6, abierto(1, 0.4)), percha(0.5, 5.2, 2.2, 3), T(0.2, 5.6, 2.7, 1.5, VERDE, "ROPA Y NOVEDADES", 0.6, faldon=0.35), R(1.0, 4.6, 4.5, 6.0, PIZ, ("Discoteca Ritmo", 0.5, 0.4, (0.4, 0.75, 0.3), MANO, 3.0), d=0.15)], marco=0),
    "EmpenoJoyeria": casa("EmpenoJoyeria", 8.0, PARED, [Pu(0.5, 4.0, 2.7, abierto(3)), Pu(4.7, 8.3, 2.7, abierto(3)), M(0.1, 8.7, 3.0, 4.3, 0.3, (0.78, 0.82, 0.86), "cortina"), L("EMPEÑO Y JOYERÍA", 4.4, 3.5, 0.52, MARINO, NEGRITA, 7.0, 0.36), V(1.0, 7.8, 5.2, 6.8, marco=0, hoja=aluminio)], marco=0, zocalo=(0.9, AZ)),
    "VentanasRedondas": casa("VentanasRedondas", 7.8, PARED, [Pu(0.5, 4.4, 2.6, abierto(1, 0.4)), percha(0.5, 4.4, 2.2, 5), Pu(5.1, 9.2, 2.6, abierto(3)), T(0.3, 9.4, 2.7, 1.3, (0.16, 0.3, 0.6), "EL REBOZO", 0.5, faldon=0.35), M(0, 9.7, 4.2, 4.4, 0.4, PARED), *[X(lambda m, f, n, u=u: (disco(m, f, n, u, 5.8, 0.75, (0.7, 0.7, 0.68), 0.04, k=20), disco(m, f, n, u, 5.8, 0.6, (0.06, 0.08, 0.1), 0.05, k=20))) for u in (1.6, 4.0, 6.4, 8.6)]], marco=0),
    "ZapateriaToldos": casa("ZapateriaToldos", 7.8, PARED, [Pu(0.5, 4.1, 2.6, abierto(3)), Pu(4.8, 8.4, 2.6, lamina), T(0.3, 8.6, 2.7, 1.1, (0.1, 0.14, 0.4), "ZAPATERÍA", 0.5, faldon=0.3), R(0.4, 8.4, 3.4, 4.2, PARED, ("Novedades Fanny", 0.5, 0.5, AZ, MANO, 5.0), d=0.3), M(0, 8.9, 4.2, 4.4, 0.5, PARED), V(0.1, 8.8, 4.6, 6.6, marco=0, hoja=VERDE_AGUA), M(0, 8.9, 7.0, 7.8, 0.5, PARED)], marco=0),
    "FarmaciaAzulBlanca": casa("FarmaciaAzulBlanca", 7.8, PARED, [Pu(0.6, 4.6, 2.6, lamina), Pu(5.2, 8.8, 2.6, abierto(3)), Pu(9.4, 12.8, 2.6, lamina), T(0.3, 6.6, 2.7, 1.1, (0.12, 0.2, 0.5), faldon=0.3), T(6.8, 13.2, 2.7, 1.1, (0.75, 0.3, 0.42), "NOVEDADES LOS PRIMOS", 0.5, faldon=0.3), R(0.4, 13.0, 3.4, 4.2, PARED, ("Novedades Joan", 0.5, 0.5, TINTA, MANO, 5.0), d=0.3), M(0, 13.4, 4.2, 4.4, 0.5, PARED), V(0.1, 6.5, 4.6, 6.6, marco=0, hoja=VERDE_AGUA), V(6.8, 13.2, 4.6, 6.6, marco=0, hoja=VERDE_AGUA), M(0, 13.4, 7.0, 7.8, 0.5, PARED)], marco=0),
    "EstambresMorada": casa("EstambresMorada", 4.2, (0.84, 0.72, 0.76), [Pu(0.6, 3.2, 2.6, blanca_l), Pu(4.0, 6.6, 2.6, blanca_l), Pu(8.6, 10.4, 2.6, lamina), M(0, 10.9, 2.9, 3.4, 0.4, PARED), L("ESTAMBRES Y MERCERÍA", 4.6, 3.0, 0.3, (0.5, 0.1, 0.2), NEGRITA, 6.0, 0.42), T(8.2, 10.8, 2.6, 1.0, (0.75, 0.3, 0.42), faldon=0.3), *[R(u, u + 0.9, 1.3, 2.3, PARED, d=0.03) for u in (3.3, 7.2)]], marco=0, zocalo=(0.8, (0.36, 0.14, 0.5)), pretil=0.2),
    "PuestoSombreros": casa("PuestoSombreros", 3.6, (0.8, 0.79, 0.77), [*Grafos([("ESTACIONAMIENTO", 2.0, 2.3, 0.28, ROJA_B, NEGRITA), ("El Muelle", 2.0, 1.8, 0.34, ROJA_B, MANO)]), Ladrillo(4.2, 12.9, 2.5, 3.5), Pu(4.6, 8.4, 2.4, abierto(2, 0.3)), percha(4.7, 8.3, 2.1, 14), Pu(8.9, 12.5, 2.4, cuadros)], marco=0, pretil=0.1),
    "EsteticaGris": casa("EsteticaGris", 3.8, (0.6, 0.6, 0.58), [Pu(1.2, 3.2, 2.5, corre((0.3, 0.36, 0.44))), L("Estética Unisex", 3.4, 3.0, 0.42, TINTA, MANO, 3.6)], marco=0, reg="concreto", zocalo=(0.5, (0.36, 0.38, 0.4)), pretil=0.1),
    "SemillasRoja": casa("SemillasRoja", 4.8, (0.78, 0.26, 0.28), [Pu(0.6, 4.0, 2.6, corre((0.7, 0.12, 0.14))), Pu(4.6, 8.0, 2.6, corre((0.7, 0.12, 0.14))), T(0.2, 8.4, 2.7, 1.2, (0.72, 0.16, 0.16), "SEMILLAS Y CEREALES", 0.6, faldon=0.35)], marco=0, pretil=0.2),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard_cabadas").construir(RECETAS)
