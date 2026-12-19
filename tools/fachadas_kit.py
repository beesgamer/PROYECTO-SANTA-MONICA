"""Piezas de fachada para las calles del Centro que solo llevan edificios (sin suelo propio).

La usan los tools/build_calle_<nombre>.py de las calles de CALLES_FACHADAS (tools/la_piedad/calles.py).
Cada edificio sale en un .glb con:
  Fachada / FachadaLejos      muros, marcos, herrería, toldos, rótulos y azotea (atlas calles_muros)
  Silleria / SilleriaLejos    muros de sillares (calles_silleria, se repite cada 5 m); solo si los hay
  Puertas, Interior           hojas aparte y cascarón vacío, para abrir y amueblar después
  Colision-colonly / PuertasColision-colonly
Coordenadas de una fachada: u = a la derecha de quien la mira, y = arriba, d = hacia la calle.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import calles_kit as C
import numpy as np
from calles_kit import BLANCO, CORNISA, Frente, K, Malla, MallaRepetida, P, caja, cartel, cortina, derrame, descarapelado, farol, hojas_puerta, lamina, lejos, letras, medidor, muro, perfil, placa, portada, toldo, ventana

NEGRO = (0.05, 0.05, 0.055)
HIERRO = (2.2, 2.2, 2.2)
VIDRIO = (1.5, 1.6, 1.7)
ALUMINIO = (0.45, 0.46, 0.47)
MADERA = (0.36, 0.2, 0.11)


def ao(p):
    k = 0.72 + 0.28 * float(C.suave(-0.1, 0.6, p[1]))
    return k * (0.82 if p[2] > 0.2 and p[1] < 4 else 1.0)


class Sillares(MallaRepetida):
    """Sillería o mampostería: conserva el tamaño real de las piedras también en la malla lejana."""

    def __init__(self, juego="silleria"):
        super().__init__(juego, ao)

    def plano(self, *a, **k):
        antes, P.LEJOS = P.LEJOS, False
        super().plano(*a, **k)
        P.LEJOS = antes


class Nula(Malla):
    """Recibe lo que en esa pasada no toca dibujar."""

    def cara(self, *a, **k):
        pass

    def plano(self, *a, **k):
        pass


class Calle:
    def __init__(self, nombre):
        self.nombre = nombre
        self.datos = json.load(open(os.path.join(K.RAIZ, "tools", "la_piedad", "datos", f"calle_{nombre}.json")))
        self.negocios = {n["nombre"]: n for n in self.datos["negocios"]}
        self.mats = None

    def edificio(self, nombre, **k):
        return Edificio(self, self.negocios[nombre], **k)

    def construir(self, recetas):
        """recetas: {nombre: función(calle)}. Con argumentos tras `--`, solo esas."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        solo = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        self.mats = C.texturas()
        for nombre, crear in recetas.items():
            if not solo or nombre in solo:
                crear(self)


