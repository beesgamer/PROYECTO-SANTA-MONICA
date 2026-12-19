"""Muebles de los interiores del juego que van dentro de un edificio de calle: casa segura y taller.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_interiores_juego.py

Salen a assets/models/interiors/<nombre>.glb y los coloca tools/place_interiores.gd. Ejes del cuarto: origen al centro del
piso, x a la derecha de quien mira hacia +Z y -Z = la calle. Los muros, el piso y el cielo son el `Interior` del edificio.
La malla se llama `Interior` para llevar el mismo material (calles_muros_interior.tres). Sin luces: son de InteriorZone.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_tipos import *

F = Frente((0, 0), (1, 0))  # u = -x, d = -z
MADERA_C, MADERA_O, TELA, CROMO, CAUCHO = (0.5, 0.3, 0.16), (0.24, 0.12, 0.06), (0.16, 0.24, 0.34), (1.1, 1.1, 1.12), (0.035, 0.035, 0.037)
ROJO_T, AMARILLO_T, GRIS_T = (0.5, 0.05, 0.04), (0.75, 0.5, 0.06), (0.3, 0.31, 0.33)


def ao_cuarto(p):
    return 0.62 + 0.3 * float(C.suave(0.0, 1.2, p[1]))


def b(m, x0, x1, y0, y1, z0, z1, reg="liso", color=BLANCO, caras="uUyYdD"):
    """Caja en ejes del cuarto. caras: u/U = x menor/mayor, d/D = z menor (calle)/mayor (fondo)."""
    caja(m, F, -x1, -x0, y0, y1, -z1, -z0, reg, color, caras.translate(str.maketrans("uUdD", "UuDd")))


def cojin(m, x0, x1, y0, y1, z0, z1, color, r=0.05):
    """Bloque acolchado: canto rebajado arriba."""
    b(m, x0, x1, y0, y1 - r, z0, z1, "liso", color, "uUdDy")
    b(m, x0 + r, x1 - r, y1 - r, y1, z0 + r, z1 - r, "liso", [1.12 * c for c in color], "Y")
    for a, c in (((x0, z0, x1, z0), (x0 + r, z0 + r, x1 - r, z0 + r)), ((x1, z1, x0, z1), (x1 - r, z1 - r, x0 + r, z1 - r)), ((x0, z1, x0, z0), (x0 + r, z1 - r, x0 + r, z0 + r)), ((x1, z0, x1, z1), (x1 - r, z0 + r, x1 - r, z1 - r))):
        n = (a[0] + a[2] - x0 - x1, 1.0, a[1] + a[3] - z0 - z1)
        m.cara([(a[0], y1 - r, a[1]), (a[2], y1 - r, a[3]), (c[2], y1, c[3]), (c[0], y1, c[1])], n, "liso", [1.06 * k for k in color], [(0.3, 0.3)] * 4)


def patas(m, x0, x1, z0, z1, y, g=0.05, color=MADERA_O):
    for x in (x0, x1 - g):
        for z in (z0, z1 - g):
            b(m, x, x + g, 0, y, z, z + g, "tablas", color, "uUdD")


def cil(m, x, z, y0, y1, r, reg="liso", color=BLANCO, n=14, r1=None):
    P.torno(m, [(r, 0), (r if r1 is None else r1, y1 - y0), (0, y1 - y0)], n, reg, color, c=(x, y0, z))


def llanta(m, x, y, z, r=0.31, g=0.2, acostada=True, rin=False):
    """Neumático: acostado (eje vertical) o de pie con el eje hacia +Z."""
    k = 18
    per = [(r * 0.58, 0.02), (r * 0.72, 0.0), (r * 0.95, 0.02), (r, 0.05), (r, g - 0.05), (r * 0.95, g - 0.02), (r * 0.72, g), (r * 0.58, g - 0.02), (r * 0.55, g / 2), (r * 0.58, 0.02)]
    pt = (lambda a, q, h: (x + q * math.cos(a), y + h, z + q * math.sin(a))) if acostada else (lambda a, q, h: (x + q * math.cos(a), y + r + q * math.sin(a), z + h))
    for i in range(k):
        a0, a1 = 2 * math.pi * i / k, 2 * math.pi * (i + 1) / k
        for (q0, h0), (q1, h1) in zip(per, per[1:]):
            c = (a0 + a1) / 2
            dq, dh = h1 - h0, -(q1 - q0)  # normal del perfil
            n = (math.cos(c) * dq, dh, math.sin(c) * dq) if acostada else (math.cos(c) * dq, math.sin(c) * dq, dh)
            m.cara([pt(a0, q0, h0), pt(a1, q0, h0), pt(a1, q1, h1), pt(a0, q1, h1)], n, "liso", [1.5 * t if i % 2 and q0 > r * 0.93 else t for t in CAUCHO], [(0.3, 0.3)] * 4)
    if rin:
        for i in range(k):
            a0, a1 = 2 * math.pi * i / k, 2 * math.pi * (i + 1) / k
            m.cara([pt(0, 0, g * 0.7), pt(a0, r * 0.58, g * 0.8), pt(a1, r * 0.58, g * 0.8)], (0, 0, 1) if not acostada else (0, 1, 0), "aluminio", (0.8, 0.8, 0.82), [(0.4, 0.4), (0.5, 0.4), (0.5, 0.5)])


def cuadro(m, x0, x1, y0, y1, z, hacia, color, marco=MADERA_O):
    """Cuadro en un muro de z constante; hacia = ±1."""
    a, c = (z, z + 0.03 * hacia)
    b(m, x0, x1, y0, y1, min(a, c), max(a, c), "tablas", marco)
    w = z + 0.034 * hacia
    b(m, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, w - 0.002, w + 0.002, "liso", color, "dD")


# ---------------------------------------------------------------- casa segura
def casa_segura():
    """Cuarto de 9.7 × 8.4 m con la puerta en x ≈ -3.3. El punto de guardado queda libre en (1.2, 0.6)."""
    m = Malla(ao_cuarto)
    X0, X1, Z0, Z1 = -4.8, 4.8, -4.15, 4.33
    # Cama en el rincón del fondo, buró y ropero.
    b(m, 2.7, 4.7, 0.12, 0.34, 2.1, 4.25, "tablas", MADERA_O)
    patas(m, 2.7, 4.7, 2.1, 4.25, 0.14, 0.08)
    cojin(m, 2.76, 4.64, 0.34, 0.6, 2.14, 4.2, (0.8, 0.78, 0.72))
    cojin(m, 2.72, 4.68, 0.5, 0.66, 2.1, 3.45, (0.34, 0.1, 0.1), 0.06)
    for x in (2.86, 3.76):
        cojin(m, x, x + 0.78, 0.6, 0.76, 3.66, 4.12, (0.88, 0.86, 0.8), 0.07)
    b(m, 2.64, 4.76, 0.3, 1.15, 4.22, 4.31, "tablas", MADERA_O)
    b(m, 2.05, 2.5, 0, 0.55, 3.8, 4.25, "tablas", MADERA_C)
    cil(m, 2.27, 4.02, 0.55, 0.85, 0.05, "liso", (0.6, 0.5, 0.3), 8, 0.03)
    P.torno(m, [(0.17, 0), (0.1, 0.22)], 12, "liso", (1.0, 0.88, 0.62), c=(2.27, 0.82, 4.02))
    b(m, 4.2, 4.76, 0, 2.05, 0.2, 1.75, "tablas", MADERA_C)
    for z in (0.24, 0.99):
        b(m, 4.17, 4.2, 0.12, 1.98, z, z + 0.72, "tablas", [1.15 * k for k in MADERA_C])
    for z in (0.92, 1.03):
        b(m, 4.14, 4.17, 1.0, 1.14, z - 0.01, z + 0.01, "hierro", (2, 2, 2))
    # Cocina a lo largo del muro del fondo.
    b(m, -4.7, -1.2, 0.08, 0.86, 3.72, 4.3, "liso", (0.62, 0.64, 0.58))
    b(m, -4.74, -1.16, 0.86, 0.91, 3.68, 4.31, "concreto", (0.5, 0.48, 0.46))
    for i in range(5):
        if i != 2:
            b(m, -4.64 + 0.7 * i, -4.02 + 0.7 * i, 0.14, 0.8, 3.69, 3.72, "liso", (0.72, 0.74, 0.67))
            b(m, -4.12 + 0.7 * i, -4.08 + 0.7 * i, 0.5, 0.66, 3.66, 3.69, "aluminio", CROMO)
    b(m, -3.3, -2.64, 0.0, 0.93, 3.64, 4.28, "liso", (0.86, 0.86, 0.84))  # estufa
    b(m, -3.22, -2.72, 0.2, 0.62, 3.62, 3.64, "vidrio", (0.2, 0.2, 0.22), "d")
    b(m, -3.22, -2.72, 0.68, 0.71, 3.59, 3.62, "aluminio", CROMO)
    for x in (-3.13, -2.81):
        for z in (3.8, 4.1):
            cil(m, x, z, 0.93, 0.955, 0.09, "hierro", (1, 1, 1), 10)
    cil(m, -2.81, 4.08, 0.955, 1.16, 0.13, "aluminio", (0.75, 0.75, 0.78), 14, 0.14)
    b(m, -3.36, -2.58, 1.62, 1.82, 3.9, 4.31, "aluminio", (0.9, 0.9, 0.9))
    for a, e in ((-4.7, -3.45), (-2.5, -1.2)):
        b(m, a, e, 1.5, 2.15, 3.98, 4.31, "liso", (0.62, 0.64, 0.58))
        b(m, a + 0.04, (a + e) / 2 - 0.02, 1.54, 2.11, 3.96, 3.98, "liso", (0.72, 0.74, 0.67))
        b(m, (a + e) / 2 + 0.02, e - 0.04, 1.54, 2.11, 3.96, 3.98, "liso", (0.72, 0.74, 0.67))
    for i, x in enumerate((-2.2, -1.95, -1.72)):
        cil(m, x, 4.1, 0.91, 1.1 + 0.03 * i, 0.06, "liso", [(0.5, 0.1, 0.06), (0.2, 0.35, 0.2), (0.7, 0.55, 0.2)][i], 10)
    m.plano(lambda u, y: F(u, y, -4.318), 1.2, 4.7, 0.91, 1.5, (0, 0, -1), "mosaico", (0.9, 0.95, 0.92))
    b(m, -1.0, -0.28, 0.03, 1.78, 3.6, 4.28, "liso", (0.8, 0.79, 0.74))  # refrigerador
    b(m, -1.0, -0.28, 1.18, 1.2, 3.585, 3.6, "liso", (0.3, 0.3, 0.3), "dyY")
    for y0, y1 in ((0.75, 1.12), (1.26, 1.5)):
        b(m, -0.36, -0.33, y0, y1, 3.56, 3.6, "aluminio", CROMO)
    for x, y, c in ((-0.85, 1.45, (0.7, 0.1, 0.1)), (-0.7, 1.5, (0.1, 0.3, 0.6)), (-0.8, 0.95, (0.9, 0.7, 0.1))):
        b(m, x, x + 0.08, y, y + 0.1, 3.592, 3.6, "liso", c, "d")
    # Mesa de comer con hule y tres sillas.
    b(m, -4.2, -2.9, 0.72, 0.76, 0.9, 2.1, "tablas", MADERA_C)
    b(m, -4.22, -2.88, 0.755, 0.765, 0.88, 2.12, "liso", (0.55, 0.12, 0.1), "uUdDY")
    patas(m, -4.15, -2.95, 0.95, 2.05, 0.72, 0.06)
    cil(m, -3.5, 1.5, 0.765, 0.83, 0.14, "cantera", (0.8, 0.4, 0.22), 14, 0.2)
    for x, z in ((-3.45, 1.5), (-3.62, 1.42), (-3.5, 1.62)):
        P.torno(m, [(0, 0), (0.05, 0.02), (0.06, 0.06), (0.04, 0.11), (0, 0.12)], 8, "liso", [(0.8, 0.5, 0.06), (0.65, 0.12, 0.06), (0.3, 0.45, 0.1)][int(abs(z * 10)) % 3], c=(x, 0.8, z))
    for x, z, e in ((-4.0, 2.2, 1), (-3.4, 0.35, -1), (-2.75, 1.3, 2)):
        w = 0.44
        b(m, x, x + w, 0.43, 0.47, z, z + w, "tablas", MADERA_C)
        patas(m, x, x + w, z, z + w, 0.43, 0.04)
        if e == 2:
            b(m, x + w - 0.04, x + w, 0.47, 0.95, z, z + w, "tablas", MADERA_C)
        else:
            q = z + w - 0.04 if e == 1 else z
            b(m, x, x + w, 0.6, 0.95, q, q + 0.04, "tablas", MADERA_C)
            for k in (x, x + w - 0.04):
                b(m, k, k + 0.04, 0.47, 0.6, q, q + 0.04, "tablas", MADERA_C)
    # Sala: sofá contra la calle, tapete, mesa baja y televisión.
    b(m, -0.6, 3.0, 0.006, 0.014, -3.4, -1.0, "liso", (0.36, 0.12, 0.09), "Y")
    b(m, -0.45, 2.85, 0.012, 0.018, -3.25, -1.15, "liso", (0.62, 0.48, 0.3), "Y")
    b(m, -0.3, 2.7, 0.016, 0.022, -3.1, -1.3, "liso", (0.3, 0.13, 0.1), "Y")
    cojin(m, 0.0, 2.2, 0.1, 0.42, -4.0, -3.15, TELA)
    cojin(m, 0.0, 2.2, 0.42, 0.86, -4.08, -3.84, TELA, 0.07)
    for x in (-0.2, 2.2):
        cojin(m, x, x + 0.22, 0.1, 0.62, -4.06, -3.12, TELA, 0.06)
    for x in (0.04, 1.12):
        cojin(m, x, x + 1.04, 0.42, 0.56, -3.82, -3.14, [1.2 * c for c in TELA], 0.05)
    cojin(m, 1.7, 2.12, 0.56, 0.92, -3.86, -3.7, (0.7, 0.42, 0.1), 0.05)
    b(m, 0.55, 1.65, 0.34, 0.39, -2.5, -1.9, "tablas", MADERA_O)
    patas(m, 0.6, 1.6, -2.45, -1.95, 0.34)
    b(m, 0.75, 1.0, 0.39, 0.41, -2.35, -2.15, "liso", (0.85, 0.83, 0.75))
    cil(m, 1.35, -2.2, 0.39, 0.5, 0.04, "liso", (0.2, 0.35, 0.6), 10)
    b(m, 4.25, 4.76, 0, 0.5, -3.2, -1.2, "tablas", MADERA_O)  # mueble de la tele, en el muro derecho
    b(m, 4.5, 4.56, 0.6, 1.28, -2.8, -1.6, "liso", (0.02, 0.02, 0.025))
    b(m, 4.49, 4.5, 0.64, 1.24, -2.76, -1.64, "vidrio", (0.12, 0.13, 0.16), "u")
    b(m, 4.44, 4.64, 0.5, 0.6, -2.35, -2.05, "liso", (0.03, 0.03, 0.03))
    b(m, 4.3, 4.6, 0.5, 0.57, -1.5, -1.25, "liso", (0.1, 0.1, 0.11))
    # Librero junto a la tele, con libros y una radio.
    b(m, 4.42, 4.76, 0, 1.9, -0.95, -0.1, "tablas", MADERA_C, "UYdDy")
    for k in range(5):
        b(m, 4.4, 4.74, 0.1 + 0.44 * k, 0.13 + 0.44 * k, -0.95, -0.1, "tablas", MADERA_C)
    for z in (-0.95, -0.13):
        b(m, 4.4, 4.74, 0, 1.9, z, z + 0.03, "tablas", MADERA_C)
    al = np.random.default_rng(12)
    for k in range(4):
        z = -0.9
        while z < -0.25 and not (k == 2 and z > -0.6):
            g, h = al.uniform(0.02, 0.05), al.uniform(0.2, 0.32)
            b(m, 4.46, 4.68, 0.13 + 0.44 * k, 0.13 + 0.44 * k + h, z, z + g, "liso", [al.uniform(0.08, 0.6) for _ in range(3)], "udDY")
            z += g + 0.003
    b(m, 4.45, 4.62, 1.01, 1.2, -0.55, -0.2, "liso", (0.25, 0.1, 0.08))
    # Adornos: cuadros, calendario, espejo y perchero; hoja de la puerta abierta contra el muro.
    cuadro(m, -0.1, 0.9, 1.45, 2.1, 4.32, -1, (0.35, 0.5, 0.55))
    cuadro(m, 1.15, 1.75, 1.4, 2.15, 4.32, -1, (0.6, 0.35, 0.2))
    cuadro(m, 0.3, 1.9, 1.35, 2.15, -4.14, 1, (0.3, 0.42, 0.28))
    b(m, -4.8, -4.76, 1.3, 1.75, 0.2, 0.55, "liso", (0.86, 0.84, 0.78), "UyYdD")
    b(m, -4.76, -4.755, 1.55, 1.73, 0.22, 0.53, "liso", (0.15, 0.4, 0.55), "U")
    b(m, -4.8, -4.66, 1.7, 1.78, -2.6, -1.4, "tablas", MADERA_O)
    for i, z in enumerate((-2.45, -2.1, -1.75)):
        C.prenda(m, Frente((4.72, 4.0), (4.72, -4.0)), 4.0 - z - 0.0, 1.68, 0.1, 0.8, (i * 3 + 1) % 8, False)
    b(m, -4.0, -3.95, 0.02, 2.4, -4.1, -2.95, "tablas", PORTON)
    # Macetas junto a la entrada y costales y cajas de mudanza en el rincón.
    for x, z, r in ((-1.2, -3.8, 0.2), (-1.65, -3.85, 0.15)):
        P.torno(m, [(r * 0.7, 0), (r, r * 1.7), (r * 1.1, r * 1.7), (r * 1.1, r * 2), (r * 0.9, r * 2), (0, r * 1.8)], 12, "cantera", (0.78, 0.36, 0.2), c=(x, 0, z))
        for k in range(26):
            a, h = al.uniform(0, 2 * math.pi), al.uniform(0.2, 0.75) * r * 4
            p = (x + math.cos(a) * r * 0.4, 2 * r, z + math.sin(a) * r * 0.4)
            q = (x + math.cos(a) * r * 1.9, 2 * r + h, z + math.sin(a) * r * 1.9)
            w = (-math.sin(a) * 0.05, 0, math.cos(a) * 0.05)
            m.doble([(p[0] - w[0], p[1], p[2] - w[2]), (p[0] + w[0], p[1], p[2] + w[2]), (q[0] + w[0] * 0.3, q[1], q[2] + w[2] * 0.3), (q[0] - w[0] * 0.3, q[1], q[2] - w[2] * 0.3)], (math.cos(a), 0.6, math.sin(a)), "liso", (0.12, 0.3, 0.09), [(0.3, 0.3)] * 4)
    return m


def casa_segura_col():
    m = Malla()
    for x0, x1, h, z0, z1 in ((2.64, 4.8, 0.66, 2.1, 4.33), (2.05, 2.5, 0.85, 3.8, 4.33), (4.17, 4.8, 2.05, 0.2, 1.75), (-4.8, -0.28, 0.95, 3.64, 4.33), (-1.0, -0.28, 1.78, 3.6, 4.33), (-4.2, -2.9, 0.76, 0.9, 2.1),
                              (-4.0, -3.56, 0.95, 2.2, 2.64), (-3.4, -2.96, 0.95, 0.35, 0.79), (-2.75, -2.31, 0.95, 1.3, 1.74), (-0.2, 2.42, 0.6, -4.15, -3.14), (0.55, 1.65, 0.39, -2.5, -1.9), (4.25, 4.8, 1.28, -3.2, -1.2), (4.4, 4.8, 1.9, -0.95, -0.1), (-1.82, -0.98, 0.4, -4.1, -3.58)):
        P.prisma(m, [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], 0, h)
    return m


# ---------------------------------------------------------------- taller
PORTON = (0.36, 0.22, 0.09)


def taller():
    """Cuarto de 6.2 a 7 × 10.4 m. Un carril de 4 m queda libre hasta z = 3.1 para meter el coche."""
    m = Malla(ao_cuarto)
    al = np.random.default_rng(3)
    # Banco de trabajo con tornillo, al fondo.
    b(m, -2.2, 1.0, 0.82, 0.9, 4.5, 5.28, "tablas", MADERA_C)
    patas(m, -2.15, 0.95, 4.55, 5.25, 0.82, 0.1, GRIS_T)
    b(m, -2.1, 0.9, 0.2, 0.24, 4.6, 5.25, "tablas", MADERA_O)
    for x, c in ((-1.9, ROJO_T), (-1.2, (0.1, 0.2, 0.4)), (0.0, GRIS_T)):
        b(m, x, x + 0.5, 0.24, 0.5, 4.75, 5.15, "liso", c)
    b(m, 0.45, 0.65, 0.9, 1.06, 4.56, 4.86, "liso", (0.1, 0.22, 0.4))
    b(m, 0.49, 0.61, 1.0, 1.1, 4.44, 4.56, "liso", (0.1, 0.22, 0.4))
    b(m, -1.0, -0.45, 0.9, 1.16, 4.85, 5.1, "liso", ROJO_T)
    b(m, -0.95, -0.5, 1.2, 1.22, 4.96, 4.99, "hierro", (2, 2, 2))
    for i in range(5):
        cil(m, -2.0 + 0.14 * i, 5.1, 0.9, 1.08 + 0.03 * (i % 2), 0.045, "liso", [(0.6, 0.5, 0.06), (0.06, 0.2, 0.5), ROJO_T, (0.1, 0.3, 0.12), (0.5, 0.5, 0.5)][i], 8)
    # Tablero de herramientas.
    b(m, -2.1, 0.9, 1.35, 2.35, 5.33, 5.36, "tablas", (0.62, 0.48, 0.3), "dyYuU")
    for i in range(9):  # llaves en escalera
        x, h = -1.95 + 0.11 * i, 0.16 + 0.03 * i
        b(m, x, x + 0.022, 2.2 - h, 2.2, 5.3, 5.33, "aluminio", CROMO)
        for y in (2.2 - h, 2.17):
            b(m, x - 0.014, x + 0.036, y, y + 0.045, 5.295, 5.33, "aluminio", CROMO)
    for i in range(4):  # martillos y pinzas
        x = -0.8 + 0.2 * i
        b(m, x, x + 0.03, 1.8, 2.12, 5.3, 5.33, "tablas", (0.5, 0.2, 0.08))
        b(m, x - 0.05, x + 0.08, 2.1, 2.16, 5.28, 5.33, "hierro", (2.5, 2.5, 2.5))
    for i in range(6):  # desarmadores
        x = 0.06 + 0.12 * i
        b(m, x, x + 0.03, 2.02, 2.14, 5.295, 5.33, "liso", (ROJO_T, AMARILLO_T)[i % 2])
        b(m, x + 0.01, x + 0.02, 1.84, 2.02, 5.31, 5.32, "aluminio", CROMO)
    b(m, -1.9, -0.9, 1.45, 1.5, 5.18, 5.33, "tablas", MADERA_C)
    for i in range(6):
        b(m, -1.85 + 0.16 * i, -1.73 + 0.16 * i, 1.5, 1.6, 5.2, 5.32, "liso", [al.uniform(0.1, 0.5) for _ in range(3)])
    # Compresor en el rincón y gato de patín.
    x, z = 2.2, 4.75
    P.tubo(m, [(x - 0.55, 0.42, z), (x + 0.55, 0.42, z)], 0.22, 14, "liso", ROJO_T, tapas=True)
    for e in (-0.4, 0.4):
        b(m, x + e - 0.03, x + e + 0.03, 0, 0.25, z - 0.2, z + 0.2, "liso", (0.05, 0.05, 0.05))
    b(m, x - 0.3, x + 0.1, 0.63, 0.92, z - 0.14, z + 0.14, "liso", (0.08, 0.08, 0.09))
    cil(m, x + 0.28, z, 0.63, 0.95, 0.1, "aluminio", (0.7, 0.7, 0.72), 10)
    P.tubo(m, [(x - 0.1, 0.8, z), (x - 0.1, 1.4, z + 0.3), (x - 0.1, 2.3, 5.3), (x - 0.5, 2.5, 5.3)], 0.015, 5, "liso", (0.6, 0.1, 0.05))
    b(m, 1.2, 1.5, 0.06, 0.16, 3.5, 4.15, "liso", AMARILLO_T)
    P.tubo(m, [(1.35, 0.14, 3.55), (1.35, 0.95, 3.2)], 0.02, 5, "hierro", (2, 2, 2))
    # Estante de llantas en el muro izquierdo del fondo y pilas en el suelo.
    X = -3.0
    for z0 in (1.2, 4.2):
        for x in (X - 0.2, X + 0.28):
            b(m, x, x + 0.04, 0, 2.6, z0, z0 + 0.04, "hierro", (1.2, 0.5, 0.3))
    for y in (0.9, 1.75):
        for x in (X - 0.12, X + 0.2):
            b(m, x, x + 0.04, y, y + 0.04, 1.2, 4.24, "hierro", (1.2, 0.5, 0.3))
    for y in (0.0, 0.94, 1.79):
        z = 1.3
        while z < 3.95:  # de canto: el eje corre a lo largo del muro
            g = al.uniform(0.18, 0.22)
            llanta(m, X + 0.06, y, z, 0.3 + 0.01 * int(al.integers(3)), g, False)
            z += g + 0.02
    for x, z, k in ((2.85, 3.6, 5), (2.95, 2.9, 3)):
        for i in range(k):
            llanta(m, x + al.uniform(-0.02, 0.02), 0.2 * i, z + al.uniform(-0.02, 0.02), 0.31, 0.2, True, i == k - 1 and k == 3)
    # Tambos de aceite, anaquel de refacciones y extintor en el muro derecho.
    for x, z, c in ((2.95, 2.05, (0.06, 0.16, 0.36)), (2.95, 1.42, ROJO_T)):
        P.torno(m, [(0.285, 0), (0.285, 0.28), (0.3, 0.3), (0.285, 0.32), (0.285, 0.57), (0.3, 0.59), (0.285, 0.61), (0.285, 0.88), (0, 0.86)], 16, "liso", c, c=(x, 0, z))
    for k in range(4):
        b(m, 2.82, 3.16, 0.5 + 0.5 * k, 0.53 + 0.5 * k, -2.2, -0.2, "hierro", (1.0, 1.1, 1.3))
        z = -2.1
        while z < -0.45:
            g, h = al.uniform(0.14, 0.3), al.uniform(0.12, 0.32)
            b(m, 2.86, 3.12, 0.53 + 0.5 * k, 0.53 + 0.5 * k + h, z, z + g, "liso", [al.uniform(0.15, 0.7) * q for q in ((1, 0.8, 0.55), (0.9, 0.2, 0.15), (0.3, 0.5, 0.9), (0.95, 0.9, 0.8))[int(al.integers(4))]])
            z += g + 0.03
    for z in (-2.22, -0.2):
        for x in (2.8, 3.13):
            b(m, x, x + 0.035, 0, 2.2, z, z + 0.035, "hierro", (1.0, 1.1, 1.3))
    cil(m, -3.14, -0.2, 1.0, 1.45, 0.08, "liso", (0.65, 0.04, 0.03), 12)
    b(m, -3.26, -3.22, 1.5, 1.75, -0.35, -0.05, "liso", (0.65, 0.04, 0.03), "UyYdD")
    # Carteles viejos y lista de precios en el muro izquierdo.
    for z0, z1, y0, y1, c in ((-3.6, -2.2, 1.3, 2.3, BLANCA), (-1.8, -1.0, 1.4, 2.4, (0.75, 0.5, 0.06))):
        b(m, -3.26, -3.23, y0, y1, z0, z1, "liso", c, "UyYdD")
    pared = Frente((3.23, 5.0), (3.23, -5.0))  # u corre hacia -z
    for i, t in enumerate(("PONCHADURAS", "BALANCEO", "ALINEACIÓN", "AFINACIÓN")):
        letras(m, pared, t, 5.0 + 2.9, 2.12 - 0.22 * i, 0.13, 0.006, TINTA, NEGRITA, 1.15)
    letras(m, pared, "ACEITES", 5.0 + 1.4, 2.0, 0.17, 0.006, ROJO, NEGRITA, 0.7)
    # Piso manchado de aceite y marcas del carril.
    for x, z, r in ((0.4, 1.4, 0.45), (-0.5, 2.6, 0.3), (1.1, -0.8, 0.35), (0.1, -2.4, 0.5)):
        k = [(x + r * al.uniform(0.6, 1.1) * math.cos(a), 0.006, z + r * al.uniform(0.6, 1.1) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)[:-1]]
        for p, q in zip(k, k[1:] + k[:1]):
            m.cara([(x, 0.006, z), p, q], (0, 1, 0), "liso", (0.09, 0.08, 0.075), [(0.3, 0.3)] * 3)
    # Tubos fluorescentes: solo la pieza.
    for z in (-2.5, 2.0):
        b(m, -0.3, 1.1, 3.74, 3.8, z - 0.1, z + 0.1, "liso", (0.8, 0.8, 0.8))
        for e in (-0.05, 0.05):
            P.tubo(m, [(-0.25, 3.71, z + e), (1.05, 3.71, z + e)], 0.02, 6, "liso", (1, 1, 0.96))
    return m


def taller_col():
    m = Malla()
    for x0, x1, h, z0, z1 in ((-2.2, 1.0, 0.95, 4.5, 5.35), (1.62, 2.78, 0.95, 4.5, 5.0), (1.2, 1.5, 0.2, 3.5, 4.15), (-3.4, -2.64, 2.3, 1.2, 4.24), (2.55, 3.4, 1.0, 1.1, 3.95), (2.8, 3.3, 2.2, -2.22, -0.17)):
        P.prisma(m, [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], 0, h)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = C.texturas()
    C.CALLES = os.path.join(K.RAIZ, "assets", "models")
    for nombre, malla, choque in (("casa_segura", casa_segura, casa_segura_col), ("taller_mecanico", taller, taller_col)):
        C.exportar("interiors", nombre, [("Interior", malla, False), ("Colision-colonly", choque, False)], mats["muros"])
