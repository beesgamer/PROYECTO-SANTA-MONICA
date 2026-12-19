"""Calle boulevard_norte: Blvd. Lázaro Cárdenas, acera norte, de Padre Hidalgo a Zaragoza. Referencias: refs/calles/27_boulevard_2.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_boulevard_norte.py [-- EstacionBomberos ...]

Block_Ribera_10, primera calle de la zona 3. Dentro de LlanteraBlanca va el TallerMecanico del juego (tools/place_interiores.gd).
Los árboles del camellón tapan las fotos entre el puente y la plaza: esos paños son aproximados. Marcas ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *

AZ, NARJ, GUINDA, VERDE, PIZ, ROJA_B = (0.04, 0.12, 0.6), (0.82, 0.32, 0.12), (0.5, 0.13, 0.1), (0.1, 0.42, 0.22), (0.1, 0.11, 0.12), (0.62, 0.04, 0.05)
PINO, CEDRO, LODO = (0.78, 0.56, 0.32), (0.38, 0.1, 0.05), (0.46, 0.34, 0.26)
BVD, HID = "BLVD. L. CÁRDENAS", "PADRE HIDALGO"


def librero(u, d, h, w, c, filas, m, f, Y):
    for a in (u, u + w - 0.04):
        caja(m, f, a, a + 0.04, Y, Y + h, d, d + 0.34, "tablas", c, "uUD")
    for k in range(filas + 1):
        y = Y + 0.08 + (h - 0.12) * k / filas
        caja(m, f, u, u + w, y, y + 0.03, d, d + 0.34, "tablas", c, "DYy")


def silla(u, d, y, c, m, f):
    for a in (u, u + 0.36):
        caja(m, f, a, a + 0.04, y, y + 0.92, d, d + 0.04, "tablas", c, "uUD")
        caja(m, f, a, a + 0.04, y, y + 0.44, d + 0.36, d + 0.4, "tablas", c, "uUD")
    caja(m, f, u, u + 0.4, y + 0.42, y + 0.46, d, d + 0.4, "tablas", c, "uUDYy")
    for k in range(3):
        caja(m, f, u, u + 0.4, y + 0.58 + 0.13 * k, y + 0.63 + 0.13 * k, d, d + 0.03, "tablas", c, "DY")


def muebles(u0, u1, semilla):
    """Muebles rústicos a la venta, apilados contra el muro: libreros, sillas, camas y percheros."""
    def f_(m, f, n):
        al, u, Y = np.random.default_rng(semilla), u0, n.piso
        while u < u1 - 1.0:
            t, q = al.uniform(0.8, 1.15), int(al.integers(5))
            c = [t * k for k in (CEDRO if q == 4 else PINO)]
            if q in (0, 1):
                w = al.uniform(0.7, 1.0)
                librero(u, 0.06, al.uniform(1.3, 2.0), w, c, 4, m, f, Y)
                u += w + 0.12
            elif q == 2:
                for a in range(2):
                    for h in range(2 if lejos() else 3):
                        silla(u + 0.46 * a, 0.08 + 0.04 * h, Y + 0.48 * h, c, m, f)
                u += 1.05
            elif q == 3 and u < u1 - 2.2:
                for h in range(3):
                    caja(m, f, u, u + 1.9, Y + 0.28 + 0.3 * h, Y + 0.38 + 0.3 * h, 0.08, 0.7, "tablas", c, "uUDYy")
                for a in (u, u + 1.82):
                    for d in (0.08, 0.62):
                        caja(m, f, a, a + 0.08, Y, Y + 1.1, d, d + 0.08, "tablas", c, "uUD")
                u += 2.05
            else:
                for a in range(3):
                    x = u + 0.22 * a
                    caja(m, f, x, x + 0.06, Y, Y + 1.7, 0.2, 0.26, "tablas", [t * k for k in CEDRO], "uUDY")
                    caja(m, f, x - 0.09, x + 0.15, Y, Y + 0.05, 0.1, 0.36, "tablas", [t * k for k in CEDRO], "uUDY")
                u += 0.8
    return X(f_)


def cobertizo(u0, u1, y=2.7, vuelo=1.1, color=(0.62, 0.64, 0.66)):
    """Techo de lámina inclinado sobre horcones, encima de la mercancía."""
    def f_(m, f, n):
        Y = n.piso
        m.doble([f(u0, Y + y, vuelo), f(u1, Y + y, vuelo), f(u1, Y + y + 0.5, 0.0), f(u0, Y + y + 0.5, 0.0)], f.dir(0, 1, 0.3), "cortina", color)
        caja(m, f, u0, u1, Y + y - 0.09, Y + y - 0.01, vuelo - 0.14, vuelo - 0.06, "tablas", (0.4, 0.28, 0.2), "DYy")
        k = max(2, round((u1 - u0) / 3.8))
        for i in range(k + 1):
            u = u0 + 0.06 + (u1 - u0 - 0.2) * i / k
            caja(m, f, u, u + 0.09, Y - 0.2, Y + y - 0.05, vuelo - 0.15, vuelo - 0.06, "tablas", (0.36, 0.25, 0.18), "uUD")
    return X(f_)


def mueblería(nombre, L, semilla, *extra):
    return casa(nombre, 3.5, LODO, [cobertizo(0.1, L - 0.1), muebles(0.3, L * 0.42, semilla), Pu(L * 0.45, L * 0.45 + 1.3, 2.3, abierto(1, 0.2)), muebles(L * 0.45 + 1.6, L - 0.4, semilla + 50), *extra], marco=0, reg="concreto", pretil=0.1, manchas=((L * 0.2, 2.5, 0.4), (L * 0.8, 2.4, 0.4)))


LOCALES = [("PINTURAS BARROCO", ROJA_B, BLANCA), ("Cerveza Lerma", (0.7, 0.78, 0.88), AZ), ("CÓMPUTO", PIZ, BLANCA)]

RECETAS = {
    "TiendaDelPuente": casa("TiendaDelPuente", 7.0, (0.8, 0.79, 0.76), [Pu(0.6, 3.8, 2.6, abierto(3)), Pu(4.6, 8.2, 2.6, abierto(3)), T(0.2, 4.2, 2.6, 1.2, AZ, "ABARROTES", 0.5, faldon=0.35), T(4.3, 8.8, 2.6, 1.2, AZ, "EL PUENTE", 0.5, faldon=0.35), volado(0, 9.0, 3.7, 0.2, 0.3, GRIS_C), V(1.2, 2.6, 4.6, 5.8, marco=0, hoja=aluminio), V(5.8, 7.4, 4.6, 5.8, marco=0, hoja=aluminio)],
        lados={3: [Pu(1.0, 4.4, 2.6, abierto(3)), T(0.6, 4.8, 2.6, 1.1, AZ, "REFRESCOS", 0.5, faldon=0.3), V(5.4, 6.8, 4.6, 5.8, marco=0, hoja=aluminio)], 4: [], 5: [Placa(0.6, 2.8, HID)], 6: [], 7: [Placa(0.5, 2.8, BVD)], 8: []}, marco=0),
    "FondaLonaAzul": casa("FondaLonaAzul", 4.6, (0.76, 0.66, 0.5), [Pu(0.5, 3.2, 2.6, abierto(3, 0.3)), Pu(3.9, 6.4, 2.6, corre(AZ)), T(0.2, 3.6, 2.7, 1.2, (0.1, 0.3, 0.6), "FONDA LUCHA", 0.6, faldon=0.35)], marco=0, zocalo=(0.8, (0.5, 0.26, 0.14)), pretil=0.2),
    "CafeCortinas": casa("CafeCortinas", 7.2, (0.46, 0.36, 0.3), [Pu(0.5, 3.8, 2.7, lamina), Pu(4.5, 7.9, 2.7, lamina), volado(0, 8.5, 3.2, 0.35, 0.5, (0.56, 0.48, 0.42)), V(1.0, 3.2, 4.4, 5.8, marco=0, hoja=aluminio), V(5.0, 7.4, 4.4, 5.8, marco=0, hoja=aluminio)], marco=0, reg="concreto"),
    "VidrioNegroLocales": casa("VidrioNegroLocales", 7.0, (0.6, 0.54, 0.46), [*local(0.2, 3.6, "FERRETERÍA", (0.8, 0.6, 0.06), TINTA), *local(3.8, 7.3, "PLÁSTICOS", (0.12, 0.3, 0.56)), M(0.2, 7.3, 4.2, 6.2, 0.25, (0.12, 0.12, 0.13)), corrida(0.4, 7.1, 4.4, 6.0), *[R(a, a + 1.5, 4.5, 5.9, (0.04, 0.05, 0.07), d=0.27) for a in (0.5, 2.2, 3.9, 5.6)]], marco=0),
    "AzulCallejon": casa("AzulCallejon", 5.0, (0.2, 0.36, 0.6), [Pu(0.6, 3.4, 2.7, corre(AZ)), Pu(4.2, 7.0, 2.7, corre(AZ)), R(0.4, 7.4, 3.1, 4.1, (0.82, 0.82, 0.8), ("REFACCIONES LERMA", 0.5, 0.42, AZ, NEGRITA, 6.0), d=0.1)],
        lados={1: [], 2: [], 3: [], 4: [V(2.0, 3.4, 1.4, 2.4, marco=0, hoja=oscura, reja=True)]}, marco=0, zocalo=(0.8, (0.08, 0.14, 0.3)), pretil=0.2),
    "AgricolaMonte": casa("AgricolaMonte", 5.0, (0.78, 0.8, 0.76), [Pu(0.5, 4.9, 2.8, abierto(4)), T(0.2, 2.4, 2.8, 0.9, (0.05, 0.3, 0.16), faldon=0.3), R(0.2, 5.4, 3.5, 4.5, (0.72, 0.78, 0.76), ("AGRÍCOLA MONTE", 0.5, 0.46, (0.05, 0.3, 0.2), NEGRITA, 4.4), d=0.12)],
        lados={3: [V(1.8, 3.4, 1.4, 2.4, marco=0, hoja=oscura, reja=True)], 4: [], 5: []}, marco=0, pretil=0.2),
    "AbarrotesPulque": casa("AbarrotesPulque", 4.8, (0.46, 0.08, 0.1), [Pu(0.6, 4.6, 2.7, abierto(3)), R(0.2, 5.2, 3.2, 4.3, BLANCA, ("ABARROTES PÁTZCUARO", 0.5, 0.36, TINTA, SERIF, 4.4), d=0.35), M(0.1, 5.3, 2.9, 3.15, 0.6, (0.36, 0.06, 0.08)), Pu(5.6, 7.5, 2.6, blanca_l), M(5.4, 7.8, -0.3, 4.6, 0.02, BLANCA)], marco=0, pretil=0.2),
    "PatioArbolado": casa("PatioArbolado", 3.4, (0.66, 0.56, 0.46), [Pu(0.6, 4.2, 2.8, de_reja((0.16, 0.14, 0.13))), copa(6.4, 21, 2.6, 2.0), Laja(4.6, 8.4, -0.2, 3.2, (0.62, 0.5, 0.42), 9)], marco=0, reg="concreto", pretil=0.1),
    "GrisTresNiveles": casa("GrisTresNiveles", 10.4, (0.6, 0.5, 0.42), [*local(0.2, 3.8, "ÓPTICA LUX", BLANCA, (0.2, 0.4, 0.4)), *local(4.0, 7.6, "GESTORÍA", BLANCA, (0.2, 0.4, 0.4)), *[q for y in (4.6, 7.6) for q in (V(0.6, 1.6, y, y + 1.6, marco=0, hoja=oscura), V(2.2, 4.6, y, y + 1.6, marco=0, hoja=oscura), V(5.2, 7.2, y, y + 1.6, marco=0, hoja=oscura))], M(0, 7.8, 6.7, 6.9, 0.1, (0.7, 0.6, 0.52))], marco=0),
    "PlazaNaranja": casa("PlazaNaranja", 13.0, (0.72, 0.64, 0.5), [*local(0.2, 4.0, "ENVÍOS RAYO", (0.85, 0.62, 0.05), ROJA_B), *local(4.2, 9.2, "Semillas del Valle", (0.55, 0.66, 0.3), TINTA, None, 2.9, 0.8, MANO), *local(9.4, 12.6, "NOTARÍA", BLANCA, (0.2, 0.4, 0.4)), *local(12.8, 15.8, "HERRERÍA", BLANCA, TINTA), *[q for a in (0.4, 4.4, 9.5, 12.9) for q in (V(a, a + 2.8, 4.8, 6.0, marco=0, hoja=oscura), M(a - 0.1, a + 2.9, 6.1, 6.2, 0.3, (0.5, 0.22, 0.14)))], corrida(0.4, 15.5, 8.0, 9.8), M(0, 15.94, 10.0, 13.0, 0.5, (0.84, 0.4, 0.2))], marco=0),
    "PlazaLocales": casa("PlazaLocales", 7.4, (0.72, 0.64, 0.5), [*[q for i, (t, c, k) in enumerate(LOCALES) for q in local(0.3 + 6.3 * i, 6.4 + 6.3 * i, t, c, k)], *[q for a in (0.6, 4.0, 7.4, 10.8, 14.2) for q in (V(a, a + 2.8, 4.8, 6.0, marco=0, hoja=oscura), M(a - 0.1, a + 2.9, 6.1, 6.2, 0.3, (0.5, 0.22, 0.14)))]],
        lados={1: [], 2: [Placa(0.3, 2.9, BVD)], 3: [], 4: [R(0.6, 4.4, 3.0, 4.2, BLANCA, ("ESTACIONAMIENTO", 0.62, 0.3, TINTA, NEGRITA, 3.4), ("PÚBLICO", 0.25, 0.3, TINTA, NEGRITA, 2.0), d=0.1)]}, marco=0),
    "SuperMedida": casa("SuperMedida", 5.2, (0.82, 0.81, 0.76), [Pu(0.5, 3.6, 2.7, abierto(3)), Pu(4.3, 7.5, 2.7, lamina), R(0.3, 7.6, 3.2, 4.4, (0.8, 0.68, 0.46), ("SÚPER MEDINA", 0.62, 0.42, ROJA_B, NEGRITA, 5.0), ("granos y semillas", 0.24, 0.22, TINTA, FINA, 3.4), d=0.1)],
        lados={3: [M(0.2, 5.8, 1.0, 2.6, 0.02, (0.7, 0.66, 0.58))], 4: [], 5: [], 6: [], 7: []}, marco=0, zocalo=(0.6, (0.36, 0.26, 0.22)), pretil=0.2),
    "LocalesMoradoAzul": casa("LocalesMoradoAzul", 4.8, (0.8, 0.76, 0.72), [*local(0.2, 4.3, "Uniformes Nora", (0.4, 0.2, 0.5), BLANCA, corre((0.3, 0.14, 0.42))), *local(4.6, 8.8, "BATERÍAS", AZ, (0.9, 0.8, 0.2), corre(AZ))], marco=0, pretil=0.2),
    "CortinasGrises": casa("CortinasGrises", 6.6, (0.62, 0.6, 0.58), [copa(6.6, 23, 2.6, 1.9), Pu(0.5, 4.2, 2.8, lamina), Pu(5.0, 8.8, 2.8, corre(GUINDA)), R(0.4, 8.9, 3.2, 4.1, (0.62, 0.1, 0.14), ("MOTOPARTES DEL BAJÍO", 0.5, 0.4, BLANCA, NEGRITA, 6.8), d=0.15), V(1.0, 3.4, 4.6, 5.8, marco=0, hoja=aluminio), V(5.4, 8.0, 4.6, 5.8, marco=0, hoja=aluminio)], marco=0),
    "RefaccionariaRoja": casa("RefaccionariaRoja", 5.0, (0.76, 0.28, 0.16), [Pu(0.5, 2.9, 2.7, corre(AZ)), Pu(3.5, 6.1, 2.7, lamina), R(0.3, 6.2, 3.1, 4.2, (0.7, 0.12, 0.12), ("ACEITES Y FILTROS", 0.5, 0.4, BLANCA, NEGRITA, 5.0), d=0.15)], marco=0, pretil=0.2),
    "LlanteraBlanca": casa("LlanteraBlanca", 4.8, (0.76, 0.75, 0.74), [Pu(0.4, 5.6, 3.1, oscura, libre=True), L("TALLER Y LLANTAS", 3.0, 3.72, 0.55, TINTA, NEGRITA, 5.2, 0.03), M(5.9, 6.6, -0.3, 4.7, 0.03, (0.8, 0.5, 0.06)), X(lambda m, f, n: [caja(m, f, 6.0, 6.5, n.piso + 0.22 * k, n.piso + 0.22 * k + 0.19, 0.1, 0.6, "liso", (0.03, 0.03, 0.03), "uUDY") for k in range(5)])], marco=0, pretil=0.2, alto=3.9),
    "NaranjaTablero": casa("NaranjaTablero", 6.6, (0.8, 0.42, 0.18), [Pu(0.4, 2.8, 2.7, corre((0.75, 0.6, 0.5))), Pu(3.3, 5.7, 2.7, abierto(2)), M(0, 6.1, 3.1, 3.3, 0.5, (0.85, 0.56, 0.3)), Barandal(0.1, 6.0, 3.3, 0.8, (0.85, 0.56, 0.3)), corrida(0.6, 5.4, 3.8, 5.0), M(0.1, 6.0, 5.2, 6.6, 0.3, PIZ)], marco=0),
    "OficinasAgro": casa("OficinasAgro", 7.8, (0.82, 0.83, 0.82), [Pu(0.4, 2.6, 2.7, aluminio), Pu(3.0, 3.8, 2.6, blanca_p), T(0.2, 2.8, 2.8, 0.8, (0.3, 0.5, 0.65), faldon=0.25), R(0.2, 4.0, 3.6, 5.2, BLANCA, ("Agro Jardinería LEÓN", 0.7, 0.24, (0.2, 0.3, 0.5), FINA, 3.4), ("4 HERMANOS", 0.3, 0.26, AZ, NEGRITA, 2.6), d=0.1), R(0.2, 4.0, 5.5, 7.2, (0.35, 0.55, 0.36), ("Riego", 0.6, 0.5, BLANCA, MANO, 2.4), ("bombas y tubería", 0.24, 0.2, BLANCA, FINA, 3.0), d=0.1)], marco=0),
    "EstacionBomberos": casa("EstacionBomberos", 7.6, (0.8, 0.78, 0.76), [Pu(0.4, 4.2, 3.6, abierto(4, 0.0)), M(0, 6.3, 3.9, 5.2, 0.15, (0.62, 0.06, 0.08)), L("BOMBEROS", 2.4, 4.55, 0.75, (0.12, 0.03, 0.03), NEGRITA, 4.0, 0.17), V(0.5, 4.2, 5.6, 6.8, marco=0, hoja=aluminio), *[M(u - 0.12, u + 0.12, -0.3, 8.6, 0.5, ROJA_B, "liso") for u in (4.7, 6.1)], *[M(4.6, 6.2, y, y + 0.22, 0.5, ROJA_B, "liso") for y in (2.0, 4.0, 6.0, 8.3)], L("B", 5.4, 6.8, 0.9, ROJA_B, NEGRITA, None, 0.1)], marco=0, zocalo=(0.5, ROJA_B)),
    "PortonTejas": casa("PortonTejas", 4.0, (0.86, 0.8, 0.68), [Pu(0.8, 3.4, 2.9, parda), Tejas(0.4, 3.8, 3.3, 0.8, 0.45, TERRACOTA), *[R(a, a + 0.3, 3.0, 3.25, TINTA, d=0.02) for a in (0.1,)]], marco=0, pretil=0.1),
    "BlancaPortal": casa("BlancaPortal", 6.0, (0.88, 0.85, 0.78), [Pu(1.2, 4.4, 4.2, de_reja((0.5, 0.42, 0.34)), arco=1.4), *[Pil(u, 0.5, None, 5.2, 0.35, BLANCA) for u in (0.6, 5.0)], Fr(0.2, 5.4, 5.2, 5.5, 0.4, BLANCA), X(lambda m, f, n: (disco(m, f, n, 2.8, 5.9, 0.8, (0.88, 0.85, 0.78), 0.3, k=20), disco(m, f, n, 2.8, 5.9, 0.42, (0.3, 0.45, 0.65), 0.31, k=20)))], marco=0, zocalo=(0.5, ROJA_B)),
    "CremaJardineras": casa("CremaJardineras", 10.6, (0.86, 0.82, 0.74), [*local(0.2, 3.8, "Los Robles", (0.72, 0.6, 0.48), OXIDO, None, 2.8, 0.7, MANO), Pu(4.6, 8.8, 2.9, de_reja(PIZ)), *[q for y, v in ((5.6, 0.9), (8.6, 0.9)) for q in (M(0, 9.6, y, y + 1.0, v, (0.8, 0.64, 0.46)), Seto(0.3, 2.6, y + 0.8, y + 1.7, v, int(y)), Seto(6.6, 9.2, y + 0.5, y + 1.6, v, int(y) + 3))], V(0.6, 3.0, 3.8, 5.2, marco=0, hoja=oscura), V(5.8, 8.6, 3.8, 5.2, marco=0, hoja=oscura), V(0.8, 3.0, 6.8, 8.4, marco=0, hoja=oscura, arco=0.8), V(5.6, 8.0, 6.8, 8.4, marco=0, hoja=oscura, arco=0.8)], marco=0),
    "CasaGuinda": casa("CasaGuinda", 8.4, GUINDA, [copa(1.2, 25, 2.2, 1.9), Pu(0.4, 3.4, 2.9, de_tablas((0.5, 0.26, 0.06))), Pu(4.0, 5.8, 2.7, corre(ROJA_B)), M(3.7, 6.9, -0.3, 2.9, 0.02, ROJA_B), L("CUAUTLA", 5.0, 2.2, 0.4, BLANCA, NEGRITA, 2.2, 0.04), *[q for y in (3.2, 5.8) for q in (M(3.6, 6.95, y, y + 0.9, 0.6, (0.6, 0.2, 0.14)), V(4.2, 6.4, y + 1.0, y + 2.3, marco=0, hoja=oscura))], Tejas(0.1, 3.4, 5.6, 0.9, 0.5, TERRACOTA), V(0.8, 2.6, 4.0, 5.2, marco=0, hoja=oscura)], marco=0),
    "BarZarape": casa("BarZarape", 5.0, (0.84, 0.8, 0.78), [X(lambda m, f, n: (disco(m, f, n, 2.5, 1.7, 1.5, BLANCA, 0.03, 1.05, 24), disco(m, f, n, 2.5, 1.7, 1.4, GUINDA, 0.035, 0.96, 24))), M(0.4, 4.6, 0.4, 3.0, 0.02, ROJA_B), L("el Zarape", 2.5, 1.9, 0.6, BLANCA, MANO, 2.1, 0.05), L("cantina · botana", 2.5, 1.2, 0.22, BLANCA, MANO, 1.8, 0.05), *Grafos([("llantas · focos", 1.2, 4.0, 0.26, (0.5, 0.2, 0.2), FINA), ("alineación", 3.8, 4.0, 0.26, (0.5, 0.2, 0.2), FINA)])], marco=0, zocalo=(0.7, ROJA_B), pretil=0.4),
    "CallejonReja": casa("CallejonReja", 3.4, (0.66, 0.6, 0.56), [Pu(0.3, 3.3, 2.7, de_reja((0.3, 0.3, 0.32)))], marco=0, reg="concreto", pretil=0.1),
    "CarnitasLonaAmarilla": casa("CarnitasLonaAmarilla", 4.6, (0.66, 0.58, 0.5), [Pu(0.6, 7.8, 2.8, abierto(5, 0.4)), T(0.1, 8.3, 2.7, 1.8, (0.75, 0.5, 0.08), "CARNITAS EL CAZO", 0.6, faldon=0.45, curvo=True), Ladrillo(0.1, 8.3, 3.7, 4.5)], marco=0, reg="concreto", pretil=0.1),
    "NutricionAnimal": casa("NutricionAnimal", 8.4, (0.84, 0.83, 0.8), [Pu(0.6, 3.0, 2.8, abierto(2)), Pu(3.6, 6.4, 2.8, aluminio), X(lambda m, f, n: [caja(m, f, 2.3 + 0.1 * (k % 2), 3.1, n.piso + 0.18 * k, n.piso + 0.18 * k + 0.16, 0.1, 0.6, "liso", (0.8, 0.72, 0.6), "uUDY") for k in range(6)]), R(0.1, 6.9, 3.0, 4.2, (0.62, 0.68, 0.62), ("¡Contigo en el campo!", 0.5, 0.32, TINTA, MANO, 4.0), d=0.14), M(0.1, 6.9, 4.6, 8.3, 0.25, (0.82, 0.83, 0.84), "cortina"), X(lambda m, f, n: [disco(m, f, n, 1.8 + a, 6.5 + b, 0.62, c, 0.28, k=4) for a, b, c in ((0, 0.65, VERDE), (-0.65, 0, ROJA_B), (0.65, 0, VERDE), (0, -0.65, VERDE))]), L("MIX", 4.4, 6.7, 1.1, (0.6, 0.2, 0.12), NEGRITA, 2.6, 0.27), L("NUTRICIÓN", 4.6, 5.7, 0.5, GRIS_C, NEGRITA, 3.4, 0.27)], marco=0, zocalo=(0.6, NARJ)),
    "AgroToldoVerde": casa("AgroToldoVerde", 6.8, (0.8, 0.78, 0.74), [Pu(0.5, 5.4, 2.7, abierto(4)), T(0.1, 5.8, 2.8, 1.8, (0.78, 0.8, 0.78), "LA CIENCIA DEL CAMPO", 1.1, faldon=0.4, tinta=VERDE), M(0, 5.88, -0.3, 0.02, 1.2, (0.7, 0.42, 0.14), "concreto"), Balaustrada(0.2, 5.6, 4.4, (0.8, 0.78, 0.74)), V(0.8, 2.4, 4.8, 6.2, marco=0, hoja=oscura, arco=0.6), V(3.2, 4.8, 4.8, 6.2, marco=0, hoja=oscura, arco=0.6)], marco=0),
    "RusticosTerraza": casa("RusticosTerraza", 4.4, (0.86, 0.84, 0.8), [Pu(0.6, 4.2, 2.8, abierto(3, 0.2)), Pu(4.9, 8.2, 2.8, abierto(3, 0.2)), M(0, 8.8, -0.3, 0.5, 0.02, AZ), M(0, 8.8, 0.5, 1.0, 0.02, (0.75, 0.36, 0.1)), M(0, 8.8, 2.95, 3.2, 0.5, (0.8, 0.78, 0.74)), L("MUEBLES RÚSTICOS", 4.4, 3.5, 0.45, OXIDO, NEGRITA, 5.4, 0.03), muebles(4.25, 4.9, 4),
        X(lambda m, f, n: [(caja(m, f, u - 0.16, u + 0.16, n.piso + 4.2, n.piso + 6.5, -0.5, -0.1, "estuco", BLANCA, "uUdD")) for u in (0.3, 2.35, 4.4, 6.45, 8.5)]), X(lambda m, f, n: caja(m, f, 0.1, 8.7, n.piso + 6.3, n.piso + 6.55, -5.0, -0.05, "estuco", BLANCA, "uUyYdD")), Tejas(0.0, 8.8, 6.5, 0.6, 0.4), Balaustrada(0.4, 8.4, 4.4, BLANCA), copa(1.4, 41, 2.6, 1.9), copa(6.9, 43, 2.6, 1.9)], marco=0),
    "MoradaPuertaBlanca": casa("MoradaPuertaBlanca", 8.2, (0.34, 0.2, 0.5), [Pu(1.2, 4.6, 2.9, de_tableros(BLANCA, 0.6, 3)), M(0, 5.9, 3.2, 3.4, 0.5, BLANCA), V(0.8, 2.2, 4.0, 5.2, marco=BLANCA, hoja=aluminio), V(3.4, 4.8, 4.0, 5.2, marco=BLANCA, hoja=aluminio), M(0, 5.9, 5.9, 6.1, 0.4, BLANCA), V(0.9, 2.4, 6.4, 7.6, marco=BLANCA, hoja=oscura), M(3.6, 5.4, 6.1, 8.5, 0.35, BLANCA), V(5.45, 5.8, 6.4, 7.6, marco=0, hoja=oscura)], marco=BLANCA, g=0.1),
    "GrisPersianas": casa("GrisPersianas", 7.2, (0.7, 0.7, 0.69), [Pu(0.3, 2.3, 2.8, blanca_l), E_(1.3, 1.6), Pu(2.8, 4.8, 2.8, blanca_l), E_(3.8, 1.6), M(0, 5.1, 3.4, 4.5, 0.6, GRIS_C), V(0.4, 2.2, 4.6, 5.8, marco=0, hoja=aluminio), V(2.8, 4.7, 4.6, 5.8, marco=0, hoja=aluminio), M(0, 5.1, 6.3, 7.2, 0.6, GRIS_C)], marco=0),
    "CocinasClosets": casa("CocinasClosets", 4.4, (0.84, 0.84, 0.84), [Pu(1.5, 4.4, 2.7, abierto(3, 0.1)), Rayas(1.2, 4.7, 2.7, 0.7, [(0.2, 0.34, 0.6), BLANCA]), M(0.6, 5.6, 3.3, 4.1, 0.5, BLANCA), *[L(t, u, y, h, AZ, NEGRITA, 1.1, 0.02) for u in (0.7, 5.2) for t, y, h in (("COCINAS", 2.3, 0.24), ("CLOSETS", 1.95, 0.24), ("PUERTAS", 1.6, 0.24))]], marco=0, zocalo=(0.2, AZ), pretil=0.2),
    "TorreNegraAzul": casa("TorreNegraAzul", 12.0, (0.84, 0.85, 0.86), [Azulejo(0.0, 2.2, -0.3, 11.8, (0.05, 0.055, 0.06), (0.07, 0.075, 0.08)), Azulejo(2.2, 5.4, -0.3, 3.0, (0.05, 0.055, 0.06), (0.07, 0.075, 0.08)), Pu(6.4, 9.0, 3.2, cuadros), Pu(9.5, 12.8, 3.2, blanca_l), M(5.5, 13.28, 3.5, 4.6, 0.35, AZ, "liso"), M(5.5, 6.2, -0.3, 3.5, 0.35, AZ, "liso"), L("145", 12.6, 4.0, 0.3, BLANCA, NEGRITA, None, 0.37), *[V(a, b, y, y + 1.9, marco=0, hoja=de_vidrio((0.6, 0.7, 0.66), 4)) for y in (5.0, 8.2) for a, b in ((2.6, 5.8), (6.4, 9.4), (9.8, 12.9))], V(2.6, 5.2, 3.2, 4.6, marco=0, hoja=de_vidrio((0.6, 0.7, 0.66), 4)), M(0, 13.28, 10.8, 12.0, 0.2, (0.05, 0.055, 0.06)), Seto(3.4, 4.2, -0.1, 0.9, 0.5, 4)], marco=0),
    "AdobeVieja": casa("AdobeVieja", 4.0, (0.74, 0.62, 0.44), [Pu(1.6, 2.6, 2.4, blanca_p), Pu(4.8, 6.4, 2.3, de_tablas((0.55, 0.42, 0.26))), Ladrillo(0.2, 1.5, -0.2, 1.0, (0.6, 0.34, 0.22)), Ladrillo(3.0, 4.6, -0.2, 0.8, (0.6, 0.34, 0.22)), *Grafos([("147", 2.1, 2.9, 0.3, TINTA, MANO), ("147", 3.7, 1.9, 0.5, (0.6, 0.44, 0.3), MANO)])], marco=0, reg="concreto", pretil=0.1, manchas=((1.0, 2.6, 0.5), (3.6, 3.0, 0.4), (6.6, 1.2, 0.3))),
    "MueblesUno": mueblería("MueblesUno", 12.0, 3),
    "MueblesDos": mueblería("MueblesDos", 12.0, 8, copa(0.5, 31, 3.0, 2.2)),
    "MueblesTres": mueblería("MueblesTres", 12.0, 15),
    "MueblesCuatro": mueblería("MueblesCuatro", 12.0, 22, copa(11.0, 33, 3.0, 2.2)),
    "BardaHules": casa("BardaHules", 3.4, (0.5, 0.4, 0.32), [copa(4.6, 35, 3.2, 2.4), Laja(0.1, 8.8, -0.2, 3.2, (0.56, 0.44, 0.36), 12), Seto(0.2, 8.8, 2.4, 3.9, 0.4, 13)], marco=0, reg="concreto", pretil=0.1),
    "Mobiliario": mobiliario,
}

if __name__ == "__main__":
    Calle("boulevard_norte").construir(RECETAS)