class Edificio:
    """Un edificio a partir de sus huecos. `frentes`: lados de la planta que dan a la calle."""

    def __init__(self, calle, d, frentes=(0,), alto=3.3, desde=3.0, piedra="silleria"):
        self.calle, self.nombre, self.frentes, self.alto, self.desde = calle, d["nombre"], frentes, alto, desde
        self.planta, self.ancho, self.y, self.suelo = [tuple(q) for q in d["planta"]], d["ancho"], d["p"][1], d["piso"]
        # El piso queda por encima del punto más alto de la banqueta que hay bajo el local.
        self.piso = round(max(0.0, *d["piso"]) + 0.04, 3)
        self.piedra = piedra
        self.bajo = min(d["piso"]) - 0.4  # arranque de los muros, bajo el punto más hundido de la banqueta
        n = len(self.planta)
        self.f = [Frente(self.planta[i], self.planta[(i + 1) % n]) for i in range(n)]
        self.huecos, self.rampas, self.tapones, self.hojas = {}, [], [], []
        self.planta_alta = None  # planta de la azotea y del segundo piso, si vuela sobre la de abajo
        self.solidos = []  # f(m): colisión añadida (patios, escalones)
        self.sin_local = False  # sin cascarón interior (portales abiertos)

    def ras(self, lado, u):
        """Cota de la banqueta en el punto u de un lado."""
        a, b = self.suelo[lado], self.suelo[(lado + 1) % len(self.suelo)]
        return a + (b - a) * u / self.f[lado].largo

    def puerta(self, u0, u1, alto, hoja, d=-0.22, lado=0, libre=False):
        """Hueco con su hoja. hoja(m, f, h, d) dibuja lo que lo cierra. libre: se entra; la hoja solo se ve de lejos."""
        h = (u0, u1, self.piso, self.piso + alto)
        f = self.f[lado]
        self.huecos.setdefault(lado, []).append(h)
        baja = min(self.ras(lado, u0), self.ras(lado, u1)) - 0.02
        self.rampas.append((f, u0, u1, 0.45 if self.piso - baja < 0.2 else 0.75 if self.piso - baja < 0.36 else 0.95, baja, self.piso, 0.0))
        if not libre:
            self.tapones.append((f, h, d))
        self.hojas.append(lambda m: hoja(m, f, h, d) if lejos() or not libre else None)
        return h

    def umbral(self, m, lado=0):
        """Peldaños de cantera de las puertas; la colisión es una rampa."""
        for h in self.huecos.get(lado, []):
            g = min(self.ras(lado, h[0]), self.ras(lado, h[1]))
            if self.piso - g > 0.12:
                caja(m, self.f[lado], h[0] - 0.1, h[1] + 0.1, g - 0.1, g + (self.piso - g) * 0.5, 0, 0.32, color=(0.9, 0.88, 0.85), caras="uUYD")

    def exportar(self, fachada, techo, pretil=0.5):
        """fachada(m, s): m = atlas de muros, s = sillería."""
        nulo = Nula
        if os.environ.get("PUERTAS"):  # centros de las puertas, para comprobar que se entra por todas
            with open(os.environ["PUERTAS"], "a") as sal:
                sal.write("".join(json.dumps(["", self.nombre, round((h[0] + h[1]) / 2, 2), round(self.piso, 3)]) + "\n" for h in self.huecos.get(0, [])))

        def hacer():
            m = Malla(ao)
            C.cuerpo(m, self.planta_alta or self.planta, self.frentes, techo, techo - pretil, desde=self.desde)
            fachada(m, nulo())
            for i in self.frentes:
                self.umbral(m, i)
            m.apoyos = () if lejos() else (puertas(),)  # los textos pintados en una cortina se apoyan en ella
            if lejos():
                for c in self.hojas:
                    c(m)
            return m

        def sillares():
            s = Sillares(self.piedra)
            fachada(nulo(), s)
            return s

        def puertas():
            m = Malla(ao)
            for c in self.hojas:
                c(m)
            return m

        def solido():
            m = C.colision(self.planta, self.piso, self.alto, self.huecos, self.frentes, techo, (), -0.9)
            for f, u0, u1, d0, ya, yb, _ in self.rampas:
                # Rampa con faldones: quien camina junto al muro sube y baja sin toparse con un canto.
                a, b = u0 - 1.1, u1 + 1.1
                m.cara([f(u0, ya, d0), f(u1, ya, d0), f(u1, yb, 0), f(u0, yb, 0)], (0, 1, 0), "liso")
                m.cara([f(a, ya, 0), f(u0, ya, d0), f(u0, yb, 0)], (0, 1, 0), "liso")
                m.cara([f(b, ya, 0), f(u1, ya, d0), f(u1, yb, 0)], (0, 1, 0), "liso")
            for c in self.solidos:
                c(m)
            return m
        C.TERRENO = (C.terreno_de(self.planta, self.suelo), techo)
        C.exportar(self.calle.nombre, snake(self.nombre), [
            ("Fachada", hacer, True), ("Silleria", sillares, True, self.calle.mats[self.piedra]), ("Puertas", puertas, False),
            ("Interior", lambda: None if self.sin_local else C.local(self.planta, self.piso, self.alto, self.huecos, self.frentes), False),
            ("Colision-colonly", solido, False),
            ("PuertasColision-colonly", lambda: C.tapon(self.tapones), False)], self.calle.mats["muros"])
        C.TERRENO = None


def snake(s):
    return "".join(("_" if c.isupper() and i else "") + c.lower() for i, c in enumerate(s))


# ------------------------------------------------------------------ hojas de los huecos
def de_cortina(color=BLANCO, postigo=None):
    return lambda m, f, h, d: cortina(m, f, *h[:4], d, color, None if postigo is None else h[0] + postigo)


