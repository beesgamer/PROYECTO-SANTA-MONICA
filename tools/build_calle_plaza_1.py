"""Calle plaza_1: Melchor Ocampo, del portal sur a la fuente, frente al costado del Santuario.

Uso: /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_plaza_1.py [-- negocio_fragola ...]

Lee tools/la_piedad/datos/calle_plaza_1.json (lo escribe preparar_mapa.py) y deja en
assets/models/streets/plaza_1/ un .glb por negocio, el suelo, la fuente y el mobiliario. Cada negocio trae:
  Fachada / FachadaLejos   muros, marcos, toldo, rótulo y azotea (con y sin detalle)
  Puertas                  hojas y cortinas cerradas, aparte para poder abrirlas
  Interior                 cascarón vacío (piso, muros y cielo) para modelarlo después
  Colision-colonly / PuertasColision-colonly
Referencias: refs/plaza_1. Sin luces: el farol es solo malla.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calles_kit as C
import bpy
import numpy as np
from calles_kit import BLANCO, CORNISA, Frente, K, Malla, P, caja, cortina, derrame, descarapelado, farol, hojas_puerta, lamina, lejos, letras, medidor, muro, perfil, portada, prenda, toldo, ventana

CALLE = "plaza_1"
D = json.load(open(os.path.join(K.RAIZ, "tools", "la_piedad", "datos", "calle_plaza_1.json")))
NEG = {n["nombre"]: n for n in D["negocios"]}
CAL = (0.97, 0.96, 0.94)
ROSA = (0.82, 0.54, 0.42)  # cantera laminada del edificio alto
MURO_ALTO = (0.78, 0.54, 0.43)
GRIS = (0.36, 0.37, 0.4)
MORADO = (0.25, 0.11, 0.29)
SALMON = (0.9, 0.5, 0.36)
CREMA = (0.93, 0.85, 0.66)
TURQUESA = (0.1, 0.55, 0.47)
NEGRO = (0.06, 0.06, 0.065)
TECHO_ALTO, LOSA_ALTA = 26.6, 20.35  # cotas del mapa: azotea y primer entrepiso del edificio de la esquina


def ao(p):
    """Suciedad y sombra junto al suelo; penumbra en los fondos de los huecos."""
    x, y, z = p
    k = 0.7 + 0.3 * float(C.suave(-0.1, 0.55, y))
    return k * (0.82 if z > 0.2 and y < 4 else 1.0)


MACHON = (-0.3, 0.24, -0.5, 0.32, 8.5)  # u0, u1, d0, d1 y altura en la ochava de la esquina


class Negocio:
    """Reúne las cinco piezas de un local a partir de sus huecos."""

    def __init__(self, nombre, frentes=(0,), alto=3.3, sube_piso=0.04):
        d = NEG[nombre]
        self.nombre, self.planta, self.ancho, self.sube, self.y = nombre, [tuple(q) for q in d["planta"]], d["ancho"], d["sube"], d["p"][1]
        self.frentes, self.alto = frentes, alto
        self.muro_desde = 3.0  # altura a la que empiezan los costados que tapa el vecino
        self.retiro = 0.0  # metros que se retrasa el local para dejar un vestíbulo con peldaños
        self.piso = round(self.sube + sube_piso, 3)
        n = len(self.planta)
        self.f = [Frente(self.planta[i], self.planta[(i + 1) % n]) for i in range(n)]
        self.huecos, self.rampas, self.tapones, self.cerrar = {}, [], [], []

    def calle(self, u):
        return self.sube * u / self.ancho

    def hueco(self, u0, u1, alto, lado=0, base=0.0):
        h = (u0, u1, self.piso + base, self.piso + base + alto)
        self.huecos.setdefault(lado, []).append(h)
        return h

    def rampa(self, h, largo=0.45, lado=0, d=0.0):
        """Salva con una rampa lisa lo que en la malla son peldaños."""
        g = min(self.calle(h[0]), self.calle(h[1])) - 0.02 if lado == 0 else self.calle(self.ancho) - 0.02
        self.rampas.append((self.f[lado], h[0], h[1], largo, g, self.piso, d))

    def cierra(self, h, d, crear, lado=0):
        self.tapones.append((self.f[lado], h, d))
        self.cerrar.append(crear)

    def exportar(self, fachada, techo, material):
        w = self.ancho
        local = [(0.0, self.retiro), (w, self.retiro)] + self.planta[2:] if self.retiro else self.planta

        def colision():
            m = C.colision(local, self.piso, self.alto, self.huecos, self.frentes, techo, self.rampas)
            if self.retiro:  # machones del vestíbulo y lo que hay encima
                h, arriba = self.huecos[0][0], self.piso + self.alto
                for a, b in ((0, h[0]), (h[1], w)):
                    caja(m, self.f[0], a, b, -0.6, arriba, -self.retiro, 0, "liso", caras="uUDd")
                caja(m, self.f[0], 0, w, h[3], techo, -self.retiro, 0, "liso", caras="uUyYD")
            if self.nombre == "Esquina":
                caja(m, self.f[4], MACHON[0], MACHON[1], -0.6, MACHON[4], MACHON[2], MACHON[3], "liso", caras="uUYD")
            return m

        def hacer():
            m = Malla(ao)
            C.cuerpo(m, self.planta, self.frentes, techo, techo - 0.55, desde=self.muro_desde, color=MURO_ALTO if techo > 9 else (0.8, 0.77, 0.72))
            fachada(m)
            if lejos():  # de lejos las puertas van en la misma malla
                for c in self.cerrar:
                    c(m)
                for lado, hs in self.huecos.items():
                    for h in hs:
                        caja(m, self.f[lado], h[0], h[1], h[2], h[3], -0.35, -0.3, "liso", (0.07, 0.065, 0.06), "D")
            return m

        def puertas():
            m = Malla(ao)
            for c in self.cerrar:
                c(m)
            return m
        C.exportar(CALLE, "negocio_" + snake(self.nombre), [
            ("Fachada", hacer, True), ("Puertas", puertas, False),
            ("Interior", lambda: C.local(local, self.piso, self.alto, self.huecos, self.frentes), False),
            ("Colision-colonly", colision, False),
            ("PuertasColision-colonly", lambda: C.tapon(self.tapones), False)], material)


def snake(s):
    return "".join(("_" if c.isupper() and i and not s[i - 1].isupper() else "") + c.lower() for i, c in enumerate(s))


def remate(m, f, u0, u1, y, color=(0.85, 0.8, 0.72)):
    perfil(m, f, u0, u1, [(d * 0.8, y - 0.3 + k * 0.8) for d, k in CORNISA], color=color)


def umbral(m, n, h, lado=0, sale=0.0, color=BLANCO, fondo=0.3, reg="estuco", tinte=CAL):
    derrame(m, n.f[lado], h, fondo, reg, tinte, "cantera", color)


# ==================================================================== negocios
def esquina(mat):
    n = Negocio("Esquina", (0, 4))
    n.alto = 3.3
    g = n.f[4]  # ochava hacia la plaza
    top = 8.3
    rojo = (0.36, 0.09, 0.085)
    h = n.hueco(2.3, 3.9, 2.75, 4)
    n.cierra(h, -0.22, lambda m: hojas_puerta(m, g, h, -0.22, "tablas", (0.35, 0.2, 0.13)), 4)
    n.rampas.append((g, h[0], h[1], 0.4, -0.12, n.piso, 0.0))

    def fachada(m):
        f = n.f[0]
        franjas = [(-0.4, 4.2, rojo)]
        va, vb = (0.65, 1.75, 5.0, 7.0), (2.4, 3.8, 5.0, 7.0)
        muro(m, f, 0, 2.4, -0.4, top, [va], franjas, CREMA)
        muro(m, g, 0, g.largo, -0.4, top, [h, vb], franjas, CREMA)
        umbral(m, n, h, 4, tinte=rojo)
        portada(m, g, h, 0.25, 0.09, 0.4)
        for k, v in ((f, va), (g, vb)):
            ventana(m, k, v, 0.22, 2, 0.72, color=CREMA)
            portada(m, k, v, 0.16, 0.06, 0.2, False) if not lejos() else None
            caja(m, k, v[0] - 0.3, v[1] + 0.3, 4.82, 4.98, 0, 0.4, "cantera", caras="uUyYD")
            if not lejos():
                C.caja(m, k, v[0] - 0.28, v[1] + 0.28, 5.84, 5.88, 0.34, 0.38, "hierro", caras="uUyYDd")
                for u in np.arange(v[0] - 0.26, v[1] + 0.3, 0.125):
                    caja(m, k, u - 0.009, u + 0.009, 4.98, 5.84, 0.35, 0.37, "hierro", caras="uUD")
        descarapelado(m, f, [(0.5, 1.0, 0.3), (1.4, 0.5, 0.36), (2.1, 1.5, 0.16), (1.0, 2.0, 0.12), (1.9, 2.5, 0.2), (0.35, 2.9, 0.22), (1.5, 1.35, 0.1)], 1, "estuco", (0.95, 0.94, 0.92))
        descarapelado(m, g, [(0.7, 0.6, 0.35), (1.5, 1.7, 0.2), (4.6, 0.9, 0.3), (5.3, 2.2, 0.22), (5.6, 0.4, 0.3)], 2, "estuco", (0.95, 0.94, 0.92))
        # Machón de cantera: cierra la junta con el extremo del portal.
        for y0, y1, e in ((-0.5, 0.55, 0.04), (0.55, MACHON[4] - 0.22, 0.0), (MACHON[4] - 0.22, MACHON[4], 0.07)):
            caja(m, g, MACHON[0] - e, MACHON[1] + e, y0, y1, MACHON[2], MACHON[3] + e, "cantera", (0.95, 0.92, 0.9), "uUYD")
        for k in (f, g):
            perfil(m, k, 0, k.largo, [(d * 0.5, 4.12 + y * 0.5) for d, y in CORNISA])
            remate(m, k, 0, k.largo, top)
    n.exportar(fachada, top, mat)


def fonda(mat):
    n = Negocio("Fonda")
    f, top = n.f[0], 6.8
    pu, ve = n.hueco(2.0, 3.25, 2.8), n.hueco(4.15, 5.75, 1.85, base=0.95)
    n.rampa(pu)

    def fachada(m):
        base = [(1.02, 1.17, MORADO), (1.3, 1.45, SALMON)]
        muro(m, f, 0, 6.6, -0.4, top, [pu, ve], base + [(4.25, top, CREMA)], CAL)
        for h in (pu, ve):
            umbral(m, n, h)
            portada(m, f, h, 0.26, 0.08, 0.36) if h is pu else None
        for a, b, c, e in ((ve[0] - 0.2, ve[0], ve[2] - 0.1, ve[3]), (ve[1], ve[1] + 0.2, ve[2] - 0.1, ve[3]), (ve[0] - 0.2, ve[1] + 0.2, ve[3], ve[3] + 0.25)):
            caja(m, f, a, b, c, e, 0, 0.08)
        caja(m, f, ve[0] - 0.3, ve[1] + 0.3, ve[2] - 0.12, ve[2], 0, 0.28)  # barra de cantera
        toldo(m, f, 1.75, 3.65, 2.98, 0.75, 1.25, (0.66, 0.63, 0.53), 0.35, franja=(0.6, 0.57, 0.47))
        toldo(m, f, 3.75, 6.2, 2.8, 0.75, 1.2, (0.7, 0.67, 0.57), 0.35, franja=(0.63, 0.6, 0.5))
        # Mural desvaído del piso alto.
        lamina(m, f, 0.5, 2.9, 4.45, 6.25, 0.006, "estuco", (0.62, 0.86, 0.84))
        if not lejos():
            for k in range(3):
                P.tubo(m, [f(1.7 + (0.55 - 0.15 * k) * math.cos(a), 5.35 + (0.8 - 0.2 * k) * math.sin(a), 0.01) for a in np.linspace(0, 2 * math.pi, 15)], 0.012, 3, "liso", (0.4, 0.62, 0.68))
            P.tubo(m, [f(0.95 + 0.17 * math.cos(a), 3.15 + 0.17 * math.sin(a), 0.05) for a in np.linspace(0, 4 * math.pi, 25)], 0.013, 4, "liso", (0.55, 0.55, 0.52))
            for h in (pu,):  # hoja abierta contra el derrame
                caja(m, f, h[0] + 0.02, h[0] + 0.07, h[2], h[3] - 0.05, -0.95, -0.12, "tablas", (0.62, 0.6, 0.54), "uUYD")
            caja(m, f, ve[0], ve[1], ve[3] - 0.22, ve[3], -0.26, -0.06, "aluminio", (0.8, 0.8, 0.78), "yD")
        for a, b, c in ((3.55, 4.0, 5.1), (5.0, 5.95, 5.1)):
            ventana(m, f, (a, b, c, c + 1.1), 0.2, 1 if b - a < 0.6 else 2, color=CREMA)
        descarapelado(m, f, [(0.2, 2.2, 0.16), (0.4, 0.4, 0.28), (1.4, 2.5, 0.1), (3.75, 0.5, 0.2), (6.3, 1.9, 0.18), (6.2, 0.4, 0.3)], 3)
        medidor(m, f, 1.25, 1.75)
        remate(m, f, 0, 6.6, top, (0.86, 0.76, 0.56))
    n.exportar(fachada, top, mat)


def muro_encalado(mat):
    n = Negocio("MuroEncalado")
    f, top = n.f[0], 5.9

    def fachada(m):
        muro(m, f, 0, 3.2, -0.4, top, color=(0.93, 0.94, 0.95), desfase=(1.7, 0.6))
        tinta = (0.05, 0.11, 0.32)  # rótulo viejo, azul añil comido por el sol
        letras(m, f, "SERVICIO", 1.6, 3.5, 0.34, 0.004, tinta, ancho=2.4)
        letras(m, f, "URGENTE", 1.6, 2.95, 0.34, 0.004, tinta, ancho=2.4)
        letras(m, f, "24 HORAS", 1.6, 2.4, 0.34, 0.004, tinta, ancho=2.4)
        descarapelado(m, f, [(0.4, 0.4, 0.34), (1.5, 0.3, 0.3), (2.7, 0.75, 0.36), (2.2, 1.5, 0.13), (0.7, 4.6, 0.25), (2.6, 5.0, 0.2)], 4)
        medidor(m, f, 0.28, 1.65)  # a un lado: su tubo cruzaba el rótulo
        remate(m, f, 0, 3.2, top, (0.8, 0.78, 0.74))
    n.exportar(fachada, top, mat)


def colonizarte(mat):
    n = Negocio("Colonizarte", sube_piso=0.32)
    f, top = n.f[0], 5.8
    amarillo, verde = (0.9, 0.6, 0.2), (0.33, 0.6, 0.33)
    h = n.hueco(2.95, 4.35, 2.65)
    n.rampa(h, 0.66)

    def fachada(m):
        franjas = [(-0.4, 1.42, verde), (1.42, 1.5, (0.1, 0.1, 0.08)), (1.72, 1.8, (0.62, 0.16, 0.1)), (1.8, 1.92, (0.1, 0.1, 0.08))]
        muro(m, f, 0, 5.2, -0.4, top, [h], franjas, amarillo)
        umbral(m, n, h, tinte=amarillo)
        portada(m, f, h, 0.24, 0.09, 0.55)
        # Vitrina de madera verde con sus carteles.
        a, b, c, e = 0.35, 2.05, 0.95, 2.95
        te = (0.07, 0.4, 0.38)
        for q in ((a, a + 0.1, c, e), (b - 0.1, b, c, e), (a, b, c, c + 0.1), (a, b, e - 0.1, e)):
            caja(m, f, *q, 0, 0.17, "tablas", te, "uUyYD")
        for q in ((a + 0.1, a + 0.14, c + 0.1, e - 0.1), (b - 0.14, b - 0.1, c + 0.1, e - 0.1), (a + 0.14, b - 0.14, c + 0.1, c + 0.14), (a + 0.14, b - 0.14, e - 0.14, e - 0.1)):
            caja(m, f, *q, 0, 0.14, "tablas", (0.55, 0.35, 0.14), "uUyYD")
        m.cara([f(a + 0.1, c + 0.1, 0.03), f(b - 0.1, c + 0.1, 0.03), f(b - 0.1, e - 0.1, 0.03), f(a + 0.1, e - 0.1, 0.03)], f.dir(0, 0, 1), "vidrio", (1.5, 1.4, 1.2), [(0, 0), (1, 0), (1, 1), (0, 1)])
        if not lejos():
            for x0, x1, y0, y1, r, t in ((0.55, 1.0, 1.15, 1.75, "cartel_a", (0.5, 0.5, 0.5)), (1.05, 1.4, 1.2, 1.7, "cartel_b", (0.8, 0.8, 0.9)), (1.45, 1.85, 1.15, 1.75, "cartel_a", (0.9, 0.75, 0.6)), (0.55, 1.15, 1.85, 2.25, "cartel_b", BLANCO), (1.2, 1.85, 1.85, 2.75, "cartel_a", (0.75, 0.6, 0.5))):
                m.cara([f(x0, y0, 0.04), f(x1, y0, 0.04), f(x1, y1, 0.04), f(x0, y1, 0.04)], f.dir(0, 0, 1), r, t, [(0, 0), (1, 0), (1, 1), (0, 1)])
            m.cara([f(1.05, 3.2, 0.012), f(2.0, 3.2, 0.012), f(2.0, 4.6, 0.012), f(1.05, 4.6, 0.012)], f.dir(0, 0, 1), "cartel_a", (0.95, 0.95, 0.95), [(0, 0), (1, 0), (1, 1), (0, 1)])
        # Cajón de lona con el nombre.
        y0, y1 = h[3] - 0.3, h[3] + 0.38
        caja(m, f, 2.6, 4.7, y0, y1, 0, 0.72, "lona", (0.86, 0.83, 0.75), "uUyYD")
        letras(m, f, "COLONIZARTE", 3.65, (y0 + y1) / 2 + 0.06, 0.24, 0.725, NEGRO, "Herculanum.ttf", 1.75)
        if not lejos():
            for u in np.linspace(2.75, 4.55, 7):
                for y in (y0 + 0.07, y1 - 0.07):
                    for s in (-1, 1):
                        m.cara([f(u + s * 0.015, y, 0.724), f(u + s * 0.1, y + 0.035, 0.724), f(u + s * 0.06, y, 0.724), f(u + s * 0.1, y - 0.035, 0.724)], f.dir(0, 0, 1), "liso", NEGRO, [(0.3, 0.3)] * 4)
            caja(m, f, 3.1, 4.2, y0 + 0.16, y0 + 0.175, 0.72, 0.724, "liso", NEGRO, "D")
        lamina(m, f, 2.95, 4.35, 4.42, 5.02, 0.06, "liso", (0.93, 0.92, 0.86), (0.06, 0.06, 0.06))
        letras(m, f, "Colonizarte", 3.65, 4.72, 0.2, 0.065, NEGRO, "Herculanum.ttf", 1.15)
        farol(m, f, 2.35, 4.65)
        C.escalones(m, f, 2.6, 4.7, 0, 0.66, n.calle(2.6), n.calle(4.7), n.piso, 2, "estuco", verde, "mosaico", (1.2, 1.2, 1.2))
        if not lejos():  # mercancía colgada en las jambas y el dintel
            al = random.Random(3)
            for i, (u, y, t, fa) in enumerate(((2.68, 2.95, 0, False), (2.72, 2.25, 1, True), (2.75, 1.75, 0, True), (3.05, 2.9, 6, False), (3.3, 3.0, 5, False), (4.0, 3.0, 4, False), (4.2, 2.95, 3, False), (4.42, 2.7, 2, False), (4.5, 2.0, 2, True), (4.55, 1.45, 0, True), (2.82, 1.35, 1, False))):
                prenda(m, f, u, y, 0.14 + 0.05 * (i % 3), 0.8, t, fa)
            for k in range(5):
                P.tubo(m, [f(3.62 + 0.03 * k, 3.05, 0.3), f(3.62 + 0.03 * k, 2.55 - 0.04 * (k % 3), 0.3)], 0.01, 4, "aluminio", (1.3, 1.3, 1.3))
            caja(m, f, 3.15, 4.15, n.piso, n.piso + 0.012, -0.5, -0.02, "textil", (1, 0.7, 0.7), "Y")
        medidor(m, f, 2.42, 1.75)
        descarapelado(m, f, [(0.3, 0.3, 0.2), (1.5, 0.25, 0.22), (5.0, 3.6, 0.14), (0.4, 4.9, 0.2)], 5)
        remate(m, f, 0, 5.2, top)
    n.exportar(fachada, top, mat)


def fragola(mat):
    n = Negocio("Fragola")
    f, top = n.f[0], 6.2
    p1, p2, p3 = n.hueco(0.75, 2.05, 2.85), n.hueco(2.95, 4.95, 2.85), n.hueco(8.05, 9.15, 2.85)
    negro = (0.16, 0.16, 0.17)
    n.cierra(p1, -0.26, lambda m: hojas_puerta(m, f, p1, -0.26, "tablas", (0.6, 0.58, 0.55)))
    n.cierra(p2, -0.2, lambda m: cortina(m, f, p2[0], p2[1], p2[2], p2[3], -0.2, negro))

    def de_vidrio(m):
        m.cara([f(p3[0], p3[2], -0.24), f(p3[1], p3[2], -0.24), f(p3[1], p3[3], -0.24), f(p3[0], p3[3], -0.24)], f.dir(0, 0, 1), "vidrio", BLANCO, [(0, 0), (1, 0), (1, 1), (0, 1)])
        if not lejos():
            for a, b, c, e in ((p3[0], p3[0] + 0.06, p3[2], p3[3]), (p3[0] + 0.72, p3[1], p3[2], p3[3]), (p3[0], p3[1], p3[2], p3[2] + 0.12), (p3[0], p3[1], p3[2] + 1.5, p3[2] + 1.56)):
                caja(m, f, a, b, c, e, -0.24, -0.18, "liso", (0.85, 0.85, 0.84) if b < p3[1] else negro, "uUyYD")
    n.cierra(p3, -0.24, de_vidrio)
    for h in (p1, p2, p3):
        n.rampa(h)

    def fachada(m):
        blanco = (0.97, 0.94, 0.93)
        muro(m, f, 0, 10.2, -0.4, top, [p1, p2, p3], [(-0.4, 1.1, GRIS)], blanco)
        for h in (p1, p2, p3):
            umbral(m, n, h, tinte=blanco)
            portada(m, f, h, 0.28, 0.1, 0.5)
            g0 = min(n.calle(h[0]), n.calle(h[1]))
            if n.piso - g0 > 0.1:
                caja(m, f, h[0] - 0.12, h[1] + 0.12, g0 - 0.1, g0 + (n.piso - g0) * 0.5, 0, 0.34, color=(0.9, 0.9, 0.9), caras="uUYD")
        # Vitrina apaisada con el nombre y su lámpara redonda.
        a, b, c, e = 5.75, 7.6, 1.55, 2.2
        lamina(m, f, a, b, c, e, 0.02, "lona", (0.82, 0.86, 0.84), (0.8, 0.78, 0.74), 0.04)
        letras(m, f, "F", a + 0.24, (c + e) / 2, 0.36, 0.028, (0.1, 0.1, 0.11), "/System/Library/Fonts/Supplemental/Copperplate.ttc", 0.22)
        letras(m, f, "RAGOLA", a + 1.1, (c + e) / 2 - 0.03, 0.26, 0.028, (0.1, 0.1, 0.11), "/System/Library/Fonts/Supplemental/Copperplate.ttc", 1.25)
        letras(m, f, "FRAGOLA", 2.95, 4.95, 0.62, 0.02, (0.16, 0.16, 0.18), "/System/Library/Fonts/Supplemental/Copperplate.ttc", 4.4)
        letras(m, f, "The Candy Zone", 8.5, 4.55, 0.42, 0.006, (0.42, 0.08, 0.12), "/System/Library/Fonts/Supplemental/Chalkboard.ttc", 2.5)
        if not lejos():
            letras(m, f, "15", a - 0.22, 1.42, 0.1, 0.006, (0.2, 0.2, 0.2))
            q = [(a - 0.22 + 0.13 * math.cos(t), 1.82 + 0.13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
            for i in range(12):
                x, y = q[i], q[(i + 1) % 12]
                m.cara([f(*x, 0), f(*y, 0), f(*y, 0.09), f(*x, 0.09)], f.dir(x[0] - a + 0.22, x[1] - 1.82, 0), "aluminio", (1.3, 1.3, 1.3))
            m.cara([f(*x, 0.08) for x in q], f.dir(0, 0, 1), "vidrio", (0.8, 0.8, 0.7), [(0.5 + (x - a + 0.22) * 3, 0.5 + (y - 1.82) * 3) for x, y in q])
        descarapelado(m, f, [(5.35, 1.0, 0.14), (9.8, 2.2, 0.12), (9.9, 1.5, 0.1), (7.7, 0.45, 0.2), (0.25, 3.8, 0.12)], 6)
        remate(m, f, 0, 10.2, top, (0.78, 0.74, 0.68))
        if not lejos():
            P.tubo(m, [f(0.12, -0.2, 0.05), f(0.12, 5.8, 0.05)], 0.04, 6, "aluminio", (0.9, 0.9, 0.9))
    n.exportar(fachada, top, mat)


def el_regalo(mat):
    n = Negocio("ElRegalo", sube_piso=0.1)
    f, top = n.f[0], 6.4
    h = n.hueco(1.65, 3.05, 2.85)
    n.rampa(h)

    def fachada(m):
        cal = (0.94, 0.95, 0.95)
        muro(m, f, 0, 3.6, -0.4, top, [h], [(-0.4, 2.05, TURQUESA)], cal, desfase=(2.2, 1.3))
        umbral(m, n, h, tinte=TURQUESA)
        portada(m, f, h, 0.28, 0.1, 0.5)
        if not lejos():  # las dos hojas de tablones, abiertas hacia dentro
            for a, b in ((h[0] + 0.01, h[0] + 0.07), (h[1] - 0.07, h[1] - 0.01)):
                for y0, y1, c in ((h[2], 2.45, (0.1, 0.62, 0.54)), (2.45, h[3] - 0.04, (0.85, 0.85, 0.8))):
                    caja(m, f, a, b, y0, y1, -0.95, -0.12, "tablas", c, "uUYD")
        lamina(m, f, 0.42, 1.12, 2.2, 3.75, 0.02, "cartel_b", (0.85, 0.85, 0.8), (0.5, 0.11, 0.07))
        lamina(m, f, 0.75, 1.0, 1.55, 1.95, 0.01, "cartel_b", (1, 0.8, 0.7))
        letras(m, f, "EL REGALO", 1.85, 4.75, 0.55, 0.006, (0.1, 0.22, 0.42), "DIN Condensed Bold.ttf", 2.7)
        letras(m, f, "29", 1.2, 4.0, 0.14, 0.006, (0.12, 0.2, 0.35))
        descarapelado(m, f, [(0.3, 0.4, 0.3), (0.9, 0.9, 0.16), (1.2, 0.3, 0.2), (0.25, 2.0, 0.18), (3.4, 2.6, 0.16), (0.8, 5.5, 0.24), (3.0, 5.6, 0.2)], 7)
        medidor(m, f, 1.28, 1.85)
        remate(m, f, 0, 3.6, top, (0.75, 0.7, 0.64))
    n.exportar(fachada, top, mat)


def toldo_verde(mat):
    n = Negocio("ToldoVerde")
    f, top = n.f[0], 7.0
    p1, p2 = n.hueco(0.95, 2.15, 2.4), n.hueco(3.3, 4.2, 2.35)
    n.cierra(p1, -0.1, lambda m: hojas_puerta(m, f, p1, -0.1, "puerta_metal", (1.15, 1.15, 1.15)))
    n.cierra(p2, -0.24, lambda m: hojas_puerta(m, f, p2, -0.24, "tablas", (0.3, 0.2, 0.15)))
    n.rampa(p1)
    n.rampa(p2)

    def fachada(m):
        cal = (0.9, 0.91, 0.94)
        muro(m, f, 0, 4.8, -0.4, top, [p1, p2], [(-0.4, 1.15, (0.8, 0.8, 0.82))], cal, desfase=(0.4, 2.1))
        if not lejos():
            lamina(m, f, 2.5, 3.02, -0.2, 1.3, 0.004, "estuco", (0.5, 0.5, 0.5))
        umbral(m, n, p1, tinte=cal)
        umbral(m, n, p2, tinte=cal)
        portada(m, f, p2, 0.26, 0.09, 0.3)
        caja(m, f, 0.85, 2.25, p1[3], p1[3] + 0.2, 0, 0.05, "concreto", (1.2, 1.2, 1.2), "uUyYD")
        verde = (0.16, 0.52, 0.12)
        toldo(m, f, 0.12, 3.05, 2.72, 1.0, 1.3, verde, 0.26, curvo=True, franja=(0.2, 0.6, 0.15))
        if not lejos():  # rastro de un emblema ovalado
            for r0, r1, c in ((0.62, 0.5, (0.17, 0.29, 0.5)),):
                for i in range(24):
                    a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
                    if i % 7 != 5:
                        m.cara([f(1.7 + k * math.cos(t) * 0.8, 5.35 + k * math.sin(t) * 1.1, 0.005) for k, t in ((r0, a), (r0, b), (r1, b), (r1, a))], f.dir(0, 0, 1), "liso", c, [(0.3, 0.3)] * 4)
            P.tubo(m, [f(3.95, 6.9, 0.05), f(3.95, 3.2, 0.05)], 0.03, 5, "hierro", (4, 3, 2.4))
        for k in (0, 1):
            ventana(m, f, (3.1 + 0.85 * k, 3.6 + 0.85 * k, 5.2, 6.1), 0.15, 1, color=cal)
        medidor(m, f, 2.6, 1.8)
        descarapelado(m, f, [(0.35, 0.5, 0.34), (0.5, 1.6, 0.2), (2.7, 0.4, 0.3), (4.6, 2.3, 0.2), (2.9, 4.5, 0.36), (0.6, 4.9, 0.3), (3.9, 4.6, 0.22), (2.3, 6.3, 0.28), (2.75, 2.2, 0.12)], 8)
        remate(m, f, 0, 4.8, top, (0.72, 0.68, 0.62))
    n.exportar(fachada, top, mat)


def pisos_altos(m, n, f, modulos, u0=0.0, u1=None):
    """Edificio de los setenta: entrepisos y columnas de concreto, cantera laminada, balcones de barrotes azules."""
    u1 = f.largo if u1 is None else u1
    y0, top = LOSA_ALTA - n.y, TECHO_ALTO - n.y
    paso = (top - y0 - 0.4) / 2
    huecos = []
    for piso in range(2):
        y = y0 + piso * paso
        for a, b, tipo in modulos:
            huecos.append((a, b, y + (0.3 if tipo == "balcon" else 1.0), y + paso - 0.42, tipo))
    muro(m, f, u0, u1, y0, top, [h[:4] for h in huecos], [(y0, y0 + 0.3, (0.8, 0.74, 0.68)), (y0 + paso - 0.1, y0 + paso + 0.3, (0.8, 0.74, 0.68)), (top - 0.45, top, (0.8, 0.74, 0.68))], ROSA)
    for k in range(3):
        y = y0 + k * paso if k < 2 else top - 0.42
        caja(m, f, u0, u1, y, y + 0.28, 0, 0.2 if k == 0 else 0.1, "concreto", (1.1, 1.02, 0.95), "uUyYD")
    for a, b, c, e, tipo in huecos:
        if tipo == "balcon":
            derrame(m, f, (a, b, c, e), 1.1, "concreto", (1.05, 1.05, 1.05), "concreto")
            m.cara([f(a, c, -1.1), f(b, c, -1.1), f(b, e, -1.1), f(a, e, -1.1)], f.dir(0, 0, 1), "estuco", (0.62, 0.62, 0.64))
            m.cara([f(a + 0.25, c, -1.08), f(b - 0.4, c, -1.08), f(b - 0.4, e - 0.25, -1.08), f(a + 0.25, e - 0.25, -1.08)], f.dir(0, 0, 1), "vidrio", (1.2, 1.4, 1.6), [(0, 0), (1, 0), (1, 1), (0, 1)])
            azul = (0.2, 0.34, 0.55)
            if lejos():
                m.cara([f(a, c, -0.04), f(b, c, -0.04), f(b, c + 0.95, -0.04), f(a, c + 0.95, -0.04)], f.dir(0, 0, 1), "liso", [0.6 * k for k in azul])
                continue
            for y in (c + 0.08, c + 0.95):
                caja(m, f, a, b, y, y + 0.05, -0.08, -0.03, "liso", azul, "yYDd")
            for u in np.arange(a + 0.08, b, 0.125):
                caja(m, f, u - 0.014, u + 0.014, c + 0.13, c + 0.95, -0.07, -0.042, "liso", azul, "uUDd")
            caja(m, f, a - 0.14, a, c - 0.3, e + 0.2, 0, 0.16, "concreto", (1.05, 1, 0.95), "uUD")
        else:
            ventana(m, f, (a, b, c, e), 0.22, 2 if b - a < 2 else 3, 0.22, (1.3, 1.9, 2.6), (0.22, 0.15, 0.11), "estuco", ROSA)
            caja(m, f, a - 0.12, b + 0.12, c - 0.1, c, 0, 0.12, "concreto", (1.15, 1, 0.9), "uUyYD")


def cables(m, f, u0, u1, y, semilla):
    """Mazo de cables sujeto a la fachada."""
    if lejos():
        return
    al = random.Random(semilla)
    for k in range(3):
        n = max(2, round((u1 - u0) / 0.9))
        P.tubo(m, [f(u0 + (u1 - u0) * i / n, y + 0.04 * k - (0.05 if i % 2 else 0) + al.uniform(-0.02, 0.02), 0.22 + 0.02 * k) for i in range(n + 1)], 0.011, 3, "hierro", (0.7, 0.7, 0.7))


def paleteria(mat):
    n = Negocio("Paleteria", sube_piso=0.3)
    n.muro_desde = -0.4  # su costado sur queda a la vista en el quiebro de la calle
    n.retiro = 1.0
    f, L = n.f[0], n.ancho
    h = n.hueco(0.35, 5.35, 2.75)
    n.rampas.append((f, h[0], h[1], 0.0, n.calle(h[0]) - 0.02, n.piso, -0.95))
    blanco = (1.0, 0.99, 0.96)
    n.cierra(h, -0.98, lambda m: cortina(m, f, h[0], h[1], n.piso, h[3], -0.98, blanco, 2.1))
    y0 = LOSA_ALTA - n.y

    def fachada(m):
        abajo = (h[0], h[1], -0.3, h[3])
        muro(m, f, 0, L, -0.4, y0, [abajo], [(-0.4, 0.5, (0.8, 0.8, 0.78))], blanco)
        derrame(m, f, abajo, 0.98, "estuco", blanco, "concreto")
        C.escalones(m, f, h[0], h[1], -0.95, 0.0, n.calle(h[0]), n.calle(h[1]), n.piso, 3, "concreto", (0.95, 0.95, 0.95))
        caja(m, f, 0.1, 5.75, h[3] + 0.02, y0 - 0.1, 0, 0.55, "estuco", blanco, "uUyYD")
        letras(m, f, "Paletería", 2.35, (h[3] + y0) / 2, 0.52, 0.556, (0.42, 0.05, 0.22), "Arial Rounded Bold.ttf", 2.9)
        # Emblema redondo de fruta.
        r, cx, cy = 0.36, 4.75, (h[3] + y0) / 2
        for k, (q, c) in enumerate(((r, (0.3, 0.16, 0.42)), (r * 0.88, (0.92, 0.92, 0.86)), (r * 0.5, (0.35, 0.55, 0.16)), (r * 0.22, (0.85, 0.55, 0.1)))):
            pts = [f(cx + q * math.cos(a), cy + q * 1.05 * math.sin(a), 0.556 + 0.004 * k) for a in np.linspace(0, 2 * math.pi, 9 if lejos() else 21)[:-1]]
            m.cara(pts, f.dir(0, 0, 1), "liso", c, [(0.3, 0.3)] * len(pts))
        lila = (0.4, 0.17, 0.42)
        caja(m, f, L - 0.24, L, -0.3, y0 - 0.02, 0, 0.06, "estuco", lila, "uUD")
        medidor(m, f, 5.62, 1.85)
        medidor(m, f, 5.86, 1.85)
        pisos_altos(m, n, f, [(0.5, 2.9, "ventana"), (3.5, 5.9, "balcon")])
        cables(m, f, 0.1, L, y0 + 0.32, 1)
        remate(m, f, 0, L, TECHO_ALTO - n.y, (0.9, 0.82, 0.75))
    n.exportar(fachada, TECHO_ALTO - n.y, mat)


def cortina_(mat):
    n = Negocio("Cortina", sube_piso=0.3)
    n.retiro = 1.0
    f, L = n.f[0], n.ancho
    h = n.hueco(0.2, 3.1, 2.65)
    n.rampas.append((f, h[0], h[1], 0.0, n.calle(h[0]) - 0.02, n.piso, -0.95))
    blanco = (1.0, 0.99, 0.96)
    n.cierra(h, -0.98, lambda m: cortina(m, f, h[0], h[1], n.piso, h[3], -0.98, blanco, 1.7))
    y0 = LOSA_ALTA - n.y

    def fachada(m):
        abajo = (h[0], h[1], -0.3, h[3])
        muro(m, f, 0, L, -0.4, y0, [abajo], (), blanco)
        derrame(m, f, abajo, 0.98, "estuco", blanco, "concreto")
        C.escalones(m, f, h[0], h[1], -0.95, 0.0, n.calle(h[0]), n.calle(h[1]), n.piso, 3, "concreto", (0.95, 0.95, 0.95))
        caja(m, f, 0.05, 3.2, h[3] + 0.02, h[3] + 0.5, 0, 0.5, "estuco", blanco, "uUyYD")
        caja(m, f, L - 0.28, L, -0.3, y0 - 0.02, 0, 0.06, "estuco", (0.4, 0.17, 0.42), "uUD")
        pisos_altos(m, n, f, [(0.5, 3.0, "balcon")])
        cables(m, f, 0.05, L, y0 + 0.32, 2)
        remate(m, f, 0, L, TECHO_ALTO - n.y, (0.9, 0.82, 0.75))
    n.exportar(fachada, TECHO_ALTO - n.y, mat)


def arco_muro(m, f, h, n=12, color=CREMA):
    """Enjutas, intradós morado y filete naranja: convierte un hueco recto en arco rebajado."""
    u0, u1, y0, y1 = h
    r, c, seg = (u1 - u0) / 2, (u0 + u1) / 2, 5 if lejos() else n
    ry = min(r, 0.85)
    arco = [(c - r * math.cos(math.pi * i / seg), y1 - ry + ry * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    for a, b in zip(arco, arco[1:]):
        m.cara([f(*a, 0), f(*b, 0), f(b[0], y1, 0), f(a[0], y1, 0)], f.dir(0, 0, 1), "estuco", color, [((x - u0) / 4, (y - y0) / 4) for x, y in (a, b, (b[0], y1), (a[0], y1))])
        m.cara([f(*a, 0), f(*b, 0), f(*b, -0.3), f(*a, -0.3)], f.dir(c - (a[0] + b[0]) / 2, -1, 0), "estuco", MORADO)
    if lejos():
        return
    for esc, g, col in ((1.0, 0.1, MORADO), (1.0 + 0.1 / r, 0.05, SALMON)):
        e2 = esc + g / r
        P1 = [(c + (x - c) * esc, (y1 - ry) + (y - y1 + ry) * (1 + (esc - 1) * r / ry)) for x, y in arco]
        P2 = [(c + (x - c) * e2, (y1 - ry) + (y - y1 + ry) * (1 + (e2 - 1) * r / ry)) for x, y in arco]
        for i in range(seg):
            m.cara([f(*q, 0.006) for q in (P1[i], P1[i + 1], P2[i + 1], P2[i])], f.dir(0, 0, 1), "liso", col, [(0.3, 0.3)] * 4)
        for a, b in ((P1[0], P2[0]), (P1[-1], P2[-1])):
            m.cara([f(a[0], y0, 0.006), f(b[0], y0, 0.006), f(b[0], b[1], 0.006), f(a[0], a[1], 0.006)], f.dir(0, 0, 1), "liso", col, [(0.3, 0.3)] * 4)


def chiclera(m, f, u, d, y, color):
    """Máquina de chicles sobre su pie."""
    if lejos():
        return
    P.tubo(m, [f(u, y, d), f(u, y + 0.62, d)], 0.035, 5, "hierro")
    caja(m, f, u - 0.16, u + 0.16, y, y + 0.03, d - 0.16, d + 0.16, "hierro", caras="uUYD")
    caja(m, f, u - 0.14, u + 0.14, y + 0.62, y + 0.84, d - 0.14, d + 0.14, "liso", color, "uUyYDd")
    caja(m, f, u - 0.12, u + 0.12, y + 0.84, y + 1.1, d - 0.12, d + 0.12, "golosinas", (1.2, 1.2, 1.2), "uUDd")
    caja(m, f, u - 0.14, u + 0.14, y + 1.1, y + 1.16, d - 0.14, d + 0.14, "liso", color, "uUyYDd")


def dulceria(mat):
    n = Negocio("Dulceria", sube_piso=0.2)
    f, L = n.f[0], n.ancho
    pu, ve = n.hueco(0.3, 1.7, 2.6), n.hueco(2.3, 4.45, 1.95, base=0.85)
    n.rampa(pu)
    y0 = LOSA_ALTA - n.y

    def fachada(m):
        franjas = [(-0.4, 1.05, MORADO), (1.2, 1.36, MORADO), (1.44, 1.58, SALMON)]
        muro(m, f, 0, L, -0.4, y0, [pu, ve], franjas, CREMA)
        umbral(m, n, pu, tinte=MORADO)
        derrame(m, f, ve, 0.3, "estuco", MORADO, "mosaico")
        arco_muro(m, f, ve)
        for a, b, c, e in ((pu[0] - 0.12, pu[0], pu[2], pu[3] + 0.12), (pu[1], pu[1] + 0.12, pu[2], pu[3] + 0.12), (pu[0], pu[1], pu[3], pu[3] + 0.12)):
            caja(m, f, a, b, c, e, 0, 0.05, "estuco", MORADO, "uUyYD")
        # Mostrador con paneles naranja y anaquel de golosinas a la vista.
        if not lejos():
            caja(m, f, ve[0] + 0.02, ve[1] - 0.02, ve[2] - 0.8, ve[2] + 0.03, -0.75, -0.31, "estuco", (0.2, 0.5, 0.16), "YdD")
            m.cara([f(ve[0], ve[2] + 0.1, -0.72), f(ve[1], ve[2] + 0.1, -0.72), f(ve[1], ve[3] - 0.3, -0.72), f(ve[0], ve[3] - 0.3, -0.72)], f.dir(0, 0, 1), "golosinas", (0.95, 0.95, 0.95), [(0, 0), (1, 0), (1, 0.8), (0, 0.8)])
            caja(m, f, ve[0], ve[1], ve[3] - 0.3, ve[3] - 0.26, -0.75, -0.35, "liso", (0.55, 0.14, 0.2), "uUyYDd")
            for k in range(3):
                a = ve[0] + 0.12 + 0.66 * k
                lamina(m, f, a, a + 0.58, 0.42, 0.95, 0.012, "golosinas", (1.0, 0.62, 0.35), SALMON, 0.03)
            chiclera(m, f, 2.02, 0.27, n.calle(2.0), (0.62, 0.08, 0.06))
            chiclera(m, f, 4.62, 0.27, n.calle(4.6), (0.8, 0.6, 0.08))
        caja(m, f, L - 0.22, L, -0.3, y0 - 0.02, 0, 0.07, "estuco", MORADO, "uUD")
        caja(m, f, 0.1, L - 0.25, 3.62, 4.0, 0.01, 0.06, "liso", (0.92, 0.88, 0.8), "uUyYD")
        letras(m, f, "DULCERÍA", 2.3, 3.81, 0.24, 0.066, (0.45, 0.08, 0.3), "Arial Rounded Bold.ttf", 1.9)
        toldo(m, f, 0.15, 4.6, 2.88, 0.62, 1.0, (0.62, 0.1, 0.08), 0.2, franja=(0.85, 0.82, 0.74))
        pisos_altos(m, n, f, [(0.5, 2.1, "ventana"), (2.7, 4.4, "balcon")])
        cables(m, f, 0.05, L, y0 + 0.32, 3)
        remate(m, f, 0, L, TECHO_ALTO - n.y, (0.9, 0.82, 0.75))
    n.exportar(fachada, TECHO_ALTO - n.y, mat)


def ofy(mat):
    n = Negocio("OFY", (0, 1, 2), sube_piso=0.14)
    a, b, c = n.f[:3]
    ha, hb, hc = n.hueco(0.45, a.largo - 0.45, 2.75), n.hueco(0.45, b.largo - 0.45, 2.75, 1), n.hueco(0.45, 2.6, 2.75, 2)
    n.rampa(ha, 0.4)
    n.rampa(hb, 0.4, 1)
    n.rampa(hc, 0.4, 2)
    y0 = LOSA_ALTA - n.y
    negra = (1.0, 1.0, 1.0)

    def fachada(m):
        for f, h in ((a, ha), (b, hb), (c, hc)):
            muro(m, f, 0, f.largo, -0.4, 3.35, [h], (), negra, "loseta_negra")
            muro(m, f, 0, f.largo, 3.35, y0, color=(0.82, 0.78, 0.7))
            derrame(m, f, h, 0.3, "loseta_negra", negra, "mosaico")
            caja(m, f, h[0] - 0.2, h[1] + 0.2, -0.4, n.piso - 0.004, 0, 0.34, "concreto", (0.9, 0.88, 0.85), "uUYD")
        # El toldo da la vuelta a la esquina: las puntas se prolongan hasta su inglete.
        lona, orilla, vuelo = (0.33, 0.35, 0.3), (0.5, 0.56, 0.48), 1.45
        ingl = [vuelo * math.tan(math.acos(float(np.clip(p.t @ q.t, -1, 1))) / 2) for p, q in ((a, b), (b, c))]
        tiras = ((a, 0.1, a.largo, 0.0, ingl[0]), (b, 0.0, b.largo, ingl[0], ingl[1]), (c, 0.0, 3.0, ingl[1], 0.0))
        for f, u0, u1, e0, e1 in tiras:
            k = 1 if lejos() else 4
            for i in range(k):
                s, t = i / k, (i + 1) / k
                arr = [f(u0 + (u1 - u0) * s, 3.95, 0.02), f(u0 + (u1 - u0) * t, 3.95, 0.02)]
                w0, w1 = u0 - e0, u1 + e1
                aba = [f(w0 + (w1 - w0) * s, 2.9, vuelo), f(w0 + (w1 - w0) * t, 2.9, vuelo)]
                baj = [f(w0 + (w1 - w0) * s, 2.66, vuelo + 0.005), f(w0 + (w1 - w0) * t, 2.66, vuelo + 0.005)]
                for q, col, hh in (([arr[0], arr[1], aba[1], aba[0]], lona, (0, 1.4, 1.0)), ([aba[0], aba[1], baj[1], baj[0]], orilla, (0, 0, 1))):
                    uv = [(0, 1), (1, 1), (1, 0.3), (0, 0.3)]
                    m.doble(q, f.dir(*hh), "lona", col, uv, enves=[0.55 * x for x in col])
            if not lejos():
                for u in (u0 + 0.35, (u0 + u1) / 2, u1 - 0.35):
                    P.tubo(m, [f(u, 2.2, 0.03), f(u, 2.86, vuelo - 0.05)], 0.018, 4, "hierro", (2, 2, 2))
        for f, u, s in ((a, 0.1, -1), (c, 3.0, 1)):
            m.doble([f(u, 3.95, 0.02), f(u, 2.9, vuelo), f(u, 2.66, vuelo), f(u, 2.8, 0.02)], f.dir(s, 0, 0), "lona", [0.8 * x for x in lona])
        # Rótulos colgados bajo la lona.
        for f, u in ((a, 2.55), (b, b.largo / 2)):
            caja(m, f, u - 0.85, u + 0.85, 2.96, 3.42, 0.0, 0.14, "liso", (0.93, 0.93, 0.9), "uUyYD")
            letras(m, f, "OFY", u, 3.19, 0.32, 0.145, NEGRO, "Arial Black.ttf", 1.15, siempre=True)
            if not lejos():
                for y in (2.99, 3.37):
                    caja(m, f, u - 0.8, u + 0.8, y, y + 0.022, 0.14, 0.146, "liso", NEGRO, "D")
        if not lejos():  # tapete, rejillas y ropa en exhibición
            caja(m, a, 1.6, 3.1, n.piso, n.piso + 0.012, -1.15, -0.1, "liso", (0.05, 0.05, 0.055), "YD")
            for u0, f in ((0.5, a), (3.3, a), (0.6, b), (3.2, b)):
                for x in np.arange(u0, u0 + 1.01, 0.2):
                    caja(m, f, x - 0.006, x + 0.006, n.piso + 0.15, n.piso + 2.1, -0.36, -0.35, "hierro", caras="uUDd")
                for y in np.arange(n.piso + 0.15, n.piso + 2.11, 0.28):
                    caja(m, f, u0, u0 + 1.0, y - 0.006, y + 0.006, -0.36, -0.35, "hierro", caras="yYDd")
                for k, (u, y, t, fa) in enumerate(((0.28, 2.0, 2, False), (0.75, 1.95, 7, False), (0.3, 1.2, 4, False), (0.74, 1.15, 5, True))):
                    prenda(m, f, u0 + u, n.piso + y, -0.28, 0.85, (t + int(u0 * 3)) % 8, fa)
        for f, mods in ((a, [(0.6, 2.3, "ventana"), (2.9, 4.6, "ventana")]), (b, [(0.6, 2.3, "ventana"), (2.8, 4.5, "ventana")]), (c, [(0.7, 3.2, "ventana")])):
            pisos_altos(m, n, f, mods)
            cables(m, f, 0.0, f.largo, y0 + 0.32, 4)
            remate(m, f, 0, f.largo, TECHO_ALTO - n.y, (0.9, 0.82, 0.75))
        lamina(m, a, 4.0, 4.8, y0 + 0.4, y0 + 0.68, 0.03, "liso", (0.9, 0.9, 0.86))
        letras(m, a, "CALLE MELCHOR OCAMPO", 4.4, y0 + 0.54, 0.07, 0.036, (0.08, 0.12, 0.25), ancho=0.68)
    n.exportar(fachada, TECHO_ALTO - n.y, mat)


# ==================================================================== suelo, fuente y mobiliario
ORIGEN = D["negocios"][0]["p"]
G = D["fuente"]["yaw"]


def suelo(mats):
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    F = D["fuente"]
    # La cubierta de la plataforma lleva el mismo adoquín.
    c, s = math.cos(G), math.sin(G)
    q = [[-a, -b] for a, b in F["planta"]]
    plat = []
    centro = (0.0, 0.0)
    for i in range(len(q)):
        tri = []
        for x, z in (centro, q[i], q[(i + 1) % len(q)]):
            tri.append([x * c + z * s + F["p"][0], F["p"][1], -x * s + z * c + F["p"][2], x, z])
        plat.append(tri + [[0.95, 0.97, 1.0]])
    ob = C.suelo("Suelo", [("adoquin", D["suelo"]["adoquin"] + plat), ("losa", D["suelo"]["losa"])], ORIGEN, mats)
    # mapa.bin ordena los triángulos como Godot (horario); glTF, al revés: la cara de arriba es la sólida.
    col = bpy.data.meshes.new("SueloColision-colonly")
    v = [(p[0] - ORIGEN[0], -(p[2] - ORIGEN[2]), p[1] - ORIGEN[1]) for t in D["colision"] for p in t]
    col.from_pydata(v, [], [(3 * i, 3 * i + 2, 3 * i + 1) for i in range(len(D["colision"]))])
    co = bpy.data.objects.new("SueloColision-colonly", col)
    bpy.context.scene.collection.objects.link(co)
    C.escribir(CALLE, "suelo")
    print("CALLE suelo", len(ob.data.polygons), "colisión", len(D["colision"]))


def fuente():
    """Pila redonda de cantera con interior de azulejo, dos platos acanalados y remate de urna."""
    F = D["fuente"]
    m = Malla(lambda p: 0.8 + 0.2 * float(C.suave(-0.1, 0.35, p[1])))
    q = [[-a, -b] for a, b in F["planta"]]
    fuera = P.desplazar(q, 0.36)
    for poli, y in ((q, 0.0), (fuera, -0.145)):
        P.muros(m, poli, y - 0.145 - (0.2 if y < 0 else 0), y, "cantera", (0.95, 0.9, 0.88))
        canto = P.desplazar(poli, -0.4)
        for i in range(len(poli)):
            j = (i + 1) % len(poli)
            m.pared([(poli[i][0], y + 0.003, poli[i][1]), (poli[j][0], y + 0.003, poli[j][1]), (canto[j][0], y + 0.003, canto[j][1]), (canto[i][0], y + 0.003, canto[i][1])], (0, 1, 0), "cantera", (1.05, 1.0, 0.97))
    n, c = 36, (0.92, 0.88, 0.86)
    P.torno(m, [(2.42, -0.05), (2.46, 0.04), (2.4, 0.1), (2.36, 0.22), (2.46, 0.34), (2.47, 0.44), (2.38, 0.52), (2.42, 0.58), (2.44, 0.66), (2.4, 0.7), (2.1, 0.7), (2.06, 0.66)], n, "cantera", c, min_n=16)
    P.torno(m, [(2.06, 0.66), (2.05, 0.1)], n, "azulejo", min_n=16)
    P.torno(m, [(2.07, 0.5), (0.0, 0.5)], n, "agua", (1.1, 1.25, 1.35), min_n=16)
    P.torno(m, [(2.07, 0.1), (0.62, 0.1)], n, "azulejo", min_n=16)  # fondo, visible por el agua clara
    P.torno(m, [(0.62, 0.1), (0.62, 0.6), (0.5, 0.68), (0.5, 0.82), (0.36, 0.95), (0.3, 1.1), (0.4, 1.22), (0.3, 1.3)], 12, "concreto", (0.58, 0.7, 0.84))
    if not lejos():
        for k in range(4):  # ménsulas en voluta
            a = math.pi / 2 * k + 0.4
            P.tubo(m, [(0.4 * math.cos(a), 0.95, 0.4 * math.sin(a)), (0.68 * math.cos(a), 0.92, 0.68 * math.sin(a)), (0.74 * math.cos(a), 0.78, 0.74 * math.sin(a)), (0.6 * math.cos(a), 0.72, 0.6 * math.sin(a))], [0.09, 0.1, 0.1, 0.06], 6, "concreto", (0.58, 0.7, 0.84), tapas=True)
    gajo = lambda a: 1 + 0.04 * math.cos(18 * a)
    for y, r in ((1.28, 1.15), (2.0, 0.62)):
        P.torno(m, [(0.2, 0), (r * 0.62, 0.08), (r * 0.94, 0.26), (r, 0.36), (r * 0.97, 0.4), (r * 0.86, 0.33)], 36, "concreto", (0.6, 0.74, 0.88), c=(0, y, 0), onda=gajo, min_n=12)
        P.torno(m, [(r * 0.87, 0.34), (0, 0.34)], 16, "agua", (1.1, 1.2, 1.3), c=(0, y, 0), min_n=8)
        P.torno(m, [(0.22, 0.3), (0.16, 0.46), (0.2, 0.56), (0.14, 0.72)], 8, "cantera", c, c=(0, y, 0))
    P.torno(m, [(0.1, 0), (0.24, 0.1), (0.27, 0.26), (0.2, 0.4), (0.1, 0.46), (0.12, 0.52), (0.0, 0.6)], 10, "cantera", c, c=(0, 2.7, 0))
    if not lejos():
        for k in range(10):  # hilos de agua del plato alto y del bajo
            a = 2 * math.pi * k / 10
            for y, r, y2 in ((2.36, 0.62, 1.65), (1.64, 1.15, 0.52)):
                P.tubo(m, [(r * 0.98 * math.cos(a), y, r * 0.98 * math.sin(a)), (r * 1.1 * math.cos(a), y - 0.12, r * 1.1 * math.sin(a)), (r * 1.14 * math.cos(a), y2, r * 1.14 * math.sin(a))], [0.005, 0.007, 0.011], 3, "liso", (0.78, 0.88, 0.95))
    return m


def colision_fuente():
    m = Malla()
    F = D["fuente"]
    q = [[-a, -b] for a, b in F["planta"]]
    P.prisma(m, q, -0.7, 0.0)
    fuera = P.desplazar(q, 0.95)
    for i in range(len(q)):  # faldón en rampa: los peldaños son solo visuales
        j = (i + 1) % len(q)
        bi, bj = F["baja"][i] - 0.06, F["baja"][j] - 0.06
        m.cara([(*[fuera[i][0], bi], fuera[i][1]), (fuera[j][0], bj, fuera[j][1]), (q[j][0], 0, q[j][1]), (q[i][0], 0, q[i][1])], (0, 1, 0), "liso")
    r = [(2.45 * math.cos(2 * math.pi * k / 18), 2.45 * math.sin(2 * math.pi * k / 18)) for k in range(18)]
    for k in range(18):  # brocal; dentro, el fondo de la pila a 0.1 (se puede meter al agua)
        a, b = r[k], r[(k + 1) % 18]
        P.prisma(m, [[a[0] * 0.84, a[1] * 0.84], [a[0], a[1]], [b[0], b[1]], [b[0] * 0.84, b[1] * 0.84]], 0.0, 0.7)
    P.prisma(m, [[x * 0.85, z * 0.85] for x, z in r], 0.0, 0.1)
    P.prisma(m, [[x * 0.26, z * 0.26] for x, z in r], 0.1, 3.2)
    for y, k in ((1.34, 1.2), (2.06, 0.68)):  # platos: la cámara no los atraviesa
        P.prisma(m, [[x * k / 2.45, z * k / 2.45] for x, z in r[::2]], y, y + 0.36)
    return m


def lugares(tipo):
    return [k for k in D["muebles"] if k["tipo"] == tipo]


def en(m, k, dy=0.0):
    return m.en(k["p"][0] - ORIGEN[0], k["p"][1] - ORIGEN[1] + dy, k["p"][2] - ORIGEN[2], k["yaw"])


def tronco_encalado(m, base, pts, r, n=8):
    """Tronco con la franja de cal hasta 1.2 m."""
    P.tubo(m, [base, pts[0]], [r * 1.5, r * 1.04], 4 if lejos() else n, "estuco", (0.95, 0.94, 0.9))
    P.tubo(m, pts, [r * (1 - 0.35 * i / max(1, len(pts) - 1)) for i in range(len(pts))], 4 if lejos() else n, "corteza", (0.8, 0.72, 0.62))


def laurel(m, semilla, esc=1.0):
    al = random.Random(semilla)
    for k in range(3):
        a = 2.1 * k + al.uniform(0, 0.5)
        x, z = math.cos(a), math.sin(a)
        tronco_encalado(m, (0.07 * x, -0.25, 0.07 * z), [(0.16 * x * esc, 1.0 * esc, 0.16 * z * esc), (0.3 * x * esc, 1.6 * esc, 0.3 * z * esc), (0.75 * x * esc, 2.3 * esc, 0.75 * z * esc)], 0.085 * esc)
    P.copa(m, (0, 2.95 * esc, 0), (1.45 * esc, 1.02 * esc, 1.45 * esc), 2 if lejos() else 3, semilla, caja_=0.62, relieve=0.1)


def tabachin(m, semilla):
    """Copa abierta y rala, ramas a la vista y vainas secas colgando."""
    al = random.Random(semilla)
    tronco_encalado(m, (0, -0.25, 0), [(0.04, 1.1, 0.02), (0.1, 1.8, 0.0), (0.12, 2.35, -0.03)], 0.15)
    puntas = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + al.uniform(-0.25, 0.25)
        r = al.uniform(0.9, 1.25)
        p1 = (0.12 + r * 0.55 * math.cos(a), al.uniform(2.9, 3.2), r * 0.55 * math.sin(a))
        P.tubo(m, [(0.12, 2.3, -0.03), p1], [0.1, 0.065], 4 if lejos() else 6, "corteza", (0.75, 0.66, 0.56))
        for j in range(2):
            b = a + (-0.45, 0.45)[j] + al.uniform(-0.1, 0.1)
            R = al.uniform(1.7, 2.35)
            p2 = (R * math.cos(b), al.uniform(3.5, 4.3), R * math.sin(b))
            if not lejos():
                P.tubo(m, [p1, ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.12, (p1[2] + p2[2]) / 2), p2], [0.055, 0.04, 0.018], 4, "corteza", (0.72, 0.64, 0.55))
            puntas.append(p2)
    for i, q in enumerate(puntas + [(0.1, 4.5, 0)]):
        P.copa(m, q, (0.66, 0.24, 0.66), 1 if lejos() else 2, semilla + i, color=(1.5, 1.35, 0.9), relieve=0.42, matas=46, talla=0.2)
        if not lejos():
            for _ in range(2):
                x, z = q[0] + al.uniform(-0.5, 0.5), q[2] + al.uniform(-0.5, 0.5)
                P.tubo(m, [(x, q[1] - 0.1, z), (x + 0.03, q[1] - 0.32, z), (x - 0.02, q[1] - 0.5, z)], [0.012, 0.028, 0.008], 4, "corteza", (0.22, 0.16, 0.13))


def gordo(m, semilla):
    """Árbol viejo de tronco torcido y copa despeinada."""
    al = random.Random(semilla)
    tronco_encalado(m, (0, -0.25, 0), [(0.08, 1.1, 0.0), (0.22, 1.65, 0.1), (0.05, 2.1, 0.02), (0.18, 2.5, -0.05)], 0.17)
    for i, (c, r) in enumerate((((0.2, 3.1, 0), (1.0, 0.65, 0.95)), ((-0.85, 2.85, 0.3), (0.75, 0.5, 0.7)), ((1.05, 2.9, -0.3), (0.75, 0.5, 0.75)), ((0.3, 3.7, 0.5), (0.65, 0.5, 0.6)), ((0.2, 2.75, -0.95), (0.6, 0.42, 0.6)))):
        if not lejos():
            P.tubo(m, [(0.18, 2.4, -0.05), tuple(0.8 * a for a in c[:1]) + (c[1] - 0.15, c[2] * 0.8)], [0.08, 0.035], 5, "corteza", (0.75, 0.68, 0.6))
        P.copa(m, c, r, 1 if lejos() else 2, semilla + i, color=(1.15, 1.1, 0.85), relieve=0.3, matas=60, talla=0.18)


def arbolado():
    m = Malla()
    for i, k in enumerate(lugares("jardinera")):
        en(m, k, 0.62)
        {"gordo": lambda: gordo(m, 11), "tabachin": lambda: tabachin(m, 23), "laurel": lambda: laurel(m, 31 + i, 1.12 if k["largo"] > 2 else 0.95)}[k["arbol"]]()
    F = D["fuente"]
    c, s = math.cos(G), math.sin(G)
    for i, (a, b, y) in enumerate(F["laureles"]):
        x, z = -a, -b
        m.en(x * c + z * s + F["p"][0] - ORIGEN[0], F["p"][1] + y - ORIGEN[1], -x * s + z * c + F["p"][2] - ORIGEN[2], G)
        laurel(m, 41 + i, 0.98)
        P.torno(m, [(0.62, 0.01), (0.6, 0.05), (0.5, 0.05), (0.48, 0.012), (0.0, 0.012)], 14, "cantera", (0.55, 0.5, 0.46), min_n=8)
    return m


def mobiliario():
    m = Malla()
    gris = (0.92, 0.86, 0.84)
    for k in lugares("jardinera"):
        en(m, k)
        a, b = k["largo"] / 2, k["ancho"] / 2
        q = [[-a, -b], [a, -b], [a, b], [-a, b]]
        P.muros(m, q, -0.35, 0.66, "cantera", gris)
        P.moldura(m, q, 0.66, [(0, -0.02), (0.05, 0.0), (0.05, 0.08), (0, 0.1)], "cantera", [1.1 * x for x in gris])
        dentro = P.desplazar(q, -0.16)
        for i in range(4):
            j = (i + 1) % 4
            m.pared([(q[i][0], 0.76, q[i][1]), (q[j][0], 0.76, q[j][1]), (dentro[j][0], 0.76, dentro[j][1]), (dentro[i][0], 0.76, dentro[i][1])], (0, 1, 0), "cantera", [1.1 * x for x in gris])
            m.pared([(dentro[i][0], 0.55, dentro[i][1]), (dentro[j][0], 0.55, dentro[j][1]), (dentro[j][0], 0.76, dentro[j][1]), (dentro[i][0], 0.76, dentro[i][1])], (-(q[i][0] + q[j][0]), 0, -(q[i][1] + q[j][1])), "cantera", [0.7 * x for x in gris])
        P.tapa(m, dentro, 0.58, "corteza", (0.5, 0.4, 0.32))
    for k in lugares("bote"):  # par de botes de lámina colgados de un poste
        en(m, k)
        P.tubo(m, [(0, -0.1, 0), (0, 1.0, 0)], 0.04, 6, "hierro")
        P.torno(m, [(0.06, 0), (0.07, 0.04), (0, 0.1)], 8, "hierro", c=(0, 1.0, 0))
        for s in (-1, 1):
            P.torno(m, [(0.17, 0.3), (0.21, 0.36), (0.22, 0.88), (0.24, 0.9), (0.24, 0.93), (0.2, 0.93), (0.18, 0.6), (0, 0.6)], 12, "hierro", (1.6, 1.8, 1.5), c=(s * 0.29, 0, 0))
    for k in lugares("gabinete"):  # registros verdes de la red eléctrica
        en(m, k)
        for x in (-0.52, 0.08):
            q = [[x, -0.26], [x + 0.46, -0.26], [x + 0.46, 0.26], [x, 0.26]]
            P.muros(m, q, -0.15, 1.15, "liso", (0.1, 0.24, 0.15))
            P.moldura(m, q, 1.15, [(0, 0), (0.03, 0), (0.03, 0.05), (0, 0.06)], "liso", (0.12, 0.28, 0.18))
            P.tapa(m, q, 1.205, "liso", (0.12, 0.28, 0.18))
            if not lejos():
                P.muros(m, [[x + 0.05, -0.275], [x + 0.41, -0.275], [x + 0.41, -0.2], [x + 0.05, -0.2]], 0.08, 1.05, "liso", (0.12, 0.28, 0.18))
    for k in lugares("telefono"):  # caseta sobre poste, de cara a los negocios
        en(m, k)
        m.giro += math.pi
        f = Frente((-0.28, -0.12), (0.28, -0.12))
        P.tubo(m, [(0, -0.15, 0.04), (0, 0.95, 0.04)], 0.06, 4, "concreto")
        gr = (1.0, 1.0, 1.0)
        for a, b, c_, e, d0, d1 in ((0, 0.03, 0.95, 1.85, -0.3, 0.1), (0.53, 0.56, 0.95, 1.85, -0.3, 0.1), (0, 0.56, 1.85, 1.98, -0.3, 0.12), (0, 0.56, 0.9, 0.97, -0.3, 0.1), (0, 0.56, 0.9, 1.98, -0.33, -0.3)):
            caja(m, f, a, b, c_, e, d0, d1, "aluminio", gr, "uUyYdD")
        lamina(m, f, 0.04, 0.52, 1.0, 1.82, -0.28, "telefono")
        lamina(m, f, 0.0, 0.56, 1.86, 1.97, 0.125, "liso", (0.08, 0.25, 0.5))
        letras(m, f, "TELÉFONO", 0.28, 1.915, 0.055, 0.13, (0.92, 0.92, 0.92), ancho=0.4)
        lamina(m, f, 0.0, 0.56, 0.9, 0.96, 0.105, "liso", (0.85, 0.87, 0.88))
        # Respaldo: franja con el rótulo, cartel de instrucciones y remaches.
        r = Frente((0.28, 0.21), (-0.28, 0.21))
        lamina(m, r, 0.0, 0.56, 1.78, 1.96, 0.004, "liso", (0.08, 0.25, 0.5))
        letras(m, r, "TELÉFONO", 0.28, 1.87, 0.075, 0.009, (0.92, 0.92, 0.92), ancho=0.46)
        lamina(m, r, 0.09, 0.47, 1.08, 1.7, 0.004, "cartel_a", (0.95, 0.97, 1.0), marco=(0.16, 0.3, 0.5), g=0.02)
        lamina(m, r, 0.0, 0.56, 0.93, 0.98, 0.004, "liso", (0.08, 0.25, 0.5))
    if not lejos():  # tendidos de la calle a la iglesia
        m.en()
        yaw = NEG["Fragola"]["yaw"]
        for nombre, u, y, ancho, sube in (("Colonizarte", 0.4, 5.3, 9.4, 1.6), ("Fragola", 9.9, 5.7, 9.4, 0.8)):
            p = NEG[nombre]["p"]
            m.en(p[0] - ORIGEN[0], p[1] - ORIGEN[1], p[2] - ORIGEN[2], yaw)
            P.tubo(m, [(-u, y + sube * t - 0.45 * math.sin(math.pi * t), -ancho * t - 0.05) for t in np.linspace(0, 1, 10)], 0.011, 3, "hierro")
    return m


def colision_mobiliario():
    m = Malla()
    for k in D["muebles"]:
        en(m, k)
        a, b, h = {"jardinera": (k.get("largo", 0) / 2 + 0.04, k.get("ancho", 0) / 2 + 0.04, 0.76), "bote": (0.5, 0.24, 1.0), "gabinete": (0.55, 0.28, 1.2), "telefono": (0.28, 0.3, 1.98)}[k["tipo"]]
        P.prisma(m, [[-a, -b], [a, -b], [a, b], [-a, b]], -0.3, h)
        if k["tipo"] == "jardinera":
            P.prisma(m, [[-0.18, -0.18], [0.18, -0.18], [0.18, 0.18], [-0.18, 0.18]], 0.7, 2.8)
    F = D["fuente"]
    c, s = math.cos(G), math.sin(G)
    for a, b, y in F["laureles"]:
        x, z = -a, -b
        m.en(x * c + z * s + F["p"][0] - ORIGEN[0], F["p"][1] + y - ORIGEN[1], -x * s + z * c + F["p"][2] - ORIGEN[2], G)
        P.prisma(m, [[-0.18, -0.18], [0.18, -0.18], [0.18, 0.18], [-0.18, 0.18]], -0.3, 2.4)
    return m


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    solo = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mats = C.texturas()
    muros = mats["muros"]
    for crear, nombre in ((esquina, "esquina"), (fonda, "fonda"), (muro_encalado, "muro_encalado"), (colonizarte, "colonizarte"), (fragola, "fragola"), (el_regalo, "el_regalo"),
                          (toldo_verde, "toldo_verde"), (paleteria, "paleteria"), (cortina_, "cortina"), (dulceria, "dulceria"), (ofy, "ofy")):
        if not solo or "negocio_" + nombre in solo:
            crear(muros)
    if not solo or "suelo" in solo:
        suelo(mats)
    if not solo or "fuente" in solo:
        C.exportar(CALLE, "fuente", [("Fuente", fuente, True), ("Colision-colonly", colision_fuente, False)], muros)
    if not solo or "mobiliario" in solo:
        C.exportar(CALLE, "mobiliario", [("Arbolado", arbolado, True), ("Mobiliario", mobiliario, True), ("Colision-colonly", colision_mobiliario, False)], muros)


if __name__ == "__main__":
    main()
