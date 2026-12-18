"""Piezas de las casas de la ribera (zona 3): tabique aparente con castillos, tendederos, puestos y rejas blancas."""
from fachadas_cuestas import *

AZ, AZ_C, TURQ, VERDE, LIMA, PETR = (0.04, 0.2, 0.62), (0.2, 0.45, 0.72), (0.14, 0.52, 0.5), (0.08, 0.36, 0.2), (0.4, 0.62, 0.1), (0.14, 0.34, 0.3)
NARJ, DURAZ, ROJA_B, GUINDA, LILA, PIZ = (0.84, 0.36, 0.12), (0.84, 0.6, 0.42), (0.66, 0.05, 0.05), (0.36, 0.06, 0.07), (0.56, 0.54, 0.66), (0.1, 0.11, 0.12)
BEIGE, PARED, MORTERO, CONC = (0.7, 0.6, 0.46), (0.84, 0.83, 0.8), (0.5, 0.46, 0.42), (0.56, 0.55, 0.53)
TAB, TAB_O, AMAR = (0.47, 0.22, 0.13), (0.4, 0.19, 0.12), (0.84, 0.62, 0.14)
reja_b, reja_v, reja_n = de_reja((0.82, 0.82, 0.8)), de_reja((0.1, 0.36, 0.2)), de_reja((0.12, 0.11, 0.11))
PUERTA_V = de_tableros((0.05, 0.36, 0.16), 0.0, 5)
ABASTO = ((0.8, 0.5, 0.08), (0.3, 0.5, 0.1), (0.7, 0.14, 0.08), (0.75, 0.66, 0.2), (0.5, 0.3, 0.14))


def Tabique(L_, y0, y1, vanos, color=TAB, losas=(), castillos=(), u0=0.0, g=1.1):
    """Hiladas de tabique alrededor de los vanos, con castillos y dalas de concreto."""
    def f_(m, f, n):
        Y, h = n.piso, 0.1 * g
        if lejos():
            m.plano(lambda u, y: f(u, y, 0.01), u0, L_, Y + y1 - 0.01, Y + y1, f.dir(0, 0, 1), "concreto", color)
        else:
            al = np.random.default_rng(int(L_ * 31 + y1 * 7) + 5)
            for i in range(int((y1 - y0) / h)):
                y = y0 + h * i
                if any(a - 0.03 < y + h / 2 < a + 0.25 for a in losas):
                    continue
                cortes = sorted((a - 0.04, b + 0.04) for a, b, c, d in vanos if c - 0.04 < y + h and d + 0.04 > y)
                u, tramos = u0, []
                for a, b in [*cortes, (L_, L_)]:
                    if a > u:
                        tramos.append((u, a))
                    u = max(u, b)
                for a, b in tramos:
                    x = a - (0.16 * g if i % 2 else 0.0)
                    while x < b - 0.04:
                        p, q = max(x + 0.01, a), min(x + 0.3 * g, b)
                        if q - p > 0.05:
                            t = al.uniform(0.72, 1.18)
                            m.cara([f(p, Y + y + 0.01, 0.012), f(q, Y + y + 0.01, 0.012), f(q, Y + y + h - 0.005, 0.012), f(p, Y + y + h - 0.005, 0.012)], f.dir(0, 0, 1), "liso", [min(1, t * c) for c in color])
                        x += 0.31 * g
        for y in losas:
            caja(m, f, u0, L_, Y + y, Y + y + 0.22, 0.0, 0.05, "concreto", CONC, "uUyYD")
        for u in castillos:
            caja(m, f, u, u + 0.2, Y + y0, Y + y1, 0.0, 0.035, "concreto", CONC, "uUD")
    return X(f_)