def de_tablas(color, reg="tablas"):
    def hoja(m, f, h, d):
        hojas_puerta(m, f, h, d, reg, color)
        if lejos():
            return
        c = (h[0] + h[1]) / 2
        caja(m, f, c - 0.03, c + 0.03, h[2], h[3], d, d + 0.045, "liso", [0.7 * k for k in color], "uUD")
    return hoja


def de_tableros(color=MADERA, montante=0.0, filas=3):
    """Portón de madera entablerada; `montante`: altura del tablero fijo de arriba."""
    def hoja(m, f, h, d):
        u0, u1, y0, y1 = h[:4]
        m.plano(lambda u, y: f(u, y, d), u0, u1, y0, y1, f.dir(0, 0, 1), "liso", [0.7 * k for k in color])
        if lejos():
            return
        c, arriba = (u0 + u1) / 2, y1 - montante
        for a, b in ((u0, c), (c, u1)):
            for k in range(filas):
                ya, yb = y0 + (arriba - y0) * k / filas, y0 + (arriba - y0) * (k + 1) / filas
                caja(m, f, a + 0.07, b - 0.07, ya + 0.07, yb - 0.05, d, d + 0.03, "liso", color, "uUyYD")
                caja(m, f, a + 0.16, b - 0.16, ya + 0.16, yb - 0.14, d + 0.03, d + 0.055, "liso", [1.15 * q for q in color], "uUyYD")
            if montante:
                caja(m, f, a + 0.05, b - 0.05, arriba + 0.06, y1 - 0.06, d, d + 0.04, "liso", [1.25 * q for q in color], "uUyYD")
                r = min(b - a, montante) * 0.28
                caja(m, f, (a + b) / 2 - r, (a + b) / 2 + r, arriba + montante / 2 - r * 0.8, arriba + montante / 2 + r * 0.8, d + 0.04, d + 0.07, "liso", [0.9 * q for q in color], "uUyYD")
        if montante:
            caja(m, f, u0, u1, arriba - 0.06, arriba + 0.06, d, d + 0.08, "liso", [0.8 * k for k in color], "yYD")
        caja(m, f, c - 0.035, c + 0.035, y0, arriba, d, d + 0.07, "liso", [0.6 * k for k in color], "uUD")
    return hoja


def de_vidrio(marco=ALUMINIO, cols=2, franja=None):
    """Puerta o escaparate de aluminio; `franja`: color de la banda esmerilada."""
    def hoja(m, f, h, d):
        u0, u1, y0, y1 = h[:4]
        m.cara([f(u0, y0, d), f(u1, y0, d), f(u1, y1, d), f(u0, y1, d)], f.dir(0, 0, 1), "vidrio", VIDRIO, [(0, 0), (1, 0), (1, 1), (0, 1)])
        if lejos():
            return
        for k in range(cols + 1):
            x = min(max(u0 + (u1 - u0) * k / cols, u0 + 0.03), u1 - 0.03)
            caja(m, f, x - 0.03, x + 0.03, y0, y1, d, d + 0.06, "liso", marco, "uUD")
        for y in (y0 + 0.05, y1 - 0.04, y0 + min(2.15, (y1 - y0) * 0.8)):
            caja(m, f, u0, u1, y - 0.04, y + 0.04, d, d + 0.055, "liso", marco, "yYD")
        if franja:
            m.plano(lambda u, y: f(u, y, d + 0.008), u0 + 0.03, u1 - 0.03, y0 + 0.95, y0 + 1.35, f.dir(0, 0, 1), "liso", franja)
    return hoja


# ------------------------------------------------------------------ herrería y cantera
def de_reja(marco=(0.06, 0.06, 0.065)):
    """Portón de herrería con cristal oscuro detrás."""
    def hoja(m, f, h, d):
        de_vidrio(marco, 2)(m, f, h, d)
        reja(m, f, h, d + 0.08)
    return hoja


def reja(m, f, h, d=0.04, paso=0.125, panza=0.0):
    """Reja de ventana con remates y travesaños."""
    u0, u1, y0, y1 = h[:4]
    if lejos():
        return
    for u in np.linspace(u0 + 0.05, u1 - 0.05, max(3, round((u1 - u0) / paso))):
        caja(m, f, u - 0.011, u + 0.011, y0, y1, d, d + 0.022, "hierro", HIERRO, "uUD")
    for y in (y0 + 0.06, y0 + (y1 - y0) * 0.36, y0 + (y1 - y0) * 0.7, y1 - 0.06):
        caja(m, f, u0, u1, y - 0.016, y + 0.016, d - 0.006, d + 0.028, "hierro", HIERRO, "yYD")


