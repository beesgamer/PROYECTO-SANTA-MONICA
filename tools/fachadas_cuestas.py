"""Paleta y piezas comunes de las calles de las zonas 2 y 3 (lotes 21 en adelante)."""
from fachadas_tipos import *

PALIDA, MENTA, CORAL_C, OCRE, SALMON = (0.82, 0.55, 0.5), (0.45, 0.7, 0.52), (0.88, 0.42, 0.32), (0.72, 0.46, 0.14), (0.88, 0.5, 0.36)
GRIS_C, GRIS_O, OXIDO, ROJA = (0.52, 0.52, 0.52), (0.3, 0.32, 0.33), (0.5, 0.12, 0.07), (0.62, 0.15, 0.11)
ADOBE, CAFE, MARRON, ROSA_V, ROSA_C = (0.6, 0.47, 0.36), (0.2, 0.1, 0.06), (0.42, 0.22, 0.08), (0.75, 0.16, 0.42), (0.9, 0.66, 0.74)
AMARILLA, CREMITA, LADRILLO, AZUL_C, AZUL_V = (0.88, 0.68, 0.28), (0.9, 0.8, 0.62), (0.6, 0.25, 0.13), (0.28, 0.42, 0.6), (0.05, 0.2, 0.6)
blanca_v = de_vidrio((0.85, 0.85, 0.82), 3)
cuadros = de_reja((0.8, 0.8, 0.78))
lamina = corre(CLARA)
negra = corre((0.09, 0.09, 0.1))
parda = corre((0.2, 0.14, 0.11))
blanca_l = de_tableros((0.85, 0.86, 0.86), 0.45, 1)
blanca_p = de_tableros((0.85, 0.85, 0.82), 0.5, 3)
garage = de_tableros((0.82, 0.8, 0.74), 0.0, 5)
tablas_n = de_tablas((0.08, 0.07, 0.07))


def E_(u, y=1.6):
    """Letrero de no estacionarse."""
    return R(u - 0.28, u + 0.28, y, y + 0.56, BLANCA, ("E", 0.5, 0.34, ROJA), d=0.03)


def Placa(u, y, texto):
    """Nombre de la calle en la esquina."""
    return R(u, u + 0.9, y, y + 0.32, BLANCA, (texto, 0.5, 0.11, TINTA, FINA, 0.8), d=0.03)


def Ladrillo(u0, u1, y0, y1, color=LADRILLO, sale=0.02):
    """Paño de ladrillo aparente con sus hiladas."""
    def f_(m, f, n):
        Y = n.piso
        m.plano(lambda u, y: f(u, y, sale), u0, u1, Y + y0, Y + y1, f.dir(0, 0, 1), "concreto", [min(1.6, 1.25 * c + 0.12) for c in color])
        if lejos():
            return
        al = np.random.default_rng(int(u0 * 13 + y0 * 7) + 3)
        g = 1.0 if (u1 - u0) * (y1 - y0) < 45 else 1.4  # los paños grandes llevan piezas algo mayores
        k = max(1, round((y1 - y0) / (0.095 * g)))
        h = (y1 - y0) / k
        for i in range(k):
            a = u0 - (0.15 * g if i % 2 else 0.0)
            while a < u1 - 0.03:
                p, q = max(a + 0.008, u0), min(a + 0.295 * g, u1)
                if q - p > 0.04:
                    t = al.uniform(0.78, 1.2)
                    m.cara([f(p, Y + y0 + h * i + 0.008, sale + 0.006), f(q, Y + y0 + h * i + 0.008, sale + 0.006), f(q, Y + y0 + h * (i + 1) - 0.004, sale + 0.006), f(p, Y + y0 + h * (i + 1) - 0.004, sale + 0.006)], f.dir(0, 0, 1), "liso", [min(1, t * c) for c in color])
                a += 0.303 * g
    return X(f_)


def vent(lista, y0, y1, **k):
    """Fila de ventanas sin marco."""
    k.setdefault("hoja", aluminio)
    k.setdefault("marco", 0)
    return [V(a, b, y0, y1, **k) for a, b in lista]


def volado(u0, u1, y, alto=0.3, sale=0.5, color=BLANCA):
    return M(u0, u1, y, y + alto, sale, color)


def disco(m, f, n, u, y, r, color, d, ry=None, k=12, lob=0, ang=0.0):
    """Mancha de pintura: disco, óvalo (ry) o flor de `lob` pétalos."""
    ry, Y = ry or r, n.piso
    def p(a):
        q = 1.0 - (0.45 * (0.5 + 0.5 * math.cos(lob * a)) if lob else 0.0)
        x, v = r * q * math.cos(a), ry * q * math.sin(a)
        return f(u + x * math.cos(ang) - v * math.sin(ang), Y + y + x * math.sin(ang) + v * math.cos(ang), d)
    k = max(k, lob * 4)
    for i in range(k):
        a, b = math.tau * i / k, math.tau * (i + 1) / k
        m.cara([f(u, Y + y, d), p(a), p(b)], f.dir(0, 0, 1), "liso", color, [(0.3, 0.3)] * 3)