def tabicada(nombre, L_, top, piezas, losas=(), castillos=None, color=TAB, pie=0.0, desde=0.0, **k):
    """Casa de tabique sin enjarrar. pie: alto del enjarre de abajo; desde: u donde empieza el tabique."""
    vanos = [(*q["u"], *(q["y"] if q["t"] == "ventana" else (-1.0, q["alto"]))) for q in piezas if q["t"] in ("ventana", "puerta")]
    castillos = (desde, L_ - 0.2) if castillos is None else castillos
    k = {"marco": 0, "reg": "concreto", "pretil": 0.15, **k}
    return casa(nombre, top, MORTERO, [Tabique(L_, pie - 0.2, top - 0.08, vanos, color, losas, castillos, desde), *piezas], **k)


def Tendedero(u0, u1, y=1.9, semilla=1, d=1.0):
    """Mecate con ropa tendida entre dos palos."""
    def f_(m, f, n):
        Y, al, u = n.piso, np.random.default_rng(semilla), u0 + 0.15
        for a in (u0, u1 - 0.05):
            caja(m, f, a, a + 0.05, Y - 0.2, Y + y + 0.06, d - 0.02, d + 0.03, "tablas", (0.4, 0.3, 0.22), "uUD")
        caja(m, f, u0, u1, Y + y, Y + y + 0.015, d, d + 0.015, "liso", (0.7, 0.7, 0.68), "yYD")
        while u < u1 - 0.6:
            w, h = al.uniform(0.35, 0.9), al.uniform(0.5, 1.05)
            w = min(w, u1 - 0.1 - u)
            c = [(0.75, 0.74, 0.72), (0.6, 0.1, 0.16), (0.1, 0.16, 0.4), (0.8, 0.5, 0.6), (0.1, 0.1, 0.11), (0.3, 0.5, 0.6), (0.8, 0.7, 0.3)][int(al.integers(7))]
            m.doble([f(u, Y + y - h, d + 0.06), f(u + w, Y + y - h * 0.94, d + 0.04), f(u + w, Y + y, d), f(u, Y + y, d)], f.dir(0, 0, 1), "lona", c)
            u += w + al.uniform(0.04, 0.2)
    return X(f_)


def Puesto(u0, u1, color=AZ, semilla=1, d=1.45, y=2.35):
    """Puesto de mercado: lona sobre tubos y mesa con cajas."""
    def f_(m, f, n):
        Y, al = n.piso, np.random.default_rng(semilla)
        k = 2 if lejos() else 6
        for i in range(k):
            a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
            s = lambda u: 0.1 * math.sin((u - u0) * 2.1 + semilla)
            m.doble([f(a, Y + y + s(a), d), f(b, Y + y + s(b), d), f(b, Y + y + 0.4, 0.02), f(a, Y + y + 0.4, 0.02)], f.dir(0, 1, 0.3), "lona", color)
            m.doble([f(a, Y + y + s(a) - 0.25, d + 0.01), f(b, Y + y + s(b) - 0.25, d + 0.01), f(b, Y + y + s(b), d), f(a, Y + y + s(a), d)], f.dir(0, 0, 1), "lona", [0.8 * c for c in color])
        for a in (u0 + 0.05, (u0 + u1) / 2, u1 - 0.1):
            caja(m, f, a, a + 0.04, Y - 0.2, Y + y, d - 0.08, d - 0.04, "liso", (0.6, 0.6, 0.6), "uUD")
        caja(m, f, u0 + 0.15, u1 - 0.15, Y + 0.6, Y + 0.66, 0.1, 0.95, "tablas", (0.5, 0.36, 0.22), "uUyYD")
        u = u0 + 0.2
        while u < u1 - 0.6:
            for e in (0.14, 0.54):
                c, h = ABASTO[int(al.integers(5))], al.uniform(0.12, 0.3)
                caja(m, f, u, u + 0.42, Y + 0.66, Y + 0.66 + h, e, e + 0.36, "golosinas" if al.uniform() < 0.3 else "liso", c if al.uniform() < 0.8 else BLANCA, "uUYD")
            if al.uniform() < 0.6:
                caja(m, f, u, u + 0.42, Y, Y + 0.34, 0.4, 0.8, "tablas", (0.6, 0.44, 0.26), "uUYD")
            u += 0.47
    return X(f_)