def balcon(m, f, u0, u1, y, vuelo=0.55, alto=0.95, color=BLANCO):
    """Losa de cantera con moldura y ménsulas, y barandal de hierro. y = piso del balcón."""
    caja(m, f, u0, u1, y - 0.1, y, 0, vuelo, color=color, caras="uUYDy")
    if lejos():
        for u in np.arange(u0 + 0.05, u1, 0.3):
            caja(m, f, u - 0.03, u + 0.03, y, y + alto, vuelo - 0.08, vuelo - 0.05, "hierro", caras="D")
        caja(m, f, u0, u1, y + alto - 0.05, y + alto, vuelo - 0.08, vuelo - 0.03, "hierro", caras="YD")
        return
    perfil(m, f, u0 + 0.06, u1 - 0.06, [(0, y - 0.34), (0.14, y - 0.3), (0.2, y - 0.2), (vuelo - 0.08, y - 0.14), (vuelo - 0.06, y - 0.1)], color=[0.94 * c for c in color])
    for u in (u0 + 0.22, u1 - 0.22):
        caja(m, f, u - 0.08, u + 0.08, y - 0.5, y - 0.12, 0, vuelo * 0.6, color=color, caras="uUyD")
    b = vuelo - 0.06
    for yy, g in ((y + 0.08, 0.014), (y + alto * 0.78, 0.012), (y + alto, 0.024)):
        caja(m, f, u0 + 0.03, u1 - 0.03, yy - g, yy + g, b - g, b + g, "hierro", HIERRO, "yYDd")
        for u in (u0 + 0.03, u1 - 0.03):
            caja(m, f, u - g, u + g, yy - g, yy + g, 0, b, "hierro", HIERRO, "uUyY")
    cuantas = max(4, round((u1 - u0) / 0.115))
    for i, u in enumerate(np.linspace(u0 + 0.03, u1 - 0.03, cuantas)):
        caja(m, f, u - 0.01, u + 0.01, y, y + alto, b - 0.01, b + 0.01, "hierro", HIERRO, "uUDd")
        if i % 2 and i < cuantas - 1:  # roleo a media altura
            caja(m, f, u - 0.045, u + 0.045, y + alto * 0.4, y + alto * 0.4 + 0.09, b - 0.006, b + 0.006, "hierro", HIERRO, "uUyYDd")
    for u in (u0 + 0.03, u1 - 0.03):
        for k in np.linspace(0.06, b - 0.1, max(2, round(vuelo / 0.14))):
            caja(m, f, u - 0.01, u + 0.01, y, y + alto, k - 0.01, k + 0.01, "hierro", HIERRO, "uUD")


def pilastra(m, f, u, ancho, y0, y1, sale=0.1, color=BLANCO, basa=0.45, cabeza=0.32):
    a, b = u - ancho / 2, u + ancho / 2
    caja(m, f, a, b, y0, y1, 0, sale, color=color, caras="uUYD")
    if lejos():
        return
    if basa:
        caja(m, f, a - 0.05, b + 0.05, y0, y0 + basa, 0, sale + 0.05, color=[0.94 * c for c in color], caras="uUYD")
    if cabeza:
        for k, (dy, g) in enumerate(((cabeza, 0.03), (cabeza * 0.62, 0.06), (cabeza * 0.28, 0.09))):
            caja(m, f, a - g, b + g, y1 - dy, y1 - dy + cabeza * 0.3, 0, sale + g, color=[(0.95 + 0.04 * k) * c for c in color], caras="uUyYD")


def media_columna(m, f, u, y0, y1, r=0.13, color=BLANCO):
    x, _, z = f(u, 0, r * 0.75)
    P.columna(m, x, y0, z, y1 - y0, r, 10, color, simple=True)


def jambas(m, f, h, g=0.2, sale=0.08, color=BLANCO, clave=True, umbral=True):
    """Marco liso de cantera con clave, para balcones y ventanas altas."""
    u0, u1, y0, y1 = h[:4]
    for a, b in ((u0 - g, u0), (u1, u1 + g)):
        caja(m, f, a, b, y0, y1, 0, sale, color=color, caras="uUD")
    caja(m, f, u0 - g, u1 + g, y1, y1 + g * 1.3, 0, sale, color=color, caras="uUyYD")
    if lejos():
        return
    perfil(m, f, u0 - g - 0.07, u1 + g + 0.07, [(0, y1 + g * 1.3), (sale + 0.03, y1 + g * 1.3 + 0.04), (sale + 0.09, y1 + g * 1.3 + 0.12), (0, y1 + g * 1.3 + 0.16)], color=color)
    if clave:
        c = (u0 + u1) / 2
        caja(m, f, c - 0.12, c + 0.12, y1 - 0.06, y1 + g * 1.3 + 0.1, 0, sale + 0.05, color=[1.05 * k for k in color], caras="uUyYD")