def Mural(u0, u1, y0, y1, fondo, colores, semilla, tipo="flores"):
    """Mural pintado: flores, ondas o figuras sueltas."""
    def f_(m, f, n):
        Y, al = n.piso, np.random.default_rng(semilla)
        m.plano(lambda u, y: f(u, y, 0.008), u0, u1, Y + y0, Y + y1, f.dir(0, 0, 1), "liso", fondo)
        if lejos():
            return
        h, d = y1 - y0, 0.01
        if tipo == "ondas":
            for i, c in enumerate(colores * 2):
                for j in range(int((u1 - u0) / 0.3)):
                    u = u0 + 0.15 + 0.3 * j
                    y = y0 + h * (0.5 + 0.33 * math.sin(u * 0.9 + i * 0.8)) + (i - len(colores)) * 0.14
                    if y0 + 0.2 < y < y1 - 0.2:
                        d += 0.00001
                        disco(m, f, n, u, y, 0.21, c, d + 0.0015 * i, 0.09, 8, ang=0.33 * math.cos(u * 0.9 + i * 0.8))
            return
        for i in range(int((u1 - u0) * h * 1.3)):
            r = al.uniform(0.18, 0.5)
            u, y = al.uniform(u0 + r, u1 - r), al.uniform(y0 + r, y1 - r)
            d += 0.0004
            c = colores[i % len(colores)]
            if i % 3 == 2:
                disco(m, f, n, u, y, r, c, d, r * 0.35, 10, ang=al.uniform(0, 3.1))
            else:
                disco(m, f, n, u, y, r, c, d, lob=int(al.integers(5, 9)))
                d += 0.0004
                disco(m, f, n, u, y, r * 0.3, colores[(i + 2) % len(colores)], d, k=8)
    return X(f_)


def copa(u, semilla, y=2.3, r=1.6):
    """Laurel podado en la banqueta, delante de la fachada."""
    def f_(m, f, n):
        Y, al = n.piso, np.random.default_rng(semilla)
        caja(m, f, u - 0.09, u + 0.09, Y - 0.2, Y + y, 0.95, 1.13, "liso", (0.36, 0.28, 0.2), "uUD")
        C = (Y + y + 0.55, 1.04, r * 0.95, 0.75, 0.62)  # centro, fondo y semiejes de la copa
        verde = (0.06, 0.12, 0.03)
        a = [(math.pi * i / 5, math.tau * j / 10) for i in range(6) for j in range(11)]
        P = [f(u + 0.8 * C[2] * math.sin(p) * math.cos(t), C[0] + 0.8 * C[3] * math.cos(p), C[1] + 0.8 * C[4] * math.sin(p) * math.sin(t)) for p, t in a]
        for i in range(5):
            for j in range(10):
                o, t, p = i * 11 + j, math.tau * (j + 0.5) / 10, math.pi * (i + 0.5) / 5
                cara = [P[o], P[o + 1], P[o + 12], P[o + 11]]
                cara = [P[o], P[o + 12], P[o + 11]] if i == 0 else [P[o], P[o + 1], P[o + 11]] if i == 4 else cara
                m.cara(cara, f.dir(math.sin(p) * math.cos(t), math.cos(p), math.sin(p) * math.sin(t)), "liso", verde)
        for _ in range(90 if lejos() else 420):
            t, p, e = al.uniform(0, math.tau), math.acos(al.uniform(-1, 1)), al.uniform(0.82, 1.05)
            x, v, d = (e * C[2] * math.sin(p) * math.cos(t), e * C[3] * math.cos(p), e * C[4] * math.sin(p) * math.sin(t))
            g, w = al.uniform(0, math.tau), (0.34 if lejos() else 0.17)
            nrm = f.dir(math.sin(p) * math.cos(t), math.cos(p), math.sin(p) * math.sin(t))
            q = [(w * math.cos(g + k * math.pi / 2), w * math.sin(g + k * math.pi / 2)) for k in range(4)]
            c = al.uniform(0.7, 1.15)
            m.doble([f(u + x + a_ * abs(math.sin(t)) + 0.3 * b_ * math.cos(p), C[0] + v + b_, C[1] + d + a_ * math.cos(t) * 0.9) for a_, b_ in q], nrm, "hojas", (0.75 * c, 0.95 * c, 0.5 * c))
    return X(f_)


def local(u0, u1, texto, fondo, tinta=BLANCA, hoja=None, y=2.9, alto=0.8, fuente=NEGRITA):
    """Local de plaza: vitrina y su rótulo."""
    return [Pu(u0 + 0.15, u1 - 0.15, y - 0.15, hoja or abierto(3)), R(u0 + 0.05, u1 - 0.05, y, y + alto, fondo, (texto, 0.5, 0.4 * alto + 0.04, tinta, fuente, (u1 - u0) * 0.85), d=0.12)]