def Escalones(u0, u1, k=3, sale=0.3):
    """Gradas de un umbral alto."""
    return X(lambda m, f, n: [caja(m, f, u0, u1, n.piso - 0.5, n.piso - 0.16 * i, 0, 0.12 + sale * (i + 1), "concreto", CONC, "uUYD") for i in range(k)])


def Barras(u0, u1, y, vuelo=0.8, color=(0.82, 0.82, 0.8), alto=0.9):
    """Barandal de fierro pintado en el canto de una losa, con sus costados."""
    def f_(m, f, n):
        Y, d = n.piso + y, vuelo - 0.06
        for a in (0.06, alto):
            caja(m, f, u0, u1, Y + a, Y + a + 0.04, d, d + 0.04, "liso", color, "uUyYdD")
            for u in (u0, u1 - 0.04):
                caja(m, f, u, u + 0.04, Y + a, Y + a + 0.04, 0.0, d, "liso", color, "uUyY")
        k = max(2, round((u1 - u0) / (0.6 if lejos() else 0.15)))
        for i in range(k + 1):
            u = u0 + (u1 - u0 - 0.025) * i / k
            caja(m, f, u, u + 0.025, Y, Y + alto, d + 0.008, d + 0.032, "liso", color, "uUdD")
        for i in range(1, 5):
            for u in (u0 + 0.008, u1 - 0.033):
                caja(m, f, u, u + 0.025, Y, Y + alto, d * i / 5, d * i / 5 + 0.025, "liso", color, "uUdD")
    return X(f_)


def terraza(u0, u1, y, color=BLANCA, vuelo=0.9, barra=(0.82, 0.82, 0.8)):
    """Losa con barandal de fierro pintado."""
    return [volado(u0, u1, y - 0.2, 0.2, vuelo, color), Barras(u0 + 0.05, u1 - 0.05, y, vuelo, barra)]


def v_(a, b, y0=1.0, y1=2.2, reja=True, hoja=None, **k):
    return V(a, b, y0, y1, marco=0, hoja=hoja or oscura, reja=reja, **k)


def tubo(u, d, y1, y0=-0.2, color=(0.7, 0.7, 0.7)):
    """Tubo de fierro suelto a d metros del muro."""
    return X(lambda m, f, n: caja(m, f, u, u + 0.08, n.piso + y0, n.piso + y1, d - 0.04, d + 0.04, "liso", color, "uUdD"))


def tejado(u0, u1, y, vuelo=1.3, color=(0.62, 0.63, 0.64), postes=True):
    """Tejabán de lámina sobre tubos."""
    q = [X(lambda m, f, n: m.doble([f(u0, n.piso + y, vuelo), f(u1, n.piso + y, vuelo), f(u1, n.piso + y + 0.4, 0.0), f(u0, n.piso + y + 0.4, 0.0)], f.dir(0, 1, 0.3), "cortina", color))]
    return q + ([tubo(u, vuelo - 0.08, y) for u in (u0 + 0.05, u1 - 0.13)] if postes else [])


def Piedra(u0, u1, y1, semilla=3, color=(0.5, 0.42, 0.36)):
    """Cerca de piedra suelta."""
    def f_(m, f, n):
        al, Y = np.random.default_rng(semilla), n.piso
        y = -0.2
        while y < y1:
            u, h = u0, al.uniform(0.16, 0.28)
            while u < u1 - 0.1:
                w, t, e = min(al.uniform(0.2, 0.5), u1 - u), al.uniform(0.7, 1.25), al.uniform(0.25, 0.42)
                caja(m, f, u, u + w - 0.015, Y + y, Y + y + h * al.uniform(0.85, 1.0), 0.0, e, "concreto", [t * c for c in color], "uUYD")
                u += w
            y += h
    return X(f_)