def arco(m, f, h, reg, color=BLANCO, flecha=None, marco=0.26, sale=0.07, c_marco=BLANCO, muro_=None, fondo=0.3, n=12):
    """Convierte un hueco recto en arco: enjutas en `muro_` (o m), intradós y archivolta de dovelas."""
    u0, u1, y0, y1 = h[:4]
    muro_ = muro_ or m
    r, c, seg = (u1 - u0) / 2, (u0 + u1) / 2, 6 if lejos() else n
    ry = r if flecha is None else flecha
    q = [(c - r * math.cos(math.pi * i / seg), y1 - ry + ry * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    mu = K.METROS.get(reg, (C.SUELO_M, C.SUELO_M))
    for a, b in zip(q, q[1:]):
        uv = [((x % mu[0]) / mu[0] if reg != "silleria" else x / mu[0] - math.floor(u0 / mu[0]), y / mu[1]) for x, y in (a, b, (b[0], y1), (a[0], y1))]
        if reg != "silleria":
            uv = [(min(0.99, (x - u0) / mu[0]), min(0.99, (y - y1 + ry) / mu[1])) for x, y in (a, b, (b[0], y1), (a[0], y1))]
        muro_.cara([f(*a, 0), f(*b, 0), f(b[0], y1, 0), f(a[0], y1, 0)], f.dir(0, 0, 1), reg, color, uv)
        m.cara([f(*a, 0), f(*b, 0), f(*b, -fondo), f(*a, -fondo)], f.dir(c - (a[0] + b[0]) / 2, -1, 0), "cantera", [0.75 * k for k in c_marco])
    if not marco:
        return
    fuera = [(c + (x - c) * (1 + marco / r), y1 - ry + (y - y1 + ry) * (1 + marco / ry)) for x, y in q]
    for i in range(seg):
        tono = [k * (1.0 if lejos() or i % 2 else 0.9) for k in c_marco]
        m.cara([f(*q[i], sale), f(*q[i + 1], sale), f(*fuera[i + 1], sale), f(*fuera[i], sale)], f.dir(0, 0, 1), "cantera", tono)
        if not lejos():
            x, y = (fuera[i][0] + fuera[i + 1][0]) / 2 - c, (fuera[i][1] + fuera[i + 1][1]) / 2 - y1 + ry
            m.cara([f(*fuera[i], 0), f(*fuera[i + 1], 0), f(*fuera[i + 1], sale), f(*fuera[i], sale)], f.dir(x, y, 0), "cantera", c_marco)
            m.cara([f(*q[i], 0), f(*q[i + 1], 0), f(*q[i + 1], sale), f(*q[i], sale)], f.dir(-x, -y, 0), "cantera", [0.75 * k for k in c_marco])
    for a, b in ((u0 - marco, u0), (u1, u1 + marco)):
        caja(m, f, a, b, y0 if y0 > 1 else min(y0, 0) - 0.3, y1 - ry, 0, sale, color=c_marco, caras="uUD")


def cornisa(m, f, u0, u1, y, k=1.0, color=(0.92, 0.88, 0.84), dentellon=False):
    """Remate de cantera; y = borde superior."""
    perfil(m, f, u0, u1, [(d * k, y - 0.4 * k + a * k) for d, a in CORNISA], color=color)
    if dentellon and not lejos():
        for u in np.arange(u0 + 0.08, u1 - 0.1, 0.24):
            caja(m, f, u, u + 0.12, y - 0.52 * k, y - 0.36 * k, 0, 0.09 * k, color=color, caras="uUyD")


def faja(m, f, u0, u1, y0, y1, sale=0.06, color=BLANCO, reg="cantera"):
    caja(m, f, u0, u1, y0, y1, 0, sale, reg, color, "uUyYD")


def gargolas(m, f, us, y, largo=0.7, color=(0.85, 0.8, 0.76)):
    """Canales de piedra que desaguan la azotea."""
    for u in us:
        caja(m, f, u - 0.08, u + 0.08, y - 0.08, y + 0.06, 0, largo, color=color, caras="uUyYD")


def balaustres(m, f, u0, u1, y, color=(0.95, 0.85, 0.78), cada=4.0, d=-0.2):
    a, b = f(u0, 0, d), f(u1, 0, d)
    P.balaustrada(m, [(a[0], a[2]), (b[0], b[2])], y, color=color, cada=cada, azotea=True, paso=0.34)


def vano_porfiriano(m, q, x, piso2, cant, cal):
    """Puerta alta con arco, clave y balcón de la casona del banco; x = eje, piso2 = cota de la planta alta."""
    h = (x - 0.6, x + 0.6, piso2 + 0.1, piso2 + 2.75)
    derrame(m, q, h, 0.28, "estuco", cal)
    m.cara([q(h[0], h[2], -0.28), q(h[1], h[2], -0.28), q(h[1], h[3], -0.28), q(h[0], h[3], -0.28)], q.dir(0, 0, 1), "vidrio", (1.6, 1.9, 2.1), [(0, 0), (1, 0), (1, 1), (0, 1)])
    if not lejos():
        for u in (h[0] + 0.06, x, h[1] - 0.06):
            caja(m, q, u - 0.06, u + 0.06, h[2], h[3], -0.28, -0.21, "liso", (0.17, 0.07, 0.05), "uUD")
        for y in (h[2] + 0.35, h[3] - 0.62, h[3] - 0.05):
            caja(m, q, h[0], h[1], y - 0.05, y + 0.05, -0.28, -0.2, "liso", (0.17, 0.07, 0.05), "yYD")
        m.plano(lambda u, y: q(u, y, -0.25), h[0], h[1], h[2], h[2] + 0.32, q.dir(0, 0, 1), "liso", (0.17, 0.07, 0.05))
    arco(m, q, h, "estuco", cal, 0.22, 0.24, 0.1, cant, n=8)
    if not lejos():
        caja(m, q, x - 0.13, x + 0.13, h[3] - 0.08, h[3] + 0.42, 0, 0.17, color=cant, caras="uUyYD")
    balcon(m, q, x - 1.1, x + 1.1, piso2 + 0.1, 0.5, color=cant)


def ventana_rejada(m, s, f, h, cant, sube=4.5, flecha=0.32):
    """Ventana de arco rebajado en un muro de sillares: reja, persiana y dovelas en abanico hasta la cota `sube`."""
    arco(m, f, h, "silleria", flecha=flecha, marco=0, muro_=s, c_marco=cant)
    m.plano(lambda u, y: f(u, y, -0.22), h[0], h[1], h[2], h[3], f.dir(0, 0, 1), "persiana", (0.55, 0.75, 0.72))
    for a, e in ((h[0], 1), (h[1], -1)):
        m.plano(lambda w, y: f(a, y, -w), 0, 0.22, h[2], h[3] - flecha, f.dir(e, 0, 0), "cantera", (0.8, 0.74, 0.68))
    m.plano(lambda u, w: f(u, h[2], -w), h[0], h[1], 0, 0.22, f.dir(0, 1, 0), "cantera", cant)
    reja(m, f, (h[0] - 0.04, h[1] + 0.04, h[2] - 0.05, h[3] - 0.02), 0.05)
    if not lejos():
        x = (h[0] + h[1]) / 2
        for t, w in ((0, 0.16), (-0.75, 0.1), (0.75, 0.1), (-1.25, 0.1), (1.25, 0.1)):
            caja(m, f, x + t - w, x + t + w, h[3] - (0.1 if not t else 0.02), sube - abs(t) * 0.35, 0, 0.05 if t else 0.09, color=cant, caras="uUyYD")
    faja(m, f, h[0] - 0.2, h[1] + 0.2, h[2] - 0.16, h[2] - 0.04, 0.1, cant)


def copete(m, f, h, g=0.2, sale=0.12, color=BLANCO):
    """Guardapolvo con lóbulo central de las casas de un piso."""
    x, y = (h[0] + h[1]) / 2, h[3] + g * 1.3
    for a, b in ((h[0] - g - 0.1, x - 0.24), (x + 0.24, h[1] + g + 0.1)):
        perfil(m, f, a, b, [(0, y), (sale, y + 0.05), (sale + 0.07, y + 0.13), (0, y + 0.18)], color=color)
    n = 4 if lejos() else 9
    for i in range(n):
        p, q = [(x - 0.26 * math.cos(math.pi * k / n), y + 0.06 + 0.26 * math.sin(math.pi * k / n)) for k in (i, i + 1)]
        m.cara([f(x, y, sale), f(*p, sale), f(*q, sale)], f.dir(0, 0, 1), "cantera", color)
        m.cara([f(*p, 0), f(*q, 0), f(*q, sale + 0.05), f(*p, sale + 0.05)], f.dir((p[0] + q[0]) / 2 - x, (p[1] + q[1]) / 2 - y, 0), "cantera", color)


def grafiti(m, f, trazos, color=(0.05, 0.05, 0.05), g=0.016):
    """Rayones de aerosol: polilíneas (u, y) pegadas al muro."""
    if lejos():
        return
    for t in trazos:
        for (a, b), (c, e) in zip(t, t[1:]):
            L = math.hypot(c - a, e - b) or 1
            x, y = -(e - b) / L * g, (c - a) / L * g
            m.cara([f(a - x, b - y, 0.004), f(c - x, e - y, 0.004), f(c + x, e + y, 0.004), f(a + x, b + y, 0.004)], f.dir(0, 0, 1), "liso", color, [(0.3, 0.3)] * 4)


# ------------------------------------------------------------------ rótulos y lámina
def tejadillo(m, f, u0, u1, y, vuelo=0.4, color=(0.3, 0.09, 0.06)):
    """Visera de lámina sobre el claro."""
    m.cara([f(u0, y, 0), f(u1, y, 0), f(u1, y - 0.1, vuelo), f(u0, y - 0.1, vuelo)], f.dir(0, 1, 0.2), "cortina", color, [(0, 0), (0, 1), (0.2, 1), (0.2, 0)])
    m.cara([f(u0, y - 0.02, 0), f(u1, y - 0.02, 0), f(u1, y - 0.12, vuelo), f(u0, y - 0.12, vuelo)], f.dir(0, -1, -0.2), "liso", [0.5 * k for k in color])


def mufa(m, f, u, y0, y1):
    """Bajada eléctrica con su mufa."""
    if not lejos():
        P.tubo(m, [f(u, y0, 0.04), f(u, y1, 0.04), f(u, y1 + 0.12, 0.16), f(u, y1 + 0.04, 0.22)], 0.022, 5, "aluminio", (0.8, 0.8, 0.8))


def tinaco(m, f, u, d, y, color=NEGRO):
    """Tinaco de azotea."""
    P.torno(m, [(0.5, 0), (0.55, 0.1), (0.55, 0.85), (0.42, 1.05), (0.2, 1.12), (0.2, 1.2), (0, 1.22)], 12, "liso", color, c=f(u, y, d))


# ------------------------------------------------------------------ calle
def mobiliario(calle):
    """Guarnición amarilla (losa teñida) y señales de no estacionarse. Sin luces."""
    d = calle.datos
    o = d["origen"]

    def guarnicion():
        m = MallaRepetida("losa")
        for t in d["guarnicion"]:
            pts = [(p[0] - o[0], p[1] - o[1] + 0.014, p[2] - o[2]) for p in t]
            c = np.mean(pts, 0)
            k = 0.82 + 0.18 * math.sin(c[0] * 2.3) * math.sin(c[2] * 1.7)
            m.cara(pts, (0, 1, 0), "losa", (0.78 * k, 0.5 * k, 0.1), [(p[0] / 5 - math.floor(c[0] / 5), p[2] / 5 - math.floor(c[2] / 5)) for p in pts])
        return m

    def sitio(s):
        a, p = s["yaw"], s["p"]
        return lambda u, y, w=0.0: (p[0] - o[0] - u * math.cos(a) - w * math.sin(a), p[1] - o[1] + y, p[2] - o[2] + u * math.sin(a) - w * math.cos(a))

    def senales():
        m = Malla()
        for s in d["senales"]:
            q = sitio(s)
            P.tubo(m, [q(0, -0.1), q(0, 2.6)], 0.03, 6, "aluminio", (1.0, 0.62, 0.08))
            a = s["yaw"]
            fuera = (-math.sin(a), 0, -math.cos(a))
            for k, reg, color, w in ((0.24, "liso", (0.95, 0.95, 0.95), 0.036), (0.17, "liso", (0.65, 0.03, 0.03), 0.04), (0.125, "liso", (0.95, 0.95, 0.95), 0.044)):
                n = 4 if k == 0.24 else 16
                g = math.pi / 4 if n == 4 else 0
                r = k * (1.35 if n == 4 else 1)
                m.cara([q(r * math.cos(2 * math.pi * i / n + g), 2.3 + r * math.sin(2 * math.pi * i / n + g), w) for i in range(n)], fuera, reg, color, [(0.3, 0.3)] * n)
                if n == 4:
                    m.cara([q(r * math.cos(2 * math.pi * i / n + g), 2.3 + r * math.sin(2 * math.pi * i / n + g), w - 0.008) for i in range(n)], [-x for x in fuera], "aluminio", BLANCO, [(0.3, 0.3)] * n)
            if not lejos():
                for u0, u1, y0, y1 in ((-0.05, -0.02, 2.22, 2.38), (-0.02, 0.05, 2.22, 2.25), (-0.02, 0.04, 2.285, 2.315), (-0.02, 0.05, 2.35, 2.38)):
                    m.cara([q(u0, y0, 0.048), q(u1, y0, 0.048), q(u1, y1, 0.048), q(u0, y1, 0.048)], fuera, "liso", NEGRO, [(0.3, 0.3)] * 4)
        return m

    def luz():
        """Postes de madera con brazo de luminaria y cables de uno a otro. Solo malla: no alumbran."""
        m = Malla()
        puntas = []
        for i, s in enumerate(d.get("postes", [])):
            q = sitio(s)
            P.tubo(m, [q(0, -0.2), q(0, 8.2)], [0.13, 0.085], 8, "corteza", (0.75, 0.72, 0.66))
            P.tubo(m, [q(0, 0.0), q(0, 2.2)], [0.135, 0.125], 8, "liso", (0.09, 0.2, 0.12))
            if not lejos():
                for y in (7.3, 7.9):
                    P.tubo(m, [q(-0.75, y), q(0.75, y)], 0.045, 4, "corteza")
                    for u in (-0.68, -0.25, 0.25, 0.68):
                        P.torno(m, [(0.03, 0), (0.05, 0.05), (0.02, 0.13)], 5, "liso", (0.35, 0.16, 0.1), c=q(u, y + 0.04))
            if i % 2:
                P.tubo(m, [q(0, 6.2), q(0, 6.7, 0.7), q(0, 6.85, 1.7)], 0.03, 5, "aluminio")
                a, b = q(0, 6.84, 1.65), q(0, 6.9, 2.25)
                P.tubo(m, [a, b], [0.07, 0.1], 6, "aluminio", tapas=True)
            puntas.append(([q(0, y) for y in (7.45, 7.98, 5.9)], s["yaw"], s["p"]))
        if not lejos():
            for (A, ya, pa), (B, yb, pb) in zip(puntas, puntas[1:]):
                # Solo entre postes vecinos de la misma acera: si no, el cable cruzaba manzanas,
                # letreros y toldos hasta el poste de otra calle.
                if abs(math.remainder(ya - yb, math.tau)) > 0.12 or math.dist(pa, pb) > 45.0:
                    continue
                for k, (a, b) in enumerate(zip(A, B)):
                    a, b = np.array(a), np.array(b)
                    baja = (0.45, 0.35, 0.6)[k]
                    P.tubo(m, [tuple(a + (b - a) * t - np.array([0, baja * 4 * t * (1 - t), 0])) for t in np.linspace(0, 1, 9)], 0.014 if k < 2 else 0.03, 3, "liso", NEGRO)
        return m

    def redondo(x, z, r):
        """Octágono: el jugador resbala por él; en la esquina de una caja se quedaba parado."""
        return [[x + r * math.cos(math.pi * (2 * i + 1) / 8), z + r * math.sin(math.pi * (2 * i + 1) / 8)] for i in range(8)]

    def postes():
        m = Malla()
        for s in d.get("postes", []):
            x, y, z = sitio(s)(0, 0)
            P.prisma(m, redondo(x, z, 0.13), y - 0.2, y + 5)
        for s in d["senales"]:
            q = sitio(s)
            x, y, z = q(0, 0)
            P.prisma(m, redondo(x, z, 0.035), y - 0.2, y + 2.6)
        return m
    C.exportar(calle.nombre, "mobiliario", [("Guarnicion", guarnicion, False, calle.mats["losa"]), ("Senales", senales, True), ("Postes", luz, True), ("Colision-colonly", postes, False)], calle.mats["muros"])
