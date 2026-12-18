"""Kit de la Plaza Principal de La Piedad: Santuario, quiosco-fuente, fuentes, jardín, mobiliario y abarrotes.

Uso: /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_plaza_santuario_kit.py

Lee las plantas de tools/la_piedad/datos/plaza.json (las escribe preparar_mapa.py) y deja en
assets/models/architecture/ un atlas PBR de 2048 px y los .glb. Reutiliza las utilidades de
build_portales_kit.py. Ejes de Godot: frente -Z, y arriba, 1 unidad = 1 m. No lleva luces: las
farolas son solo malla. Cada pieza trae su versión «Lejos» (visibility_range en el .import).
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_portales_kit as K
from build_portales_kit import Pieza, junta, piedra, ruido, suave

PLAZA = json.load(open(os.path.join(K.RAIZ, "tools", "la_piedad", "datos", "plaza.json")))
LEJOS = False
K.TAM = 2048
K.rng = np.random.default_rng(1742)
K.REG = {
    "cantera": (0, 0, 512, 512), "pasto": (512, 0, 512, 512), "piso": (1024, 0, 512, 512), "azotea": (1536, 0, 512, 512),
    "domo": (0, 512, 256, 512), "vitral": (256, 512, 256, 512), "puerta": (512, 512, 256, 512), "azulejo": (768, 512, 256, 256), "agua": (768, 768, 256, 256),
    "ventanal": (1024, 512, 512, 512), "productos": (1536, 512, 512, 512),
    "madera": (0, 1024, 512, 128), "hierro": (512, 1024, 128, 128), "corteza": (640, 1024, 128, 256), "reloj": (768, 1024, 256, 256), "rosas": (1024, 1024, 256, 256),
    "liso": (1280, 1024, 128, 128), "vidrio": (1408, 1024, 128, 128), "palma": (1536, 1024, 512, 256),
    "sillar": (0, 1280, 768, 768), "blanco": (768, 1280, 768, 768), "hojas": (1536, 1280, 512, 512),
}
K.METROS = {"cantera": (3, 3), "pasto": (4, 4), "piso": (3, 3), "azotea": (6, 6), "azulejo": (1.2, 1.2), "agua": (5, 5), "madera": (2.4, 0.6), "hierro": (2, 2),
            "corteza": (0.8, 1.6), "liso": (2, 2), "vidrio": (2, 2), "palma": (2, 1), "sillar": (6, 6), "blanco": (8, 8), "hojas": (2.2, 2.2), "rosas": (1.1, 1.1),
            "productos": (2, 2), "domo": (4, 8), "vitral": (2, 4), "puerta": (3, 6), "ventanal": (8, 8), "reloj": (2, 2)}
REG, METROS = K.REG, K.METROS
FOLLAJE = ("hojas", "rosas")

ROSA = (1.0, 1.0, 1.0)
PIEDRA_GRIS = (0.86, 0.92, 0.95)
OSCURA = (0.55, 0.5, 0.52)
CORAL = (1.25, 0.96, 0.8)  # la cantera del quiosco es más anaranjada
BRONCE = (0.16, 0.17, 0.13)


# ==================================================================== atlas
def hacer_piezas():
    t = []
    rosa = (0.66, 0.5, 0.44)
    p = Pieza("cantera", rosa, 0.84)
    piedra(p, 1.2)
    t.append(p)

    p = Pieza("sillar", (0.65, 0.49, 0.43), 0.86)
    piedra(p, 1.2)
    n = 14
    hil = p.h / n
    fila = (p.v / hil).astype(int)
    corr = (p.u + (fila % 2) * p.w / 12) % p.w
    bloque = (corr / (p.w / 6)).astype(int) + fila * 6
    p.tono(K.rng.uniform(0.87, 1.12, n * 6)[np.clip(bloque, 0, n * 6 - 1)])
    dh = np.abs((p.v + hil / 2) % hil - hil / 2)
    dv = np.abs((corr + p.w / 12) % (p.w / 6) - p.w / 12)
    junta(p, np.minimum(dh, dv), 2.6, 2.0)
    t.append(p)

    p = Pieza("blanco", (0.9, 0.885, 0.84), 0.9)
    s = (p.h, p.w)
    p.tono(1 + 0.05 * ruido(*s, 1.7) + 0.03 * ruido(*s, 0.5))
    p.a += 2.2 * ruido(*s, 1.6) + 0.5 * ruido(*s, 0.6)
    p.mezcla((0.72, 0.68, 0.6), suave(0.1, 0.8, ruido(*s, 1.3)) * 0.3)
    p.mezcla((0.55, 0.52, 0.47), suave(0.15, 0.7, ruido(*s, 1.1, (7, 1))) * 0.2)
    t.append(p)

    p = Pieza("pasto", (0.2, 0.31, 0.1), 0.95)
    s = (p.h, p.w)
    brizna = ruido(*s, 0.55, (1, 2.5))
    p.tono(1 + 0.7 * brizna + 0.25 * ruido(*s, 1.6))
    p.mezcla((0.4, 0.4, 0.17), suave(0.2, 0.8, ruido(*s, 1.4)) * 0.35)
    p.a += 2.5 * brizna
    t.append(p)

    # Laja rojiza de la escalinata y del atrio.
    p = Pieza("piso", (0.49, 0.37, 0.33), 0.78)
    piedra(p, 0.7)
    q = p.w / 6
    fila = (p.v / q).astype(int)
    corr = (p.u + (fila % 2) * q) % p.w
    p.tono(K.rng.uniform(0.86, 1.12, 18)[np.clip(fila * 3 + (corr / (2 * q)).astype(int), 0, 17)])
    junta(p, np.minimum(np.abs((p.v + q / 2) % q - q / 2), np.abs((corr + q) % (2 * q) - q)), 3, 1.6)
    t.append(p)

    p = Pieza("azotea", (0.47, 0.33, 0.27), 0.93)
    piedra(p, 0.7)
    q = p.w / 20
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)), 1.8, 1.0)
    t.append(p)

    # Gajo de la cúpula: talavera amarilla, cenefa azul y cruz ornamentada.
    p = Pieza("domo", (0.86, 0.62, 0.19), 0.34)
    s = (p.h, p.w)
    q = 10.667
    tono = K.rng.uniform(0.86, 1.12, (49, 25))
    p.tono(tono[np.clip((p.v / q).astype(int), 0, 48), np.clip((p.u / q).astype(int), 0, 24)])
    p.tono(1 + 0.12 * ruido(*s, 1.4))
    azul = (0.055, 0.085, 0.16)
    p.mezcla(azul, 1 - p.rect(26, 20, p.w - 26, p.h - 20, 2))
    p.mezcla((0.75, 0.6, 0.28), p.rect(9, 8, p.w - 9, p.h - 8, 2) - p.rect(14, 13, p.w - 14, p.h - 13, 2))
    cx, marca = p.w / 2, np.zeros(s)
    for x0, y0, x1, y1 in ((-5, 105, 5, 420), (-48, 188, 48, 198), (-15, 138, 15, 146), (-12, 330, 12, 338)):
        marca = np.maximum(marca, p.rect(cx + x0, y0, cx + x1, y1, 2))
    for x, y, r in ((0, 98, 13), (-54, 193, 13), (54, 193, 13), (0, 193, 19), (0, 424, 17), (-24, 396, 10), (24, 396, 10), (-24, 224, 7), (24, 224, 7), (-24, 163, 7), (24, 163, 7)):
        d = np.hypot(p.u - cx - x, (p.v - y))
        marca = np.maximum(marca, np.clip(r - d, 0, 1) * np.clip(d - r * 0.35, 0, 1))
    p.mezcla((0.075, 0.07, 0.09), marca)
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)) + 1.0, 2.4, 0.8)
    t.append(p)

    # Vitral emplomado de noche azul, con su bastidor.
    for nombre, celda in (("vitral", 32), ("ventanal", 36)):
        p = Pieza(nombre, (0.07, 0.1, 0.15), 0.22)
        s = (p.h, p.w)
        tono = K.rng.uniform(0.55, 1.7, (20, 20, 1)) * np.array((1, 1, 1)) * K.rng.uniform(0.8, 1.2, (20, 20, 3))
        p.c *= tono[(p.v / celda).astype(int), (p.u / celda).astype(int)]
        plomo = np.minimum(np.abs((p.u + celda / 2) % celda - celda / 2), np.abs((p.v + celda / 2) % celda - celda / 2))
        k = 1 - suave(1.0, 2.6, plomo)
        if nombre == "ventanal":
            k = np.maximum(k, 1 - suave(7, 9, np.minimum(np.abs(p.u - p.w * 0.32), np.abs(p.u - p.w * 0.68))))
        else:
            rombo = np.abs(np.hypot((p.u - p.w / 2), (p.v - p.h * 0.45)) - 62)
            k = np.maximum(k, 1 - suave(2, 4, rombo))
            p.mezcla((0.2, 0.1, 0.08), np.clip(60 - np.hypot(p.u - p.w / 2, p.v - p.h * 0.45), 0, 1) * 0.45)
        k = np.maximum(k, 1 - p.rect(8, 8, p.w - 8, p.h - 8, 2))
        p.mezcla((0.035, 0.035, 0.04), k)
        p.a += 2.5 * k
        p.r += 0.45 * k
        t.append(p)

    # Portón del Santuario: madera rojiza con tableros y clavos.
    p = Pieza("puerta", (0.3, 0.12, 0.075), 0.6)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (0.12, 1))
    p.tono(1 + 0.35 * veta)
    p.a += veta
    for hoja in (0, 1):
        x0 = 6 + hoja * 126
        for y0 in range(14, 500, 82):
            for xa in (x0 + 8, x0 + 64):
                m1, m2 = p.rect(xa, y0, xa + 46, y0 + 68, 4), p.rect(xa + 10, y0 + 10, xa + 36, y0 + 58, 9)
                p.a += -4 * m1 + 5 * m2
                p.o *= 1 - 0.45 * (m1 - p.rect(xa + 5, y0 + 5, xa + 41, y0 + 63, 5))
    junta(p, np.abs(p.u - 128), 3.5, 5)
    t.append(p)

    # Talavera blanca y azul del quiosco.
    p = Pieza("azulejo", (0.74, 0.78, 0.8), 0.25)
    q = 32
    a, b = p.u % q - q / 2, p.v % q - q / 2
    flor = np.cos(4 * np.arctan2(b, a)) * 5 + 9 - np.hypot(a, b)
    p.mezcla((0.06, 0.14, 0.36), np.clip(flor, 0, 1) * 0.9)
    p.mezcla((0.74, 0.78, 0.8), np.clip(3.5 - np.hypot(a, b), 0, 1))
    p.mezcla((0.08, 0.17, 0.38), np.clip(5.5 - np.hypot(np.abs(a) - q / 2, np.abs(b) - q / 2), 0, 1) * 0.9)
    p.tono(K.rng.uniform(0.88, 1.08, (8, 8))[(p.v / q).astype(int), (p.u / q).astype(int)])
    junta(p, np.minimum(q / 2 - np.abs(a), q / 2 - np.abs(b)), 1.6, 1.2)
    t.append(p)

    p = Pieza("agua", (0.07, 0.33, 0.46), 0.08)
    s = (p.h, p.w)
    onda = ruido(*s, 1.5)
    p.tono(1 + 0.45 * onda)
    p.mezcla((0.45, 0.68, 0.75), suave(0.0, 0.1, 0.05 - np.abs(ruido(*s, 1.6))) * 0.35)
    p.a += 1.2 * onda + 0.5 * ruido(*s, 1.1)
    p.m += 0.6  # Refleja de verdad (SSR): un dieléctrico liso apenas devolvía un 3 %.
    t.append(p)

    # Anaquel surtido: cuatro repisas con latas, cajas y botellas.
    p = Pieza("productos", (0.075, 0.06, 0.05), 0.6)
    al = random.Random(7)
    tintas = ((0.6, 0.1, 0.07), (0.78, 0.6, 0.15), (0.12, 0.28, 0.5), (0.75, 0.72, 0.66), (0.15, 0.38, 0.2), (0.72, 0.34, 0.1), (0.4, 0.13, 0.28), (0.3, 0.19, 0.12))
    for estante in range(4):
        piso_ = (estante + 1) * 128 - 12
        x = 5
        while x < 500:
            w, h, c, k = al.randint(18, 40), al.randint(50, 98), al.choice(tintas), al.randint(1, 4)
            for _ in range(k):
                if x + w > 507:
                    break
                z = p.rect(x, piso_ - h, x + w - 2, piso_, 1.5)
                p.mezcla(c, z)
                p.mezcla((0.8, 0.77, 0.7), p.rect(x + 3, piso_ - h * 0.68, x + w - 5, piso_ - h * 0.34, 1.5) * 0.85)
                p.mezcla([v * 0.35 for v in c], p.rect(x + 5, piso_ - h * 0.55, x + w - 8, piso_ - h * 0.47, 1.5))
                p.c *= (1 - 0.35 * z * np.abs((p.u - x - w / 2) / (w / 2)) ** 2)[..., None]
                p.a += 3 * z
                x += w
            x += al.randint(0, 8)
        z = p.rect(-5, piso_, 520, piso_ + 12, 1.5)
        p.mezcla((0.4, 0.27, 0.17), z)
        p.a += 4 * z
    t.append(p)

    p = Pieza("madera", (0.36, 0.2, 0.11), 0.6)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (1, 9))
    p.tono(1 + 0.45 * veta + 0.1 * ruido(*s, 0.5))
    p.a += 1.8 * veta
    t.append(p)

    p = Pieza("hierro", (0.035, 0.036, 0.038), 0.5)
    s = (p.h, p.w)
    p.tono(1 + 0.3 * ruido(*s, 0.8))
    p.a += 0.8 * ruido(*s, 0.8)
    p.m += 0.25
    t.append(p)

    p = Pieza("corteza", (0.46, 0.42, 0.36), 0.95)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (1, 3))
    p.tono(1 + 0.5 * veta + 0.2 * ruido(*s, 0.6))
    p.mezcla((0.3, 0.33, 0.24), suave(0.2, 0.7, ruido(*s, 1.4)) * 0.4)
    p.a += 3 * veta
    t.append(p)

    p = Pieza("reloj", (0.82, 0.8, 0.74), 0.5)
    d, ang = np.hypot(p.u - 128, p.v - 128), np.arctan2(p.u - 128, 128 - p.v)
    negro = (0.05, 0.045, 0.04)
    p.mezcla(negro, np.clip(d - 112, 0, 1))
    p.mezcla(negro, np.clip(102 - d, 0, 1) * np.clip(d - 80, 0, 1) * (np.cos(12 * ang) > 0.9))
    for giro, largo, gordo in ((0.9, 58, 5), (-1.15, 84, 3.2)):
        u_, v_ = (p.u - 128) * math.sin(giro) + (128 - p.v) * math.cos(giro), (p.u - 128) * math.cos(giro) - (128 - p.v) * math.sin(giro)
        p.mezcla(negro, ((u_ > -10) & (u_ < largo) & (np.abs(v_) < gordo)) * 1.0)
    t.append(p)

    for nombre, base in (("hojas", (0.2, 0.33, 0.1)), ("rosas", (0.17, 0.28, 0.1))):
        p = Pieza(nombre, (0.05, 0.085, 0.028), 0.9)
        al = np.random.default_rng(31)
        cuantas, talla = (2600, 1.0) if nombre == "hojas" else (520, 1.15)
        for k in range(cuantas):
            x, y, g = al.uniform(0, p.w), al.uniform(0, p.h), al.uniform(0, 2 * math.pi)
            L, A = al.uniform(8, 14) * talla, al.uniform(3.4, 5.5) * talla
            x0, x1, y0, y1 = max(int(x - L), 0), min(int(x + L) + 1, p.w), max(int(y - L), 0), min(int(y + L) + 1, p.h)
            z = np.s_[y0:y1, x0:x1]
            du, dv = p.u[z] - x, p.v[z] - y
            a, b = du * math.cos(g) + dv * math.sin(g), -du * math.sin(g) + dv * math.cos(g)
            dentro = np.clip((1 - np.abs(a / L) ** 1.6 - np.abs(b / A)) * 4, 0, 1)
            prof = k / cuantas
            luz = (0.55 + 0.75 * prof) * al.uniform(0.8, 1.25) * (1 - 0.22 * (np.abs(b) < 0.7))
            c = np.array(base) * np.array((al.uniform(0.85, 1.35), 1, al.uniform(0.7, 1.1)))
            p.c[z] = p.c[z] * (1 - dentro[..., None]) + (c * luz[..., None]) * dentro[..., None]
            p.a[z] = p.a[z] * (1 - dentro) + (6 * prof + 1.2 * b / A) * dentro
            p.o[z] = p.o[z] * (1 - dentro) + (0.55 + 0.45 * prof) * dentro
        if nombre == "rosas":
            for k in range(26):
                x, y, r = al.uniform(12, p.w - 12), al.uniform(12, p.h - 12), al.uniform(6, 10)
                d = np.hypot(p.u - x, p.v - y)
                c = np.array(((0.62, 0.05, 0.09), (0.75, 0.25, 0.33), (0.8, 0.7, 0.62))[k % 3])
                m = np.clip(r - d, 0, 1)[..., None]
                p.c = p.c * (1 - m) + c * (0.65 + 0.35 * np.cos(d * 1.5 + np.arctan2(p.v - y, p.u - x)))[..., None] * m
        t.append(p)

    p = Pieza("palma", (0.17, 0.26, 0.085), 0.65)
    s = (p.h, p.w)
    veta = ruido(*s, 0.8, (1, 10))
    p.tono(1 + 0.45 * veta)
    p.a += 2 * veta
    t.append(p)
    p = Pieza("liso", (0.8, 0.8, 0.8), 0.7)
    p.tono(1 + 0.08 * ruido(p.h, p.w, 1.2))
    t.append(p)
    p = Pieza("vidrio", (0.72, 0.72, 0.68), 0.18)
    p.tono(1 + 0.06 * ruido(p.h, p.w, 1.6))
    t.append(p)
    return t


# ==================================================================== malla
def pp(x):
    """Vaivén 0..1: la textura se refleja en vez de cortar."""
    return 1 - abs(1 - (x % 2))


class Malla(K.Malla):
    """Como la de los portales, con una transformación activa (giro en Y y traslado) y copas de follaje."""

    def __init__(self):
        super().__init__()
        self.giro, self.pos, self.esc = 0.0, (0.0, 0.0, 0.0), 1.0
        self.copas = []

    def en(self, x=0.0, y=0.0, z=0.0, giro=0.0, esc=1.0):
        self.giro, self.pos, self.esc = giro, (x, y, z), esc
        return self

    def mundo(self, p):
        x, y, z = (v * self.esc for v in p)
        c, s = math.cos(self.giro), math.sin(self.giro)
        return (x * c + z * s + self.pos[0], y + self.pos[1], -x * s + z * c + self.pos[2])

    def cara(self, pts, hacia, reg, color=K.BLANCO, uv=None, interior=False, eje=None):
        n = len(self.v)
        super().cara(pts, hacia, reg, color, uv, False, eje)
        self.v[n:] = [self.mundo(p) for p in self.v[n:]]

    def doble(self, pts, hacia, reg, color=K.BLANCO, uv=None, enves=None):
        """Cara por los dos lados; `enves`: color del reverso (por defecto, el mismo)."""
        self.cara(pts, hacia, reg, color, uv)
        # El envés va 1.5 mm detrás: si comparte vértices con el haz, al soldar la malla se pierde una cara.
        p = np.asarray(pts, float)
        n = sum(np.cross(p[i], p[(i + 1) % len(p)]) for i in range(len(p)))
        n = n / (np.linalg.norm(n) + 1e-12)
        n = -n if n @ np.asarray(hacia, float) > 0 else n
        self.cara([q + n * 0.0015 for q in p], [-h for h in hacia], reg, color if enves is None else enves, uv)

    def pared(self, q, hacia, reg, color=K.BLANCO, cols=None):
        """Cuadrilátero a, b (abajo), c, d (arriba) en paños del tamaño de la textura."""
        a, b, c, d = (np.asarray(p, float) for p in q)
        mu = METROS[reg]
        nu, nv = max(1, math.ceil(np.linalg.norm(b - a) / mu[0] - 0.02)), max(1, math.ceil(np.linalg.norm(d - a) / mu[1] - 0.02))
        if LEJOS:
            nu, nv = max(1, math.ceil(nu / 3)), max(1, math.ceil(nv / 3))
        P = lambda s, t: (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t
        largo, alto = np.linalg.norm(b - a) / mu[0], np.linalg.norm(d - a) / mu[1]
        for i in range(nu):
            for j in range(nv):
                s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                w, h = min(1, largo / nu), min(1, alto / nv)
                u0 = 0.0 if i % 2 == 0 else 1.0
                uv = [(abs(u0 - x), y) for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
                self.cara([P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)], hacia, reg, color, uv)

    def objeto(self, nombre, material=None):
        me = bpy.data.meshes.new(nombre)
        me.from_pydata([(x, -z, y) for x, y, z in self.v], [], self.f)
        ob = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(ob)
        if material is not None:
            capa = me.uv_layers.new(name="UVMap")
            color = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            for i, l in enumerate(me.loops):
                capa.data[i].uv = self.uv[l.vertex_index]
                color.data[i].color = (*self.c[l.vertex_index], self.alfa[l.vertex_index] if hasattr(self, "alfa") else 1)
            if hasattr(self, "uv2"):  # calles: medidas del muro y datos de los rótulos (tools/rotulos_kit.py)
                capa2 = me.uv_layers.new(name="UV2")
                for i, l in enumerate(me.loops):
                    a, b = self.uv2[l.vertex_index]
                    capa2.data[i].uv = (a, 1 - b)  # el exportador invierte la v
                me.uv_layers.active_index = 0
            me.materials.append(material)
        bm = bmesh.new()
        bm.from_mesh(me)
        if not self.copas:  # el follaje tiene caras dobles que no deben soldarse
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(38))
        me.update()
        if material is not None and self.copas:
            self.esponjar(me)
        return ob

    def esponjar(self, me):
        """Normales del follaje hacia fuera de su copa: se ilumina como un volumen, sin facetas."""
        normales = [l.vector.copy() for l in me.corner_normals]
        uv = me.uv_layers[0].data
        cajas = [(x / K.TAM, (x + w) / K.TAM, 1 - (y + h) / K.TAM, 1 - y / K.TAM) for x, y, w, h in (REG[r] for r in FOLLAJE)]
        C = np.array([c for c, _ in self.copas])
        R = np.array([r for _, r in self.copas])
        for i, l in enumerate(me.loops):
            u, v = uv[i].uv
            if not any(a <= u <= b and c <= v <= d for a, b, c, d in cajas):
                continue
            q = me.vertices[l.vertex_index].co
            d = (np.array((q.x, q.z, -q.y)) - C) / R
            k = int(np.argmin((d * d).sum(1)))
            n = d[k] / R[k]
            n = n / (np.linalg.norm(n) + 1e-9)
            n = Vector((n[0], -n[2], n[1])) + normales[i] * 0.3
            normales[i] = n.normalized()
        me.normals_split_custom_set(normales)


# -------------------------------------------------------------------- formas
def torno(m, perfil, n, reg, color=K.BLANCO, a0=0.0, a1=2 * math.pi, c=(0, 0, 0), onda=None, corrido=False, min_n=5):
    """Superficie de revolución; perfil (r, y) de abajo arriba con el exterior a la derecha."""
    if LEJOS:
        n = max(min_n, n // 2)
    mu = METROS[reg]
    acum = [0.0]
    for (r0, y0), (r1, y1) in zip(perfil, perfil[1:]):
        acum.append(acum[-1] + math.hypot(r1 - r0, y1 - y0))
    rm = max(r for r, _ in perfil)
    f = onda or (lambda a: 1.0)
    # La textura se refleja: cada tramo cae entero dentro de una ida o de una vuelta.
    paso_u = rm * (a1 - a0) / n / mu[0]
    k = max(1, int(1 / max(paso_u, 1e-6)))
    uu = [pp(i / k) if paso_u < 1 else float(i % 2) for i in range(n + 1)]
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        t = (a + b) / 2
        for j, ((r0, y0), (r1, y1)) in enumerate(zip(perfil, perfil[1:])):
            q = [(c[0] + r * f(g) * math.cos(g), c[1] + y, c[2] + r * f(g) * math.sin(g)) for r, y, g in ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a))]
            h = (math.cos(t) * (y1 - y0), -(r1 - r0), math.sin(t) * (y1 - y0))
            v0, v1 = pp(acum[j] / mu[1]), pp(acum[j + 1] / mu[1])
            m.cara(q, h, reg, color, [(uu[i], v0), (uu[i + 1], v0), (uu[i + 1], v1), (uu[i], v1)])


def tubo(m, pts, radios, n, reg, color=K.BLANCO, tapas=False):
    """Tubo por una polilínea: troncos, ramas y hierros."""
    P = [Vector(p) for p in pts]
    ref = Vector((0.123, 0.2, 0.97)).normalized()
    anillos = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if abs(t.dot(ref)) > 0.95:
            ref = Vector((1, 0.1, 0)).normalized()
        u = (ref - t * ref.dot(t)).normalized()
        w = t.cross(u)
        r = radios[i] if hasattr(radios, "__len__") else radios
        anillos.append([p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r for k in range(n)])
    largo = 0.0
    for i in range(len(P) - 1):
        d = (P[i + 1] - P[i]).length
        v0, v1 = pp(largo / METROS[reg][1]), pp((largo + d) / METROS[reg][1])
        largo += d
        eje = (P[i] + P[i + 1]) / 2
        for k in range(n):
            q = [anillos[i][k], anillos[i][(k + 1) % n], anillos[i + 1][(k + 1) % n], anillos[i + 1][k]]
            h = sum(q, Vector()) / 4 - eje
            m.cara(q, h, reg, color, [(pp(2 * k / n), v0), (pp(2 * (k + 1) / n), v0), (pp(2 * (k + 1) / n), v1), (pp(2 * k / n), v1)])
    if tapas:
        m.cara(anillos[0], P[0] - P[1], reg, color)
        m.cara(anillos[-1], P[-1] - P[-2], reg, color)


def area2(poli):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poli, poli[1:] + poli[:1]))


def fuera_de(poli, a, b):
    """Normal exterior (x, z) del lado a-b de un polígono."""
    s = 1 if area2(poli) > 0 else -1
    d = np.array([b[1] - a[1], -(b[0] - a[0])]) * s
    return d / (np.linalg.norm(d) + 1e-9)


def recorte(poli, eje, valor, mayor):
    """Recorta un polígono con un semiplano x u z (Sutherland-Hodgman)."""
    sale = []
    ok = lambda p: (p[eje] >= valor) == mayor
    for a, b in zip(poli, poli[1:] + poli[:1]):
        if ok(a):
            sale.append(a)
        if ok(a) != ok(b):
            t = (valor - a[eje]) / (b[eje] - a[eje])
            sale.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t])
    return sale


def tapa(m, poli, y, reg, color=K.BLANCO, arriba=True, yy=None):
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in poli]]):
        m.cara([(poli[i][0], y if yy is None else yy[i] + y, poli[i][1]) for i in t], (0, 1 if arriba else -1, 0), reg, color)


def muros(m, poli, y0, y1, reg, color=K.BLANCO, salta=lambda a, b: False):
    for a, b in zip(poli, poli[1:] + poli[:1]):
        if not salta(a, b):
            n = fuera_de(poli, a, b)
            m.pared([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (n[0], 0, n[1]), reg, color)


def desplazar(poli, d, cerrado=True):
    """Polígono a distancia d hacia fuera, con ingletes."""
    n = len(poli)
    sale = []
    for i in range(n):
        n0, n1 = fuera_de(poli, poli[i - 1], poli[i]), fuera_de(poli, poli[i], poli[(i + 1) % n])
        k = 1 + float(n0 @ n1)
        v = (n0 + n1) / max(k, 0.35)
        sale.append([poli[i][0] + v[0] * d, poli[i][1] + v[1] * d])
    return sale


def moldura(m, poli, y, perfil, reg="cantera", color=K.BLANCO, salta=lambda a, b: False):
    """Cornisa corrida por el contorno; perfil (vuelo, altura) de abajo arriba."""
    capas = [desplazar(poli, d) for d, _ in perfil]
    for j, ((d0, h0), (d1, h1)) in enumerate(zip(perfil, perfil[1:])):
        for i in range(len(poli)):
            k = (i + 1) % len(poli)
            if salta(poli[i], poli[k]):
                continue
            n = fuera_de(poli, poli[i], poli[k])
            h = (n[0] * (h1 - h0), -(d1 - d0), n[1] * (h1 - h0))
            q = [(*capas[j][i], y + h0), (*capas[j][k], y + h0), (*capas[j + 1][k], y + h1), (*capas[j + 1][i], y + h1)]
            m.pared([(x, yy, z) for x, z, yy in q], h, reg, color)


CORNISA = [(0, -0.75), (0.12, -0.72), (0.12, -0.5), (0.3, -0.36), (0.3, -0.26), (0.55, -0.1), (0.55, 0.05), (0, 0.12)]
CORNISA_CHICA = [(0, -0.4), (0.1, -0.36), (0.1, -0.26), (0.3, -0.1), (0.3, 0.0), (0, 0.06)]


class Cara:
    """Plano vertical: u a lo largo desde el centro, y, d hacia fuera."""

    def __init__(self, a, b, fuera):
        self.a, self.b = np.array(a, float), np.array(b, float)
        self.largo = float(np.linalg.norm(self.b - self.a))
        self.n = np.array(fuera, float)
        # Derecha de quien la mira de frente.
        self.t = np.array([self.n[1], -self.n[0]])
        self.o = (self.a + self.b) / 2

    def __call__(self, u, y, d):
        p = self.o + self.t * u + self.n * d
        return (p[0], y, p[1])

    def dir(self, u, y, d):
        p = self.t * u + self.n * d
        return (p[0], y, p[1])


def caja(m, f, u0, u1, y0, y1, d0, d1, reg="cantera", color=K.BLANCO, caras="uUyYD"):
    q = {"u": ([(u0, y0, d0), (u0, y0, d1), (u0, y1, d1), (u0, y1, d0)], (-1, 0, 0)), "U": ([(u1, y0, d0), (u1, y0, d1), (u1, y1, d1), (u1, y1, d0)], (1, 0, 0)),
         "y": ([(u0, y0, d0), (u1, y0, d0), (u1, y0, d1), (u0, y0, d1)], (0, -1, 0)), "Y": ([(u0, y1, d0), (u1, y1, d0), (u1, y1, d1), (u0, y1, d1)], (0, 1, 0)),
         "D": ([(u0, y0, d1), (u1, y0, d1), (u1, y1, d1), (u0, y1, d1)], (0, 0, 1)), "d": ([(u0, y0, d0), (u1, y0, d0), (u1, y1, d0), (u0, y1, d0)], (0, 0, -1))}
    for k in caras:
        pts, h = q[k]
        m.pared([f(*p) for p in pts], f.dir(*h), reg, color)


def contorno_arco(w, h, n):
    """Puntos (u, y) de un vano de medio punto de ancho w y alto total h, de abajo-derecha a abajo-izquierda."""
    r = w / 2
    return [(r, 0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-r, 0)]


def vano_arco(m, f, u, y, w, h, reg, marco=0.3, sale=0.16, d=0.0, color=K.BLANCO, tinte=K.BLANCO, n=10, recto=False):
    """Ventana o puerta con marco saliente; el vitral queda al fondo del marco."""
    if LEJOS:
        n, sale = 5, 0.03
    c = [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)] if recto else contorno_arco(w, h, n)
    g = [(w / 2 + marco, 0), (w / 2 + marco, h + marco), (-w / 2 - marco, h + marco), (-w / 2 - marco, 0)] if recto else contorno_arco(w + 2 * marco, h + marco, n)
    uv = [(a / w + 0.5, b / h) for a, b in c]
    ab = [(u, y)]
    for i in range(len(c) - 1):  # abanico desde la base
        m.cara([f(u, y, d + 0.02), f(u + c[i][0], y + c[i][1], d + 0.02), f(u + c[i + 1][0], y + c[i + 1][1], d + 0.02)], f.dir(0, 0, 1), reg, tinte, [(0.5, 0), uv[i], uv[i + 1]])
    for i in range(len(c) - 1):
        a, b, A, B = c[i], c[i + 1], g[i], g[i + 1]
        P = lambda p, q: f(u + p[0], y + p[1], d + q)
        m.cara([P(a, sale), P(b, sale), P(B, sale), P(A, sale)], f.dir(0, 0, 1), "cantera", color)
        if LEJOS:
            continue
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (h - w / 2)
        my = max(my, 0) if not recto else (1 if i == 1 else 0)
        mx = mx if recto is False or i != 1 else 0
        m.cara([P(a, 0.02), P(b, 0.02), P(b, sale), P(a, sale)], f.dir(-mx, -my, 0), "cantera", [0.75 * k for k in color])
        m.cara([P(A, 0), P(B, 0), P(B, sale), P(A, sale)], f.dir(mx, my, 0), "cantera", color)


URNA = [(0.16, 0), (0.16, 0.08), (0.08, 0.14), (0.08, 0.2), (0.2, 0.34), (0.26, 0.5), (0.27, 0.68), (0.2, 0.76), (0.2, 0.82), (0.1, 0.9), (0.05, 0.98), (0.0, 1.0)]


def urna(m, x, y, z, alto=1.0, color=K.BLANCO, n=8, simple=False):
    """`simple`: la de las azoteas, que solo se ve de lejos."""
    per = URNA[::3] + [URNA[-1]] if LEJOS else URNA
    if simple:
        per = [(0.1, 0), (0.27, 0.6), (0, 1.0)] if LEJOS else [(0.16, 0), (0.08, 0.2), (0.27, 0.6), (0.12, 0.85), (0, 1.0)]
    torno(m, [(r * alto, h * alto) for r, h in per], n, "cantera", color, c=(x, y, z), min_n=4)


def columna(m, x, y0, z, alto, r, n=10, color=K.BLANCO, simple=False):
    """Toscana: basa, fuste con éntasis y capitel."""
    per = [(r * 1.45, 0), (r * 1.45, r * 0.5), (r * 1.2, r * 0.8), (r, r), (r * 0.98, alto * 0.4), (r * 0.82, alto - r * 1.6), (r * 1.0, alto - r * 1.5), (r * 0.85, alto - r * 1.3), (r * 1.3, alto - r * 0.5), (r * 1.4, alto - r * 0.45), (r * 1.4, alto)]
    if simple and not LEJOS:
        per = [(r * 1.4, 0), (r * 1.4, r), (r, r * 1.3), (r * 0.85, alto - r * 1.2), (r * 1.4, alto - r * 0.6), (r * 1.4, alto)]
    if LEJOS:
        per = [(r, 0)] + [(r, alto)] if simple else [(r * 1.2, 0), (r, r), (r * 0.82, alto - r), (r * 1.3, alto)]
    torno(m, per, n, "cantera", color, c=(x, y0, z))


BALAUSTRE = [(0.07, 0.0), (0.045, 0.06), (0.085, 0.24), (0.04, 0.46), (0.06, 0.56)]


def balaustrada(m, linea, y, cerrado=False, alto=0.95, paso=0.4, cada=4.0, con_urnas=True, color=K.BLANCO, n=5, salta=lambda a, b: False, azotea=False):
    """Barandal de cantera con balaustres, pedestales y urnas sobre una polilínea (x, z)."""
    pares = list(zip(linea, linea[1:] + linea[:1])) if cerrado else list(zip(linea, linea[1:]))
    for a, b in pares:
        if salta(a, b):
            continue
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        if L < 0.5:
            continue
        t = (b - a) / L
        f = Cara(a, b, (-t[1], t[0]))
        h = L / 2
        g = 0.14
        caja(m, f, -h, h, y, y + 0.16, -g, g, color=color, caras="YDd")
        caja(m, f, -h, h, y + alto - 0.16, y + alto, -g - 0.03, g + 0.03, color=color, caras="yYDd")
        trozos = max(1, round(L / cada))
        for k in range(trozos + 1):
            u = -h + L * k / trozos
            caja(m, f, u - 0.22, u + 0.22, y, y + alto + 0.1, -0.22, 0.22, color=color, caras="uUYDd")
            if con_urnas and k < trozos:
                p = f(u, y + alto + 0.1, 0)
                urna(m, *p, 0.85, color, 5, azotea)
        if LEJOS:
            for s in (1, -1):  # celosía aproximada a lo lejos
                m.pared([f(-h, y + 0.16, 0), f(h, y + 0.16, 0), f(h, y + alto - 0.16, 0), f(-h, y + alto - 0.16, 0)], f.dir(0, 0, s), "cantera", [0.6 * k for k in color])
            continue
        cuantos = int(L / paso)
        for k in range(cuantos):
            p = f(-h + L * (k + 0.5) / cuantos, y + 0.16, 0)
            if azotea:
                torno(m, [(0.085, 0), (0.065, alto - 0.32)], 3, "cantera", color, c=p, min_n=3)
            else:
                torno(m, [(r, v * (alto - 0.32) / 0.56) for r, v in BALAUSTRE], n, "cantera", color, c=p)


def cruz(m, x, y, z, alto, giro=0.0, g=0.05):
    for a, b in (((0, 0), (0, alto)), ((-alto * 0.3, alto * 0.68), (alto * 0.3, alto * 0.68))):
        tubo(m, [(x + a[0], y + a[1], z), (x + b[0], y + b[1], z)], g, 4, "hierro", tapas=True)
    if not LEJOS:
        for u, v in ((0, 1), (-0.3, 0.68), (0.3, 0.68)):
            torno(m, [(0, -0.09 * alto), (0.07 * alto, 0), (0, 0.09 * alto)], 4, "hierro", c=(x + u * alto, y + v * alto, z))


# ==================================================================== Santuario
Y_SUELO = -2.2
BLANCO_ALTO = 16.5
TORRE = (7.55, 3.2)
DOMO = (-2.0, 40.0)


def frente(poli, i):
    a, b = poli[i], poli[(i + 1) % len(poli)]
    return Cara(a, b, fuera_de(poli, a, b))


def rectangulo(cx, cz, mx, mz):
    return [[cx - mx, cz - mz], [cx + mx, cz - mz], [cx + mx, cz + mz], [cx - mx, cz + mz]]


def portada(m, f):
    """Portada de cantera labrada: arco, pilastras, entablamento con urnas, ventana coral y nicho."""
    u = 1.2  # a la derecha del centro, como en las fotos
    c = PIEDRA_GRIS
    caja(m, f, u - 2.9, u + 2.9, -0.1, 7.1, 0, 0.1, color=c)
    vano_arco(m, f, u, 0, 3.2, 5.8, "puerta", 0.42, 0.26, 0.16, c, n=14)
    caja(m, f, u - 0.22, u + 0.22, 5.65, 6.4, 0.1, 0.52, color=c)
    for s in (-1, 1):
        for k, (w, d) in enumerate(((0.42, 0.42), (0.3, 0.5))):
            caja(m, f, u + s * 2.42 - w, u + s * 2.42 + w, 1.2, 6.5, 0.1, d, color=c)
        caja(m, f, u + s * 2.42 - 0.52, u + s * 2.42 + 0.52, 0, 1.2, 0.1, 0.62, color=c)
        caja(m, f, u + s * 2.42 - 0.5, u + s * 2.42 + 0.5, 6.5, 6.8, 0.1, 0.6, color=c)
    for y0, y1, w, d in ((6.8, 7.1, 2.95, 0.55), (7.1, 7.55, 2.85, 0.45), (7.55, 7.7, 3.1, 0.7), (7.7, 7.88, 3.25, 0.85)):
        caja(m, f, u - w, u + w, y0, y1, 0, d, color=c)
    for s in (-1, 1):
        p = f(u + s * 2.45, 7.88, 0.45)
        urna(m, *p, 1.5, c)
        p = f(u + s * 1.45, 12.4, 0.3)
        urna(m, *p, 1.0, c, 6)
        caja(m, f, u + s * 1.4 - 0.28, u + s * 1.4 + 0.28, 7.88, 11.9, 0, 0.4, color=c)
    vano_arco(m, f, u, 8.6, 1.5, 2.5, "vitral", 0.3, 0.3, 0.04, c, (1.6, 1.6, 1.7), recto=True)
    caja(m, f, u - 1.2, u + 1.2, 7.88, 8.6, 0, 0.25, color=c)
    caja(m, f, u - 1.8, u + 1.8, 11.9, 12.2, 0, 0.5, color=c)
    caja(m, f, u - 1.95, u + 1.95, 12.2, 12.4, 0, 0.65, color=c)
    caja(m, f, u - 0.85, u + 0.85, 12.4, 14.4, 0, 0.3, color=c)
    caja(m, f, u - 0.5, u + 0.5, 12.8, 14.0, 0.3, 0.38, color=[0.7 * k for k in c])
    caja(m, f, u - 1.1, u + 1.1, 14.4, 14.65, 0, 0.5, color=c)
    # Óculos del lado de la torre.
    for y, r in ((12.7, 0.55), (4.9, 0.75)):
        n = 8
        aro = [(math.cos(2 * math.pi * (k + 0.5) / n), math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
        for k in range(n):
            a, b = aro[k], aro[(k + 1) % n]
            P = lambda q, e, d: f(-7.3 + q[0] * r * e, y + q[1] * r * e, d)
            m.cara([f(-7.3, y, 0.04), P(a, 0.72, 0.04), P(b, 0.72, 0.04)], f.dir(0, 0, 1), "vitral", uv=[(0.5, 0.5), (0.5 + a[0] * 0.3, 0.5 + a[1] * 0.2), (0.5 + b[0] * 0.3, 0.5 + b[1] * 0.2)])
            m.cara([P(a, 0.72, 0.12), P(b, 0.72, 0.12), P(b, 1.1, 0.12), P(a, 1.1, 0.12)], f.dir(0, 0, 1), "cantera", c)
            m.cara([P(a, 1.1, 0.12), P(b, 1.1, 0.12), P(b, 1.1, 0), P(a, 1.1, 0)], f.dir(a[0] + b[0], a[1] + b[1], 0), "cantera", c)


def cuerpo_campanas(m, cx, cz, w, y0, y1, vano, color):
    """Cuerpo de campanario: cuatro pilares con arcos abiertos y pilastras."""
    e = 0.75
    planta = rectangulo(cx, cz, w, w)
    for i in range(4):
        f = frente(planta, i)
        n = 5 if LEJOS else 8
        r = vano / 2
        h = (y1 - y0) * 0.72
        base = y0 + 0.35
        for d, s in ((0, 1), (-e, -1)):
            for a, b in ((-w, -r), (r, w)):
                m.pared([f(a, y0, d), f(b, y0, d), f(b, base + h - r, d), f(a, base + h - r, d)], f.dir(0, 0, s), "sillar", color)
            m.pared([f(-r, y0, d), f(r, y0, d), f(r, base, d), f(-r, base, d)], f.dir(0, 0, s), "sillar", color)
            arco = [(r * math.cos(math.pi * k / n), base + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
            borde = [(max(-w, min(w, u * w / r)), y1) for u, _ in arco]
            borde[0], borde[-1] = (w, arco[0][1]), (-w, arco[0][1])
            borde[1], borde[-2] = (w, y1), (-w, y1)
            for k in range(n):
                m.cara([f(*arco[k], d), f(*arco[k + 1], d), f(*borde[k + 1], d), f(*borde[k], d)], f.dir(0, 0, s), "sillar", color)
        for k in range(n):
            t = math.pi * (k + 0.5) / n
            m.cara([f(*arco[k], 0), f(*arco[k + 1], 0), f(*arco[k + 1], -e), f(*arco[k], -e)], f.dir(-math.cos(t), -math.sin(t), 0), "cantera", [0.8 * c for c in color])
        for s in (-1, 1):
            m.pared([f(s * r, base, 0), f(s * r, base, -e), f(s * r, base + h - r, -e), f(s * r, base + h - r, 0)], f.dir(-s, 0, 0), "cantera", [0.8 * c for c in color])
            if not LEJOS:
                for u in (w - 0.25, r + 0.28):
                    caja(m, f, s * u - 0.2, s * u + 0.2, y0, y1 - 0.5, 0, 0.16, "cantera", color, "uUYD")
        m.pared([f(-r, base, 0), f(r, base, 0), f(r, base, -e), f(-r, base, -e)], (0, 1, 0), "cantera", color)
    if not LEJOS:
        a = (y1 - y0) * 0.3
        torno(m, [(a * 0.62, 0), (a * 0.5, a * 0.25), (a * 0.36, a * 0.8), (a * 0.18, a), (0, a * 1.05)], 8, "hierro", (3.2, 2.6, 1.8), c=(cx, y0 + (y1 - y0) * 0.38, cz))


def torre(m):
    x, z = TORRE
    c = PIEDRA_GRIS
    y = BLANCO_ALTO
    muros(m, rectangulo(x, z, 2.8, 2.8), y, y + 3.6, "sillar", c)
    moldura(m, rectangulo(x, z, 2.8, 2.8), y + 3.6, CORNISA, color=c)
    tapa(m, rectangulo(x, z, 2.85, 2.85), y + 3.72, "cantera", c)
    for i in range(4):
        f = frente(rectangulo(x, z, 2.8, 2.8), i)
        n = 8 if LEJOS else 14
        for k in range(n):
            a, b = (2 * math.pi * q / n for q in (k, k + 1))
            P = lambda g, r, d: f(r * math.cos(g), y + 1.55 + r * math.sin(g), d)
            m.cara([P(a, 0, 0.1), P(a, 0.8, 0.1), P(b, 0.8, 0.1)], f.dir(0, 0, 1), "reloj", uv=[(0.5, 0.5), (0.5 + 0.48 * math.cos(a), 0.5 + 0.48 * math.sin(a)), (0.5 + 0.48 * math.cos(b), 0.5 + 0.48 * math.sin(b))])
            m.cara([P(a, 0.78, 0.18), P(b, 0.78, 0.18), P(b, 1.0, 0.18), P(a, 1.0, 0.18)], f.dir(0, 0, 1), "cantera", c)
            m.cara([P(a, 1.0, 0.18), P(b, 1.0, 0.18), P(b, 1.0, 0), P(a, 1.0, 0)], f.dir(math.cos(a), math.sin(a), 0), "cantera", c)
    y += 3.7
    for w, h, vano in ((2.5, 4.9, 2.0), (2.3, 4.1, 1.75), (2.1, 3.6, 1.5)):
        planta = rectangulo(x, z, w, w)
        cuerpo_campanas(m, x, z, w, y, y + h, vano, c)
        moldura(m, planta, y + h, CORNISA, color=c)
        tapa(m, planta, y + h + 0.12, "cantera", c)
        tapa(m, planta, y + h - 0.6, "cantera", [0.6 * k for k in c], False)
        if w == 2.5:
            balaustrada(m, rectangulo(x, z, 2.3, 2.3), y + 0.35, True, 0.8, 0.32, 5, False, c)
        y += h + 0.1
    # Cupulín encalado con linternilla y cruz.
    torno(m, [(2.0, 0), (2.0, 0.35), (1.85, 0.4), (1.75, 0.95), (1.4, 1.5), (0.8, 1.9), (0.62, 1.95)], 12, "blanco", c=(x, y, z))
    torno(m, [(0.62, 1.95), (0.62, 2.1), (0.45, 2.15), (0.45, 3.1), (0.68, 3.2), (0.68, 3.3), (0.4, 3.6), (0.1, 3.85), (0, 3.9)], 8, "cantera", c, c=(x, y, z))
    cruz(m, x, y + 3.8, z, 2.3)


def cupula(m):
    x, z = DOMO
    y = 18.0
    planta = rectangulo(x, z, 10.2, 10.2)
    muros(m, planta, y, y + 2.6, "sillar")
    moldura(m, planta, y + 2.6, CORNISA)
    tapa(m, planta, y + 2.72, "azotea")
    balaustrada(m, rectangulo(x, z, 9.9, 9.9), y + 2.7, True, paso=0.65, cada=5, azotea=True)
    y += 2.7
    R = 8.7
    c = (x, y, z)
    P12 = 2 * math.pi / 12
    torno(m, [(R + 0.7, 0), (R + 0.7, 0.9), (R + 0.35, 1.05), (R, 1.1), (R, 6.6)], 24, "sillar", c=c, min_n=12)
    torno(m, [(R, 6.6), (R + 0.75, 6.65), (R + 0.75, 7.2), (R + 0.6, 7.25), (R + 0.6, 7.6), (R + 1.1, 8.0), (R + 1.1, 8.25), (R + 0.5, 8.4), (R + 0.5, 9.1), (R + 0.65, 9.15), (R + 0.65, 9.35), (R, 9.5)], 24, "cantera", c=c, min_n=12)
    for k in range(12):
        a = P12 * (k + 0.5)
        n = np.array([math.cos(a), math.sin(a)])
        t = np.array([-n[1], n[0]])
        o = np.array([x, z]) + n * R * math.cos(P12 / 4)
        f = Cara(o - t, o + t, n)
        vano_arco(m, f, 0, y + 1.5, 2.0, 4.4, "vitral", 0.32, 0.3, 0.02, n=8)
        for s in (-1, 1):
            b = P12 * k + s * 0.075
            q = (x + (R + 0.38) * math.cos(b), z + (R + 0.38) * math.sin(b))
            columna(m, q[0], y + 1.05, q[1], 5.6, 0.27, 7, simple=True)
    # Casquete: doce gajos de talavera entre costillas de cantera.
    yb, H, filas = y + 9.4, 10.8, 4 if LEJOS else 7
    fin = math.radians(76)
    per = [(R * math.cos(fin * j / filas) ** 0.92, H * math.sin(fin * j / filas)) for j in range(filas + 1)]
    punto = lambda r, h, a: (x + r * math.cos(a), yb + h, z + r * math.sin(a))
    for k in range(12):
        a0, a1 = P12 * k, P12 * (k + 1)
        am = (a0 + a1) / 2
        for j in range(filas):
            (r0, h0), (r1, h1) = per[j], per[j + 1]
            dr, dh = r1 - r0, h1 - h0
            for s0, s1 in ((0, 0.5), (0.5, 1)):
                b0, b1 = a0 + P12 * s0, a0 + P12 * s1
                m.cara([punto(r0, h0, b0), punto(r0, h0, b1), punto(r1, h1, b1), punto(r1, h1, b0)], (math.cos(am) * dh, -dr, math.sin(am) * dh), "domo",
                       uv=[(s0, j / filas), (s1, j / filas), (s1, (j + 1) / filas), (s0, (j + 1) / filas)])
            # Costilla
            w0, w1 = 0.5 * (r0 / R) + 0.12, 0.5 * (r1 / R) + 0.12
            e, ca, sa = 0.26, math.cos(a0), math.sin(a0)
            Q = lambda r, h, w, d: (x + (r + d) * ca - w * sa, yb + h + d * h / H, z + (r + d) * sa + w * ca)
            m.cara([Q(r0, h0, -w0, e), Q(r0, h0, w0, e), Q(r1, h1, w1, e), Q(r1, h1, -w1, e)], (ca * dh, -dr, sa * dh), "cantera", OSCURA)
            for s in (-1, 1):
                m.cara([Q(r0, h0, s * w0, -0.1), Q(r0, h0, s * w0, e), Q(r1, h1, s * w1, e), Q(r1, h1, s * w1, -0.1)], (-s * sa, 0, s * ca), "cantera", OSCURA)
    # Linternilla
    yl = yb + per[-1][1]
    r = per[-1][0]
    torno(m, [(r + 0.5, -0.5), (r + 0.5, 0.1), (r + 0.15, 0.3), (r + 0.15, 0.8), (r + 0.3, 0.95), (r - 0.1, 1.2), (r - 0.1, 1.6), (1.35, 1.7), (1.35, 5.2)], 12, "cantera", c=(x, yl, z), min_n=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        columna(m, x + 1.72 * math.cos(a), yl + 1.65, z + 1.72 * math.sin(a), 3.5, 0.17, 6, simple=True)
        if not LEJOS:
            a += math.pi / 8
            n = np.array([math.cos(a), math.sin(a)])
            o = np.array([x, z]) + n * 1.32
            vano_arco(m, Cara(o - (-n[1], n[0]), o + (-n[1], n[0]), n), 0, yl + 2.0, 0.6, 2.6, "vitral", 0.1, 0.08, n=5)
    torno(m, [(1.35, 5.1), (2.0, 5.15), (2.0, 5.5), (2.25, 5.7), (2.25, 5.85), (1.75, 5.95), (1.75, 6.15)], 12, "cantera", c=(x, yl, z), min_n=8)
    torno(m, [(1.7, 6.15), (1.6, 6.8), (1.25, 7.5), (0.7, 8.0), (0.3, 8.15)], 12, "liso", (0.95, 0.66, 0.2), c=(x, yl, z), min_n=8)
    torno(m, [(0.3, 8.1), (0.36, 8.3), (0.2, 8.5), (0.32, 8.8), (0.12, 9.1), (0, 9.2)], 6, "cantera", OSCURA, c=(x, yl, z))
    cruz(m, x, yl + 9.1, z, 3.2, g=0.07)
    return yl + 12.3


def cuerpos(m):
    """Nave baja, crucero y nave alta de cantera rosa con sus vitrales."""
    partes = [recorte(p, 1, 13.9, True) for p in PLAZA["santuario"]["partes"]]
    alto = 11.2
    comun = lambda a, b: (abs(a[0] + 10.5) < 0.35 and abs(b[0] + 10.5) < 0.35) and min(a[1], b[1]) > 29 or (abs(a[1] - 13.9) < 0.05 and abs(b[1] - 13.9) < 0.05 and max(a[0], b[0]) < 10.7)
    for poli in partes:
        muros(m, poli, Y_SUELO, alto, "sillar", salta=comun)
        moldura(m, poli, alto, CORNISA, salta=comun)
        moldura(m, poli, 0.9, [(0.0, -3.1), (0.18, -3.1), (0.18, 0), (0, 0.15)], salta=comun)
        tapa(m, poli, alto + 0.1, "azotea")
        balaustrada(m, desplazar(poli, 0.2), alto + 0.1, True, paso=0.85, cada=6, azotea=True, salta=lambda a, b: comun_lejos(a, b))
        for i in range(len(poli)):
            a, b = poli[i], poli[(i + 1) % len(poli)]
            f = frente(poli, i)
            if comun(a, b) or f.largo < 5:
                continue
            # Donde topa con la primaria (x < -10.5, z < 29.7) no hay vanos.
            if max(a[1], b[1]) < 30 and max(a[0], b[0]) < -10:
                continue
            n = max(1, round(f.largo / 5.2))
            for k in range(n):
                u = -f.largo / 2 + f.largo * (k + 0.5) / n
                vano_arco(m, f, u, 3.6, 1.7, 5.2, "vitral", 0.35, 0.22, n=8)
            for k in range(n + 1):
                u = -f.largo / 2 + f.largo * k / n
                u = max(-f.largo / 2 + 0.5, min(f.largo / 2 - 0.5, u))
                caja(m, f, u - 0.45, u + 0.45, 1.0, alto - 0.7, 0, 0.22, color=K.BLANCO, caras="uUD")
    x, z = DOMO
    nave = [[-10.2, 14.0], [6.6, 14.0], [6.6, 31.0], [19.0, 31.0], [19.0, 49.0], [6.6, 49.0], [6.6, 62.5], [-10.2, 62.5], [-10.2, 49.0], [-24.0, 49.0], [-24.0, 31.0], [-10.2, 31.0]]
    muros(m, nave, alto, 18, "sillar")
    moldura(m, nave, 18, CORNISA)
    tapa(m, nave, 18.1, "azotea")
    balaustrada(m, desplazar(nave, 0.2), 18.1, True, paso=0.85, cada=7, azotea=True)
    for i in range(len(nave)):
        f = frente(nave, i)
        if f.largo > 16:
            medio = (f.a + f.b) / 2
            if medio[0] > 15:
                continue
            # Ventana termal de medio punto.
            n, r = (6, 4.3) if LEJOS else (14, 4.3)
            for k in range(n):
                a, b = (math.pi * q / n for q in (k, k + 1))
                P = lambda g, e, d: f(e * math.cos(g), alto + 1.3 + e * math.sin(g), d)
                m.cara([P(a, 0, 0.03), P(a, r, 0.03), P(b, r, 0.03)], f.dir(0, 0, 1), "ventanal", uv=[(0.5, 0.05), (0.5 + 0.48 * math.cos(a), 0.05 + 0.9 * math.sin(a)), (0.5 + 0.48 * math.cos(b), 0.05 + 0.9 * math.sin(b))])
                m.cara([P(a, r, 0.25), P(b, r, 0.25), P(b, r + 0.5, 0.25), P(a, r + 0.5, 0.25)], f.dir(0, 0, 1), "cantera")
                m.cara([P(a, r, 0.25), P(b, r, 0.25), P(b, r, 0), P(a, r, 0)], f.dir(-math.cos(a), -math.sin(a), 0), "cantera", OSCURA)
            for s in (-1, 1):
                caja(m, f, s * 1.5 - 0.22, s * 1.5 + 0.22, alto + 1.3, alto + 1.3 + 3.95, 0, 0.3)
        elif f.largo > 10:
            for s in (-1, 1):
                vano_arco(m, f, s * f.largo * 0.24, alto + 1.4, 1.5, 3.9, "vitral", 0.3, 0.2, n=8)
    # Ábside lateral con su media cúpula de talavera.
    a0, a1 = -math.pi / 2, math.pi / 2
    torno(m, [(5.8, 0), (5.8, 4.6)], 12, "sillar", a0=a0, a1=a1, c=(19.0, alto, 40.0))
    torno(m, [(5.8, 4.6), (6.1, 4.7), (6.1, 4.95), (6.4, 5.2), (6.4, 5.35), (5.4, 5.45)], 12, "cantera", a0=a0, a1=a1, c=(19.0, alto, 40.0))
    torno(m, [(5.4, 5.45), (5.0, 6.7), (3.9, 7.8), (2.2, 8.5), (0, 8.8)], 12, "liso", (0.95, 0.66, 0.2), a0=a0, a1=a1, c=(19.0, alto, 40.0))
    for k in range(7):
        a = a0 + math.pi * (k + 0.5) / 7
        n = np.array([math.cos(a), math.sin(a)])
        o = np.array([19.0, 40.0]) + n * 5.78
        vano_arco(m, Cara(o - (-n[1], n[0]), o + (-n[1], n[0]), n), 0, alto + 0.5, 1.3, 3.7, "vitral", 0.2, 0.16, n=6)


def comun_lejos(a, b):
    return (abs(a[0] + 10.5) < 0.7 and abs(b[0] + 10.5) < 0.7 and min(a[1], b[1]) > 28) or (a[1] < 14.4 and b[1] < 14.4 and max(a[0], b[0]) < 11)


def cerca_de(p, poli, d=0.03):
    p = np.array(p)
    for a, b in zip(poli, poli[1:] + poli[:1]):
        a, b = np.array(a), np.array(b)
        t = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1)
        if np.linalg.norm(a + (b - a) * t - p) < d:
            return True
    return False


def atrio(m):
    """Terraza y escalinata de laja con pasamanos de hierro."""
    pasos = PLAZA["santuario"]["escalones"]
    for k, e in enumerate(pasos):
        for t in e["tris"]:
            partir(m, [(x, e["y"], z) for x, z in t], "piso", 2.9, 12)
        anillo = e["anillo"]
        for a, b in zip(anillo, anillo[1:] + anillo[:1]):
            medio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if k + 1 < len(pasos) and cerca_de(medio, pasos[k + 1]["anillo"]):
                # Aquí no hay un peldaño más abajo: el canto baja hasta el piso.
                n = fuera_de(anillo, a, b)
                y1 = Y_SUELO if k == 0 else e["y"] - 0.5
                m.pared([(a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], e["y"], b[1]), (a[0], e["y"], a[1])], (n[0], 0, n[1]), "cantera" if k == 0 else "piso", K.BLANCO if k == 0 else (0.8, 0.8, 0.8))
                continue
            if k and cerca_de(medio, pasos[k - 1]["anillo"]):
                continue
            n = fuera_de(anillo, a, b)
            y1 = pasos[k + 1]["y"] if k + 1 < len(pasos) else Y_SUELO - 0.8
            m.pared([(a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], e["y"], b[1]), (a[0], e["y"], a[1])], (n[0], 0, n[1]), "piso", (0.8, 0.8, 0.8))
    for r in PLAZA["santuario"]["pasamanos"]:
        x, (z0, y0), (z1, y1) = r["x"], r["postes"][0], r["postes"][-1]
        # Poste sobre poste: arriba en el atrio, abajo en el piso de la plaza, cada uno con su placa.
        linea = lambda alto: [(x, y0 + alto, z0 + 0.22), (x, y0 + alto, z0)] + [(x, y1 + alto, z1), (x, y1 + alto, z1 - 0.2)]
        tubo(m, linea(0.92) + [(x, y1 + 0.78, z1 - 0.24)], 0.03, 4 if LEJOS else 6, "hierro", tapas=True)
        for z, y in r["postes"]:
            arriba = y0 + (y1 - y0) * (z - z0) / (z1 - z0) + 0.92
            tubo(m, [(x, y - 0.05, z), (x, arriba, z)], 0.026, 4, "hierro")
            if not LEJOS:
                torno(m, [(0.075, -0.02), (0.075, 0.015), (0.03, 0.03)], 8, "hierro", c=(x, y, z))
        if not LEJOS:
            tubo(m, [(x, y0 + 0.5, z0), (x, y1 + 0.5, z1)], 0.016, 4, "hierro")


def hacer_santuario():
    m = Malla()
    caja_blanca = [[-10.45, 0.0], [10.45, 0.0], [10.45, 14.2], [-10.45, 14.2]]
    muros(m, caja_blanca, 0.9, BLANCO_ALTO - 0.5, "blanco")
    moldura(m, caja_blanca, 0.9, [(0, -3.1), (0.14, -3.1), (0.14, -0.08), (0, 0.02)], color=PIEDRA_GRIS)
    moldura(m, caja_blanca, BLANCO_ALTO, [(0, -0.5), (0.1, -0.45), (0.1, -0.25), (0.28, -0.1), (0.28, 0.02), (0, 0.06)], color=PIEDRA_GRIS)
    tapa(m, caja_blanca, BLANCO_ALTO + 0.05, "azotea")
    for x, z in [(-10.2 + 3.35 * k, 0.15) for k in range(5)] + [(-10.2, 4.5), (-10.2, 9), (-10.2, 13.6)]:
        caja(m, Cara((x - 1, z), (x + 1, z), (0, -1)), -0.24, 0.24, BLANCO_ALTO, BLANCO_ALTO + 0.6, -0.24, 0.24, color=PIEDRA_GRIS, caras="uUYDd")
        urna(m, x, BLANCO_ALTO + 0.6, z, 1.15, PIEDRA_GRIS, 6)
    f = frente(caja_blanca, 0)
    portada(m, f)
    lado = frente(caja_blanca, 1)  # ventana del costado del atrio
    vano_arco(m, lado, 0, 9.5, 1.6, 2.6, "vitral", 0.25, 0.12, recto=True)
    torre(m)
    cuerpos(m)
    cupula(m)
    atrio(m)
    return m


def colision_santuario():
    m = Malla()
    muros(m, [[-10.5, -0.12], [10.5, -0.12], [10.5, 14.2], [-10.5, 14.2]], Y_SUELO, 12, "hierro")
    for p in PLAZA["santuario"]["partes"]:
        muros(m, desplazar(recorte(p, 1, 13.9, True), 0.2), Y_SUELO, 12, "hierro")
    f = Cara((10.45, 0), (-10.45, 0), (0, -1))
    for s in (-1, 1):
        u = 1.2 + s * 2.42
        caja(m, f, u - 0.52, u + 0.52, -0.2, 3, 0, 0.62, "hierro")
    pasos = PLAZA["santuario"]["escalones"]
    for t in pasos[0]["tris"]:
        m.cara([(x, 0, z) for x, z in t], (0, 1, 0), "hierro")
    for t in PLAZA["santuario"]["rampa"]:
        m.cara(t, (0, 1, 0), "hierro")
    # Cantos verticales: el muro del costado y el final de la escalinata.
    ultimo = PLAZA["santuario"]["borde"]
    for a, b in zip(ultimo, ultimo[1:] + ultimo[:1]):
        n = fuera_de(ultimo, a, b)
        y = [-0.5 * min(distancia(p, pasos[0]["anillo"]), 0.32 * (len(pasos) - 1)) for p in (a, b)]
        m.cara([(a[0], Y_SUELO - 0.8, a[1]), (b[0], Y_SUELO - 0.8, b[1]), (b[0], y[1], b[1]), (a[0], y[0], a[1])], (n[0], 0, n[1]), "hierro")
    return m


def distancia(p, poli):
    p = np.array(p)
    d = 1e9
    for a, b in zip(poli, poli[1:] + poli[:1]):
        a, b = np.array(a), np.array(b)
        t = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1)
        d = min(d, float(np.linalg.norm(a + (b - a) * t - p)))
    return d


# ==================================================================== quiosco-fuente
QP, QR = 1.9, 3.75  # altura y radio de la plataforma
QE = 1.3  # media anchura de la escalera
QF = 6.6  # borde exterior del tazón


def polar(r, a, y):
    """Ángulo 0 = frente (-Z)."""
    return (r * math.sin(a), y, -r * math.cos(a))


def hacer_quiosco():
    m = Malla()
    c = CORAL
    libre = math.asin(QE / QF) + 0.03
    ini = -math.pi / 2 + libre  # torno mide el ángulo desde +X hacia +Z; el frente es -90°
    a0, a1 = ini, ini + 2 * math.pi - 2 * libre
    n = 40
    # Peana, tazón de borde abombado y espejo de agua.
    torno(m, [(QF + 0.22, -0.4), (QF + 0.22, 0.1), (QF, 0.16)], n, "cantera", [0.8 * k for k in c], min_n=16)
    torno(m, [(QF, 0.1), (QF + 0.06, 0.25), (QF + 0.04, 0.5), (QF - 0.12, 0.7), (QF - 0.4, 0.8), (QF - 0.62, 0.74), (QF - 0.7, 0.6), (QF - 0.7, 0.3)], n, "cantera", c, a0, a1, min_n=16)
    torno(m, [(QF - 0.65, 0.58), (QR, 0.58)], n, "agua", K.BLANCO, a0, a1, min_n=16)
    torno(m, [(QF - 0.7, 0.3), (QR + 0.1, 0.3)], n, "azulejo", K.BLANCO, a0, a1, min_n=16)  # fondo, visible por el agua clara
    # Cuerpo: talavera, repisa de cantera que vierte y canto de la plataforma.
    torno(m, [(QR + 0.1, 0.3), (QR + 0.1, 1.1)], n, "azulejo", K.BLANCO, a0, a1, min_n=16)
    torno(m, [(QR + 0.1, 1.05), (QR + 0.45, 1.12), (QR + 0.5, 1.25), (QR + 0.42, 1.3), (QR, 1.22)], n, "cantera", c, a0, a1, min_n=16)
    torno(m, [(QR, 1.2), (QR, 1.72)], n, "azulejo", K.BLANCO, a0, a1, min_n=16)
    torno(m, [(QR, 1.72), (QR + 0.16, 1.74), (QR + 0.16, QP)], n, "cantera", c, min_n=n)
    disco(m, QR + 0.16, QP, n, "piso", c)
    P8 = math.pi / 4
    for k in range(8):
        a = P8 * (k + 0.5)
        x, y, z = polar(3.3, a, QP)
        m.en(x, 0, z, -a)
        caja(m, Cara((1, 0), (-1, 0), (0, -1)), -0.32, 0.32, QP, QP + 1.0, -0.32, 0.32, color=c, caras="uUDdY")
        caja(m, Cara((1, 0), (-1, 0), (0, -1)), -0.37, 0.37, QP + 1.0, QP + 1.1, -0.37, 0.37, color=c, caras="uUDdYy")
        m.en()
        columna(m, x, QP + 1.1, z, 3.45, 0.24, 12, c)
        if k != 7:  # barandal de balaustres entre columnas; el frente queda libre
            p, q = polar(3.3, a + 0.1, 0), polar(3.3, a + P8 - 0.1, 0)
            balaustrada(m, [(p[0], p[2]), (q[0], q[2])], QP, alto=0.95, paso=0.26, cada=99, con_urnas=False, color=c, n=6)
        # Pedestal con urna en el tazón y voluta que lo une a la plataforma.
        x, y, z = polar(QF - 0.55, a, 0)
        m.en(x, 0, z, -a)
        f = Cara((1, 0), (-1, 0), (0, -1))
        caja(m, f, -0.4, 0.4, -0.1, 0.95, -0.42, 0.75, color=c)
        caja(m, f, -0.34, 0.34, 0.95, 2.35, -0.34, 0.34, color=c, caras="uUDd")
        caja(m, f, -0.42, 0.42, 2.35, 2.5, -0.42, 0.42, color=c, caras="uUDdyY")
        urna(m, 0, 2.5, 0, 1.35, c, 10)
        linea = [(0.34, 1.75), (0.7, 1.35), (1.1, 1.3), (1.5, 1.6), (1.95, 2.05), (2.2, 2.05)]
        for (d0, h0), (d1, h1) in zip(linea, linea[1:]):
            for s in (-1, 1):
                m.cara([(s * 0.13, 0.3, d0), (s * 0.13, 0.3, d1), (s * 0.13, h1, d1), (s * 0.13, h0, d0)], (s, 0, 0), "cantera", c)
            m.cara([(-0.13, h0, d0), (0.13, h0, d0), (0.13, h1, d1), (-0.13, h1, d1)], (0, 1, 0), "cantera", c)
        m.en()
    # Escalinata entre dos alfardas de cantera con pasamanos de herrería negra.
    pasos = 12
    z0, z1 = -QF - 0.2, -QR + 0.05
    for k in range(pasos):
        y0, y1 = QP * k / pasos, QP * (k + 1) / pasos
        a, b = z0 + (z1 - z0) * k / pasos, z0 + (z1 - z0) * (k + 1) / pasos
        if not LEJOS:
            m.pared([(-QE, y0, a), (QE, y0, a), (QE, y1, a), (-QE, y1, a)], (0, 0, -1), "piso", [0.8 * v for v in c])
            y1 -= 0.006 if k == pasos - 1 else 0  # el último remata bajo la losa
            m.pared([(-QE, y1, a), (QE, y1, a), (QE, y1, b), (-QE, y1, b)], (0, 1, 0), "piso", c)
    if LEJOS:
        m.pared([(-QE, 0, z0), (QE, 0, z0), (QE, QP, z1), (-QE, QP, z1)], (0, 1, -1), "piso", c)
    for s in (-1, 1):
        x0, x1 = s * QE, s * (QE + 0.28)
        perfil = [(z0, 0.0), (z0, 0.45), (z1, QP + 0.35), (z1, 0.0)]
        for x, h in ((x0, -s), (x1, s)):
            m.cara([(x, y, z) for z, y in perfil], (h, 0, 0), "cantera", c)
        m.pared([(x0, 0.45, z0), (x1, 0.45, z0), (x1, QP + 0.35, z1), (x0, QP + 0.35, z1)], (0, 1, -0.5), "cantera", c)
        m.cara([(x0, -0.1, z0), (x1, -0.1, z0), (x1, 0.45, z0), (x0, 0.45, z0)], (0, 0, -1), "cantera", c)
        x = s * (QE + 0.14)
        yy = lambda t: 0.45 + (QP - 0.1) * t
        zz = lambda t: z0 + (z1 - z0) * t
        tubo(m, [(x, yy(0.03) + 0.62, zz(0.03) - 0.14), (x, yy(0.03) + 0.68, zz(0.03)), (x, yy(0.97) + 0.68, zz(0.97))], 0.03, 5, "hierro", tapas=True)
        for k in range(4 if LEJOS else 13):
            t = 0.03 + 0.94 * k / (3 if LEJOS else 12)
            tubo(m, [(x, yy(t) - 0.04, zz(t)), (x, yy(t) + 0.68, zz(t))], 0.02 if k % 6 == 0 else 0.011, 4, "hierro")
    # Anillo de entablamento, plafón y cubierta de gajos.
    ye = QP + 4.55
    torno(m, [(2.85, 0.35), (2.85, 0), (3.7, 0), (3.7, 0.28), (3.78, 0.3), (3.78, 0.62), (4.05, 0.8), (4.05, 0.92), (4.18, 0.96), (4.18, 1.05), (3.7, 1.12)], n, "cantera", c, c=(0, ye, 0), min_n=16)
    torno(m, [(0, 0.35), (2.86, 0.35)], 24, "liso", (0.4, 0.27, 0.2), c=(0, ye, 0), min_n=16)
    torno(m, [(3.72, 1.1), (2.4, 1.6), (0.35, 2.05)], 24, "liso", (0.92, 0.72, 0.36), c=(0, ye, 0), min_n=16)
    for k in range(8):
        a = P8 * (k + 0.5)
        m.en(0, ye, 0, -a)
        f = Cara((1, 0), (-1, 0), (0, -1))
        for (r0, h0), (r1, h1) in (((3.85, 1.1), (2.4, 1.6)), ((2.4, 1.6), (0.3, 2.05))):
            w = 0.15
            m.cara([(-w, h0 + 0.12, -r0), (w, h0 + 0.12, -r0), (w, h1 + 0.12, -r1), (-w, h1 + 0.12, -r1)], (0, 1, -0.3), "cantera", c)
            for s in (-1, 1):
                m.cara([(s * w, h0 - 0.05, -r0), (s * w, h0 + 0.12, -r0), (s * w, h1 + 0.12, -r1), (s * w, h1 - 0.05, -r1)], (s, 0, 0), "cantera", c)
        caja(m, f, -0.26, 0.26, 1.0, 1.42, 3.45, 3.98, color=c, caras="uUYDd")
        m.en()
    urna(m, 0, ye + 2.0, 0, 1.1, c)
    return m


def prisma(m, planta, y0, y1):
    muros(m, planta, y0, y1, "hierro")
    tapa(m, planta, y1, "hierro")


def anillo(m, r0, r1, y0, y1, n):
    """Anillo macizo cerrado (brocal de una pila)."""
    for k in range(n):
        a, b = (2 * math.pi * q / n for q in (k, k + 1))
        prisma(m, [polar(r, g, 0)[::2] for r, g in ((r0, a), (r1, a), (r1, b), (r0, b))], y0, y1)


def anillo_col(m, r0, r1, y0, y1, n, hueco):
    """Anillo macizo con un hueco al frente."""
    for k in range(n):
        a, b = (hueco + (2 * math.pi - 2 * hueco) * q / n for q in (k, k + 1))
        prisma(m, [polar(r, g, 0)[::2] for r, g in ((r0, a), (r1, a), (r1, b), (r0, b))], y0, y1)


def colision_quiosco():
    m = Malla()
    anillo_col(m, QF - 0.7, QF + 0.06, -0.4, 0.8, 24, 0.26)
    anillo_col(m, QR - 0.3, QF - 0.7, -0.4, 0.3, 16, 0.4)  # fondo de la pila: se puede meter al agua
    prisma(m, [polar(QR + 0.1, 2 * math.pi * k / 24, 0)[::2] for k in range(24)], -0.4, QP)
    z0, z1 = -QF - 0.2, -QR - 0.1  # llega a la altura de la plataforma justo en su canto
    e = -0.2  # arranca bajo la banqueta, sin canto
    paso = (z1 - z0) / QP
    m.cara([(-QE, e, z0 + e * paso), (QE, e, z0 + e * paso), (QE, QP, z1), (-QE, QP, z1)], (0, 1, 0), "hierro")
    for s in (-1, 1):
        prisma(m, [(s * QE, z0), (s * (QE + 0.28), z0), (s * (QE + 0.28), -5.0), (s * QE, -5.0)], -0.4, 1.7)
        prisma(m, [(s * QE, -5.0), (s * (QE + 0.28), -5.0), (s * (QE + 0.28), z1), (s * QE, z1)], -0.4, 2.8)
    for k in range(8):
        a = math.pi / 4 * (k + 0.5)
        for r, g, y1 in ((3.3, 0.36, 6.5), (QF - 0.55, 0.42, 2.5)):
            q = [polar(r, a, 0)[j] for j in (0, 2)]
            prisma(m, [(q[0] + g * 1.2 * math.cos(a + math.pi / 4 * (2 * i + 1)), q[1] + g * 1.2 * math.sin(a + math.pi / 4 * (2 * i + 1))) for i in range(4)], -0.4 if r > 4 else QP, y1)
        if k != 7:
            b = a + math.pi / 4
            prisma(m, [polar(r, g, 0)[::2] for r, g in ((3.15, a), (3.45, a), (3.45, b), (3.15, b))], QP, QP + 1.0)
    prisma(m, [polar(3.9, 2 * math.pi * k / 16, 0)[::2] for k in range(16)], QP + 4.55, QP + 6)
    return m


# ==================================================================== fuentes
def hacer_garza():
    """Fuente de El Fénix: plataforma, tazón lobulado, dos platos acanalados y la garza de bronce."""
    m = Malla()
    c = PIEDRA_GRIS
    torno(m, [(5.0, -0.5), (5.0, 0.16), (4.9, 0.22)], 32, "cantera", c, min_n=32)
    disco(m, 4.9, 0.22, 32, "piso", c)
    lob = lambda a: 1 + 0.13 * abs(math.cos(2 * a)) ** 0.7
    torno(m, [(3.1, 0.2), (3.15, 0.35), (3.0, 0.5), (3.0, 0.72), (3.18, 0.82), (3.12, 0.92), (2.85, 0.92), (2.75, 0.8), (2.75, 0.3)], 32, "cantera", c, c=(0, 0, 0), onda=lob, min_n=16)
    torno(m, [(2.8, 0.7), (0, 0.7)], 32, "agua", onda=lob, min_n=16)
    torno(m, [(2.8, 0.3), (0.75, 0.3)], 32, "azulejo", onda=lob, min_n=16)  # fondo de la pila
    torno(m, [(0.75, 0.5), (0.75, 0.95), (0.5, 1.05), (0.34, 1.3), (0.42, 1.5), (0.3, 1.65), (0.3, 1.8)], 10, "cantera", c)
    for y, r in ((1.75, 1.45), (2.75, 0.75)):
        gajo = lambda a: 1 + 0.045 * math.cos(12 * a)
        torno(m, [(0.25, 0), (r * 0.6, 0.12), (r * 0.93, 0.34), (r, 0.46), (r * 0.96, 0.5), (r * 0.85, 0.42)], 24, "cantera", c, c=(0, y, 0), onda=gajo, min_n=12)
        torno(m, [(r * 0.86, 0.42), (0, 0.42)], 16, "agua", c=(0, y, 0))
        torno(m, [(0.28, 0.4), (0.2, 0.6), (0.24, 0.75), (0.16, 0.95), (0.16, 1.0)], 8, "cantera", c, c=(0, y, 0))
    torno(m, [(0.12, 0), (0.3, 0.12), (0.36, 0.34), (0.28, 0.56), (0.0, 0.68)], 10, "cantera", c, c=(0, 3.7, 0))
    b, y = [4 * k for k in BRONCE], 4.3
    for s in (-1, 1):
        tubo(m, [(s * 0.05, y, 0), (s * 0.05, y + 0.45, 0.02)], 0.018, 4, "liso", BRONCE)
    tubo(m, [(0, y + 0.42, 0.42), (0, y + 0.5, 0.2), (0, y + 0.62, 0), (0, y + 0.8, -0.14), (0, y + 1.0, -0.1), (0, y + 1.2, -0.02), (0, y + 1.38, -0.08), (0, y + 1.42, -0.18), (0, y + 1.38, -0.45)],
         [0.02, 0.1, 0.16, 0.1, 0.05, 0.035, 0.045, 0.045, 0.006], 4 if LEJOS else 7, "liso", BRONCE)
    return m


def colision_garza():
    m = Malla()
    R = [(5.45, -0.1), (5.0, 0.22)]
    for k in range(24):
        a, b = (2 * math.pi * q / 24 for q in (k, k + 1))
        m.cara([polar(r, g, y) for (r, y), g in ((R[0], a), (R[0], b), (R[1], b), (R[1], a))], (0, 1, 0), "hierro")
    tapa(m, [polar(5.0, 2 * math.pi * k / 24, 0)[::2] for k in range(24)], 0.22, "hierro")
    anillo(m, 2.75, 3.35, -0.4, 0.92, 24)  # brocal
    prisma(m, [polar(2.8, 2 * math.pi * k / 24, 0)[::2] for k in range(24)], -0.4, 0.3)  # fondo
    prisma(m, [polar(0.8, 2 * math.pi * k / 8, 0)[::2] for k in range(8)], 0.3, 4)
    for y, r in ((1.85, 1.5), (2.85, 0.82)):  # platos: la cámara no los atraviesa
        prisma(m, [polar(r, 2 * math.pi * k / 10, 0)[::2] for k in range(10)], y, y + 0.42)
    return m


def hacer_bicentenario():
    """Espejo de agua circular con brocal inclinado y surtidores bajos."""
    m = Malla()
    c = (0.66, 0.78, 0.86)
    torno(m, [(5.0, -0.5), (5.0, 0.12), (4.72, 0.5), (4.6, 0.55), (4.2, 0.55), (4.15, 0.5), (4.15, 0.2)], 40, "cantera", c, min_n=20)
    torno(m, [(4.2, 0.4), (0, 0.4)], 32, "agua", min_n=20)
    torno(m, [(4.15, 0.2), (0.6, 0.2)], 32, "azulejo", min_n=20)  # fondo del espejo
    torno(m, [(0.6, 0.2), (0.6, 0.62), (0.5, 0.7), (0, 0.7)], 12, "cantera", [0.6 * k for k in c])
    for k in range(8):
        a = math.pi / 4 * k
        torno(m, [(0.12, 0.3), (0.12, 0.5), (0.05, 0.52), (0.04, 0.6), (0, 0.6)], 6, "hierro", c=(2.4 * math.cos(a), 0, 2.4 * math.sin(a)))
    return m


def colision_bicentenario():
    m = Malla()
    anillo(m, 4.15, 5.0, -0.5, 0.55, 32)  # brocal
    prisma(m, [polar(4.2, 2 * math.pi * k / 32, 0)[::2] for k in range(32)], -0.5, 0.2)  # fondo
    prisma(m, [polar(0.6, 2 * math.pi * k / 12, 0)[::2] for k in range(12)], 0.2, 0.7)
    return m


# ==================================================================== follaje
def icosfera(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    v = [tuple(q.co) for q in bm.verts]
    f = [[q.index for q in c.verts] for c in bm.faces]
    bm.free()
    return v, f


def copa(m, c, radio, sub, semilla, reg="hojas", color=K.BLANCO, caja_=0.0, relieve=0.16, matas=0, talla=0.3):
    """Masa de hojas irregular. `caja_` la acerca a un bloque podado; `matas` son ramilletes que rompen la silueta."""
    al = random.Random(semilla)
    v, f = icosfera(sub)
    pts = []
    for q in v:
        q = np.array(q)
        if caja_:
            cubo = q / np.abs(q).max()
            q = q * (1 - caja_) + (cubo * 0.5 + q * 0.5) * caja_ * 1.12
        k = noise.noise(Vector(q * 1.9) + Vector((semilla * 3.1, 7.7, semilla))) * relieve * 1.6 + noise.noise(Vector(q * 4.5) + Vector((semilla, 1, 2))) * relieve * 0.7
        pts.append(np.array(c) + q * np.array(radio) * (1 + k))
    m.copas.append((m.mundo(c), tuple(r * m.esc for r in radio)))
    bajo, alto = c[1] - radio[1], c[1] + radio[1]

    def tono(y):
        k = np.clip((y - bajo) / (alto - bajo), 0, 1)
        g = 0.5 + 0.75 * k
        return tuple(g * x for x in color)
    mu = METROS[reg]
    for t in f:
        q = [pts[i] for i in t]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        h = np.mean(q, 0) - np.array(c)
        k = int(np.argmax(np.abs(n)))
        e = [i for i in range(3) if i != k]
        w = np.array([[p[i] for i in e] for p in q])
        w = (w - w.min(0)) / np.array(mu)
        w = w / max(1, w.max()) + (1 - np.minimum(w.max(0), 1)) * np.array([al.random(), al.random()])
        m.cara(q, h, reg, tono(np.mean([p[1] for p in q])), w)
    for _ in range(matas if not LEJOS else 0):
        d = np.array([al.gauss(0, 1) for _ in range(3)])
        d /= np.linalg.norm(d)
        i = int(np.argmax([np.dot(d, q) for q in v]))
        p = pts[i] + (pts[al.choice(f[al.randrange(len(f))])] - pts[i]) * 0.0
        n = p - np.array(c)
        n /= np.linalg.norm(n)
        a = np.cross(n, (al.gauss(0, 1), al.gauss(0, 1), al.gauss(0, 1)))
        a /= np.linalg.norm(a) + 1e-9
        b = np.cross(n, a)
        s = talla * al.uniform(0.7, 1.3)
        o = p + a * al.uniform(-0.4, 0.4) * radio[0] * 0.4 + b * al.uniform(-0.4, 0.4) * radio[0] * 0.4 - n * 0.12 * s
        o = np.array(c) + (o - np.array(c)) * 0.97
        # Ramillete tendido sobre la copa, como una teja de hojas: cuatro puntas anchas.
        lado = a * s * 0.75
        punta = o + (n * 0.5 + b * 0.75) * s
        z = [o - lado, o - b * s * 0.3 - n * 0.04, o + lado, punta + lado * al.uniform(-0.35, 0.35)]
        x0, y0 = al.random() * 0.8, al.random() * 0.8
        m.doble(z, n, reg, tuple(al.uniform(0.85, 1.25) * t for t in tono(o[1] + s * 0.2)), [(x0, y0 + 0.07), (x0 + 0.09, y0), (x0 + 0.18, y0 + 0.07), (x0 + 0.09, y0 + 0.18)])


def tronco(m, alto, r, semilla, color=(1.2, 1.2, 1.15), n=7, desvio=0.12):
    al = random.Random(semilla)
    x = z = vx = vz = 0.0
    pts = [(0, -0.3, 0)]
    for k in range(1, 5):  # deriva suave, sin quiebres
        vx, vz = vx * 0.5 + al.uniform(-desvio, desvio), vz * 0.5 + al.uniform(-desvio, desvio)
        x, z = x + vx, z + vz
        pts.append((x, alto * k / 4, z))
    tubo(m, [pts[0], (0, 0.12, 0)] + pts[1:], [r * 1.7, r * 1.25, r, r * 0.9, r * 0.82, r * 0.8], 4 if LEJOS else n, "corteza", color)
    return pts[-1]


def hacer_laurel():
    """Laurel de la India podado: tronco claro y copa densa de cantos redondos."""
    m = Malla()
    p = tronco(m, 1.9, 0.12, 5)
    for k in range(0 if LEJOS else 4):
        a = math.pi / 2 * k + 0.4
        tubo(m, [p, (p[0] + 0.3 * math.cos(a), 2.15, p[2] + 0.3 * math.sin(a)), (p[0] + 0.7 * math.cos(a), 2.6, p[2] + 0.7 * math.sin(a))], [0.08, 0.06, 0.04], 5, "corteza", (1.1, 1.1, 1.05))
    copa(m, (0, 3.0, 0), (1.35, 1.0, 1.35), 2 if LEJOS else 3, 3, caja_=0.55, relieve=0.1, matas=130, talla=0.24)
    return m


def hacer_arbol(semilla):
    """Árbol de calle de copa abierta, en varias masas sobre ramas."""
    m = Malla()
    al = random.Random(semilla)
    p = tronco(m, 2.0, 0.14, semilla, (0.95, 0.9, 0.85), desvio=0.07)
    masas = [((0, 3.75, 0), (1.35, 1.05, 1.35))]
    for k in range(5):
        a = 2 * math.pi * k / 5 + al.uniform(-0.3, 0.3)
        d = al.uniform(0.95, 1.25)
        masas.append(((d * math.cos(a), al.uniform(2.75, 3.4), d * math.sin(a)), (al.uniform(0.8, 1.05), al.uniform(0.65, 0.85), al.uniform(0.8, 1.05))))
    for i, (c, r) in enumerate(masas):
        if i and not LEJOS:
            tubo(m, [p, (p[0] + c[0] * 0.4, 2.4, p[2] + c[2] * 0.4), (c[0] * 0.85, c[1] - 0.1, c[2] * 0.85)], [0.09, 0.07, 0.03], 5, "corteza", (0.9, 0.85, 0.8))
        tono = al.uniform(0.88, 1.12)
        copa(m, c, r, 1 if LEJOS else 2, semilla + i, color=(1.05 * tono, tono, 0.9 * tono), relieve=0.3, matas=52, talla=0.34)
    return m


def hacer_palmera():
    """Palma reina de los prados: tronco anillado y penacho que cae."""
    m = Malla()
    al = random.Random(11)
    H = 5.4
    eje = [(0.0, -0.3, 0), (0, 0.2, 0)] + [(0.22 * (k / 6) ** 2, H * k / 6, 0.1 * (k / 6)) for k in range(1, 7)]
    tubo(m, eje, [0.3, 0.24, 0.19, 0.18, 0.17, 0.165, 0.16, 0.12], 5 if LEJOS else 9, "corteza", (1.0, 0.95, 0.9))
    o = np.array(eje[-1])
    tubo(m, [o, o + np.array((0, 0.7, 0))], [0.12, 0.05], 5, "palma", (0.9, 1.1, 0.8))
    hojas, seg = (8, 4) if LEJOS else (17, 8)
    for h in range(hojas):
        a = 2.39996 * h
        alza = 1.15 - 1.5 * (h / hojas)
        d = np.array((math.cos(a), 0, math.sin(a)))
        lado = np.array((-d[2], 0, d[0]))
        L = al.uniform(2.6, 3.1)
        p, g, linea = o + np.array((0, 0.35, 0)), alza, []
        for k in range(seg + 1):
            linea.append(p)
            p = p + (d * math.cos(g) + np.array((0, math.sin(g), 0))) * L / seg
            g -= 1.75 / seg
        tono = al.uniform(0.75, 1.2)
        for k in range(seg):
            q0, q1 = linea[k], linea[k + 1]
            for s in (-1, 1):
                for e in range(1 if LEJOS else 2):
                    b0, b1 = q0 + (q1 - q0) * e / 2, q0 + (q1 - q0) * ((e + 1.05) / 2 if not LEJOS else 1)
                    t = (k + e / 2 + 0.3) / seg
                    w = 0.75 * math.sin(math.pi * min(0.97, 0.12 + 0.86 * t)) ** 0.7
                    punta = (b0 + b1) / 2 + lado * s * w + np.array((0, -w * 0.55, 0)) + (q1 - q0) * 0.55
                    col = [tono * (0.8 + 0.4 * t) * x for x in (1.05, 1, 0.8)]
                    m.doble([b0, b1, punta], (0, 1, 0), "palma", col, [(0, 0.1 + 0.4 * (e % 2)), (0, 0.4 + 0.4 * (e % 2)), (0.95, 0.25 + 0.4 * (e % 2))])
    return m


def hacer_rosal():
    m = Malla()
    copa(m, (0, 0.42, 0), (0.48, 0.42, 0.48), 1 if LEJOS else 2, 9, "rosas", (1.15, 1.15, 1.15), relieve=0.3, matas=26, talla=0.28)
    return m


# ==================================================================== mobiliario
def hacer_banca():
    """Banca colonial: costados de hierro colado con volutas y tablones de madera."""
    m = Malla()
    A = 0.82
    asiento = [(-0.26, 0.43), (-0.15, 0.415), (-0.04, 0.41), (0.07, 0.415)]
    respaldo = [(0.165, 0.52), (0.2, 0.64), (0.235, 0.76)]
    for z, y in asiento:
        m.caja((-A, y, z - 0.048), (A, y + 0.03, z + 0.048), "madera", eje=0)
    for z, y in respaldo:
        g = 0.28
        q = [(z - 0.014, y - 0.048), (z + 0.016, y - 0.052), (z + 0.016 + g * 0.1, y + 0.044), (z - 0.014 + g * 0.1, y + 0.048)]
        for i, h in enumerate(((0, -1, 0), (0, 0, 1), (0, 1, 0), (0, 0, -1))):
            a, b = q[i], q[(i + 1) % 4]
            m.cara([(-A, a[1], a[0]), (A, a[1], a[0]), (A, b[1], b[0]), (-A, b[1], b[0])], h, "madera", eje=0)
        for s in (-1, 1):
            m.cara([(s * A, y_, z_) for z_, y_ in q], (s, 0, 0), "madera")
    n = 3 if LEJOS else 5
    for s in (-1, 0, 1):
        x = s * 0.74
        if LEJOS and s == 0:
            continue
        pie = [(x, 0, -0.34), (x, 0.12, -0.27), (x, 0.28, -0.3), (x, 0.4, -0.24)]
        atras = [(x, 0, 0.34), (x, 0.14, 0.25), (x, 0.3, 0.16), (x, 0.42, 0.12), (x, 0.6, 0.2), (x, 0.84, 0.28), (x, 0.9, 0.34)]
        tubo(m, pie, 0.022, n, "hierro")
        tubo(m, atras, 0.022, n, "hierro", tapas=True)
        tubo(m, [(x, 0.4, -0.26), (x, 0.39, 0.12)], 0.02, n, "hierro")
        if s and not LEJOS:
            # Descansabrazos en voluta y rosca bajo el asiento.
            tubo(m, [(x, 0.4, -0.26), (x, 0.53, -0.32), (x, 0.64, -0.28), (x, 0.67, -0.15), (x, 0.64, 0.05), (x, 0.66, 0.21)], 0.02, n, "hierro")
            tubo(m, [(x, 0.4 - 0.11 + 0.11 * math.cos(t), 0.13 * math.sin(t) - 0.06) for t in np.linspace(0, 2 * math.pi, 9)], 0.012, 4, "hierro")
            tubo(m, [(x, 0.52 + 0.08 * math.cos(t), -0.12 + 0.08 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8)], 0.012, 4, "hierro")
    if not LEJOS:
        tubo(m, [(-0.74, 0.12, 0.24), (0.74, 0.12, 0.24)], 0.012, 4, "hierro")
        tubo(m, [(-0.74, 0.825, 0.275), (0.74, 0.825, 0.275)], 0.012, 4, "hierro")
        for k in range(7):  # cresta de hierro sobre el respaldo
            u = -0.54 + 0.18 * k
            tubo(m, [(u - 0.09, 0.83, 0.285), (u - 0.045, 0.9, 0.3), (u, 0.925 + (0.05 if k == 3 else 0), 0.305), (u + 0.045, 0.9, 0.3), (u + 0.09, 0.83, 0.285)], 0.011, 4, "hierro")
    return m


ALTO_FAROL = 3.72


def hacer_farola():
    """Farola clásica de poste negro. Solo malla: el vidrio es neutro y no emite."""
    m = Malla()
    torno(m, [(0.24, -0.2), (0.24, 0.1), (0.2, 0.14), (0.2, 0.42), (0.14, 0.5), (0.1, 0.62), (0.12, 0.68), (0.07, 0.78), (0.055, 1.1), (0.07, 1.14), (0.05, 1.2), (0.04, 3.1), (0.07, 3.14), (0.05, 3.2), (0.035, 3.36), (0.1, 3.42), (0.1, 3.46)], 8, "hierro", min_n=6)
    tubo(m, [(-0.32, 3.02, 0), (0.32, 3.02, 0)], 0.016, 4, "hierro", tapas=True)
    if not LEJOS:
        for s in (-1, 1):
            torno(m, [(0, -0.04), (0.035, 0), (0, 0.04)], 5, "hierro", c=(s * 0.33, 3.02, 0))
            tubo(m, [(s * 0.04, 2.72, 0), (s * 0.15, 2.8, 0), (s * 0.2, 2.93, 0), (s * 0.12, 3.01, 0)], 0.012, 4, "hierro")
    y = ALTO_FAROL
    R0, R1, h = 0.13, 0.22, 0.24
    for k in range(6):
        a, b = math.pi / 3 * k, math.pi / 3 * (k + 1)
        t = (a + b) / 2
        P = lambda r, yy, g: (r * math.cos(g), y + yy, r * math.sin(g))
        m.cara([P(R0, -h, a), P(R0, -h, b), P(R1, h, b), P(R1, h, a)], (math.cos(t), -0.15, math.sin(t)), "vidrio")
        if not LEJOS:
            tubo(m, [P(R0 + 0.008, -h, a), P(R1 + 0.008, h, a)], 0.013, 4, "hierro")
    torno(m, [(0.09, -h - 0.03), (R0 + 0.03, -h - 0.02), (R0 + 0.03, -h + 0.015), (0, -h + 0.015)], 6, "hierro", c=(0, y, 0), min_n=6)
    torno(m, [(0, h), (R1 + 0.05, h), (R1 + 0.05, h + 0.035), (0.13, h + 0.17), (0.1, h + 0.18), (0.1, h + 0.25), (0.13, h + 0.26), (0.04, h + 0.34), (0.03, h + 0.4), (0.0, h + 0.5)], 6, "hierro", c=(0, y, 0), min_n=6)
    return m


def hacer_jardinera():
    """Jardinera cuadrada de cantera con cantos biselados."""
    m = Malla()
    L = 0.95

    def ochavo(r, b):
        return [[-r + b, -r], [r - b, -r], [r, -r + b], [r, r - b], [r - b, r], [-r + b, r], [-r, r - b], [-r, -r + b]]
    base = ochavo(L, 0.16)
    capas = [(-0.08, -0.25), (-0.08, 0.08), (-0.14, 0.13), (-0.14, 0.34), (-0.02, 0.4), (0.0, 0.43), (0.0, 0.5), (-0.05, 0.55), (-0.2, 0.55), (-0.23, 0.5)]
    moldura(m, base, 0, capas, color=ROSA)
    tapa(m, desplazar(base, -0.22), 0.5, "pasto", (0.75, 0.65, 0.5))
    if not LEJOS:
        al = random.Random(4)
        for k in range(8):
            a = 2 * math.pi * k / 8
            copa(m, (0.5 * math.cos(a), 0.56, 0.5 * math.sin(a)), (0.19, 0.15, 0.19), 1, k, "rosas" if k % 2 else "hojas", relieve=0.3, matas=4, talla=0.18)
    return m


def col_caja(a, b, rampas=None):
    m = Malla()
    m.caja(a, b, "hierro")
    return m


def col_poste(r, alto, n=6):
    m = Malla()
    prisma(m, [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)], -0.3, alto)
    return m


# ==================================================================== jardín
def hacer_jardin():
    """Seto corrido sobre troncos y prados con guarnición clara (coordenadas relativas al bloque de la plaza)."""
    m = Malla()
    for s, anillo in enumerate(PLAZA["seto"]):
        pts = anillo[::4] if LEJOS else anillo
        poli = [[x, z] for x, _, z in pts]
        suelo = [y for _, y, _ in pts]
        capas = [(-0.35, 2.15), (0.05, 2.4), (0.1, 4.2), (-0.3, 4.62)] if not LEJOS else [(0, 2.2), (0, 4.55)]
        filas = []
        for j, (d, h) in enumerate(capas):
            q = desplazar(poli, d)
            fila = []
            for i, (x, z) in enumerate(q):
                w = Vector((x * 0.8, h * 0.9, z * 0.8))
                k = 0 if LEJOS else 0.16 * noise.noise(w) + 0.1 * noise.noise(w * 2.7)
                n = np.array(fuera_de(poli, poli[i - 1], poli[(i + 1) % len(poli)]))
                fila.append((x + n[0] * k, suelo[i] + h + k * 0.8, z + n[1] * k))
            filas.append(fila)
        tonos = [0.45, 0.62, 1.15, 1.35]
        for i in range(len(pts)):
            k = (i + 1) % len(pts)
            n = fuera_de(poli, poli[i], poli[k])
            # Dentro de la región, lejos de su borde: al alejarse no se cuela el color vecino del atlas.
            paso = math.dist(poli[i], poli[k]) / 2.2
            ancho = min(0.9, 0.9 * paso)
            u0 = 0.05 + (0.9 - ancho) * ((i * 0.618) % 1)  # entre hojas el salto no se nota
            u0, u1 = (0.08, 0.92) if LEJOS else (u0, u0 + ancho)
            for j in range(len(filas) - 1):
                c0, c1 = (tonos[j], tonos[j + 1]) if not LEJOS else (0.8, 0.8)
                v0, v1 = (0.08, 0.92) if LEJOS else [(0.05, 0.15), (0.15, 0.95), (0.05, 0.25)][j]
                ini = len(m.v)
                m.cara([filas[j][i], filas[j][k], filas[j + 1][k], filas[j + 1][i]], (n[0], 0.25, n[1]), "hojas", (c0,) * 3, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
                medio = (filas[j][i][1] + filas[j + 1][i][1]) / 2
                for q in range(ini, len(m.v)):
                    if m.v[q][1] > medio:
                        m.c[q] = (c1 * 1.05, c1, c1 * 0.9)
        for fila, sig, t in ((filas[0], -1, 0.35), (filas[-1], 1, 1.35)):
            poli_, yy = [[p[0], p[2]] for p in fila], [p[1] for p in fila]
            tapa(m, poli_, 0, "hojas", (t * 1.05, t, t * 0.9), sig > 0, yy)
        if not LEJOS:  # brotes en los cantos
            al = random.Random(s)
            for i in range(0, len(pts)):
                a, b = np.array(filas[2][i]), np.array(filas[2][(i + 1) % len(pts)])
                for _ in range(1 if np.linalg.norm(b - a) > 0.7 else 0):
                    o = a + (b - a) * al.random() + np.array((0, al.uniform(-0.2, 0.25), 0))
                    d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
                    q = [o - d * 0.17, o + d * 0.17, o + np.array((0, al.uniform(0.18, 0.34), 0)) + d * al.uniform(-0.1, 0.1)]
                    x0, y0 = al.random() * 0.8, al.random() * 0.8
                    h = fuera_de(poli, poli[i], poli[(i + 1) % len(pts)])
                    m.doble(q, (h[0], 0, h[1]), "hojas", (1.25, 1.2, 1.05), [(x0, y0), (x0 + 0.14, y0), (x0 + 0.07, y0 + 0.14)])
    for i, (x, y, z) in enumerate(PLAZA["troncos"]):
        m.en(x, y, z, i * 1.7)
        tronco(m, 2.5, 0.12, i, (1.35, 1.35, 1.3), n=6, desvio=0.04)
        m.en()
    for anillo in PLAZA["jardines"]:
        poli, yy = [[p[0], p[2]] for p in anillo], [p[1] for p in anillo]
        for d0, h0, d1, h1 in ((0, -0.3, 0, 0.24), (0, 0.24, -0.16, 0.24), (-0.16, 0.24, -0.16, 0.1)):
            a, b = desplazar(poli, d0), desplazar(poli, d1)
            for i in range(len(poli)):
                k = (i + 1) % len(poli)
                n = fuera_de(poli, poli[i], poli[k])
                h = (n[0], 0, n[1]) if d0 == d1 == 0 else ((0, 1, 0) if h0 == h1 else (-n[0], 0, -n[1]))
                m.cara([(a[i][0], yy[i] + h0, a[i][1]), (a[k][0], yy[k] + h0, a[k][1]), (b[k][0], yy[k] + h1, b[k][1]), (b[i][0], yy[i] + h1, b[i][1])], h, "blanco", (0.9, 0.88, 0.84))
        dentro = desplazar(poli, -0.15)
        # Prado con textura repetida: se parte en celdas de 4 m.
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in dentro]]):
            partir(m, [(dentro[i][0], yy[i] + 0.17, dentro[i][1]) for i in t], "pasto", 5.5, 14, (1.5, 1.45, 1.4))
    return m


def disco(m, r, y, n, reg, color=K.BLANCO, corte=2.9):
    """Piso circular con la textura a escala, sin vetas radiales."""
    aro = [(r * math.cos(2 * math.pi * k / n), y, r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, _, z in aro]]):
        partir(m, [aro[i] for i in t], reg, corte, 8, color)


def partir(m, tri, reg, corte, lejos, color=K.BLANCO, nivel=0):
    """Divide un triángulo horizontal hasta que cabe en la región repetible del atlas."""
    a = [np.array(p, float) for p in tri]
    lados = [np.linalg.norm(a[(i + 1) % 3] - a[i]) for i in range(3)]
    i = int(np.argmax(lados))
    if lados[i] > (lejos if LEJOS else corte) and nivel < 8:
        mitad = (a[i] + a[(i + 1) % 3]) / 2
        partir(m, [a[i], mitad, a[(i + 2) % 3]], reg, corte, lejos, color, nivel + 1)
        partir(m, [mitad, a[(i + 1) % 3], a[(i + 2) % 3]], reg, corte, lejos, color, nivel + 1)
        return
    m.cara(a, (0, 1, 0), reg, color)


def colision_jardin():
    m = Malla()
    for i, (x, y, z) in enumerate(PLAZA["troncos"]):
        m.en(x, y, z)
        prisma(m, [(0.16 * math.cos(math.pi / 3 * k), 0.16 * math.sin(math.pi / 3 * k)) for k in range(6)], -0.3, 2.5)
        m.en()
    for anillo in PLAZA["jardines"]:
        poli, yy = [[p[0], p[2]] for p in anillo], [p[1] for p in anillo]
        for i in range(len(poli)):
            k = (i + 1) % len(poli)
            n = fuera_de(poli, poli[i], poli[k])
            a, b = poli[i], poli[k]
            # Rampa baja en la guarnición: se puede pisar el prado sin atorarse.
            m.cara([(a[0] + n[0] * 0.35, yy[i] - 0.08, a[1] + n[1] * 0.35), (b[0] + n[0] * 0.35, yy[k] - 0.08, b[1] + n[1] * 0.35), (b[0], yy[k] + 0.2, b[1]), (a[0], yy[i] + 0.2, a[1])], (n[0], 1, n[1]), "hierro")
        tapa(m, poli, 0.2, "hierro", yy=yy)
    return m


# ==================================================================== abarrotes
TX, TZ, TY = 4.5, 2.65, 3.5  # medio ancho, medio fondo y alto del local
PUERTA = (1.1, 2.8)
MURO_T = 0.4


def letrero(m):
    """Tabla pintada sobre el marco, del lado del corredor. Letras de malla: se leen limpias y no brillan."""
    z = -TZ - MURO_T - 0.02
    y0, y1, w = 3.1, 3.52, 1.2
    m.caja((-w, y0, z - 0.045), (w, y1, z), "madera", (0.5, 0.62, 0.5), caras="xXyYz", eje=0)
    for a, b, c, d in ((-w, w, y0, y0 + 0.03), (-w, w, y1 - 0.03, y1)):
        m.caja((a, c, z - 0.06), (b, d, z - 0.045), "madera", (1.1, 0.9, 0.7), caras="xXyYz", eje=0)
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = "ABARROTES"
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size, cu.space_character, cu.resolution_u = 0.3, 1.12, 3
    try:
        cu.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Georgia Bold.ttf")
    except RuntimeError:
        pass
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in me.polygons:
        # Quien lo lee mira hacia +Z: su derecha es -X.
        m.cara([(-me.vertices[i].co.x, (y0 + y1) / 2 + me.vertices[i].co.y, z - 0.048) for i in p.vertices], (0, 0, -1), "liso", (0.95, 0.85, 0.62), uv=[(0.3, 0.3)] * len(p.vertices))
    bpy.data.objects.remove(ob, do_unlink=True)


def anaquel(m, f, ancho, alto, fondo, repisas=4):
    """Estante de madera con el surtido pintado al fondo y cajas ligeras delante."""
    al = random.Random(int(ancho * 10))
    h = ancho / 2
    for u in (-h, 0, h - 0.04):
        caja(m, f, u, u + 0.04, 0, alto, 0, fondo, "madera", (1, 0.95, 0.9), "uUD")
    for k in range(repisas + 1):
        y = 0.1 + (alto - 0.14) * k / repisas
        caja(m, f, -h, h, y, y + 0.04, 0, fondo, "madera", (1, 0.95, 0.9), "yYD")
    piezas = max(1, round(ancho / 2.0))
    for i in range(piezas):
        a, b = -h + ancho * i / piezas, -h + ancho * (i + 1) / piezas
        m.cara([f(a, 0.1, fondo * 0.55), f(b, 0.1, fondo * 0.55), f(b, alto, fondo * 0.55), f(a, alto, fondo * 0.55)], f.dir(0, 0, 1), "productos", (0.95, 0.95, 0.95), [(0, 0), (1, 0), (1, 1), (0, 1)] if i % 2 == 0 else [(1, 0), (0, 0), (0, 1), (1, 1)])
    tintas = ((0.7, 0.2, 0.12), (0.85, 0.65, 0.25), (0.25, 0.4, 0.62), (0.75, 0.6, 0.42), (0.3, 0.5, 0.3))
    for k in range(repisas):
        y = 0.14 + (alto - 0.14) * k / repisas
        for _ in range(int(ancho * 0.8)):
            u, w, t = al.uniform(-h + 0.2, h - 0.3), al.uniform(0.08, 0.14), al.uniform(0.15, 0.3)
            caja(m, f, u - w, u + w, y, y + t, fondo * 0.5, fondo * 0.92, "liso", al.choice(tintas), "uUYD")


def hacer_tienda():
    m = Malla()
    crema, guarda = (0.95, 0.86, 0.66), (0.35, 0.5, 0.42)
    sala = [[-TX, -TZ], [TX, -TZ], [TX, TZ], [-TX, TZ]]
    for i in range(4):
        a, b = sala[i], sala[(i + 1) % 4]
        n = -fuera_de(sala, a, b)
        f = Cara(a, b, n)
        h = f.largo / 2
        tramos = [(-h, -PUERTA[0]), (PUERTA[0], h)] if i == 0 else [(-h, h)]
        for u0, u1 in tramos:
            for y0, y1, c in ((0, 1.1, guarda), (1.1, 1.16, (0.3, 0.2, 0.12)), (1.16, TY, crema)):
                m.pared([f(u0, y0, 0), f(u1, y0, 0), f(u1, y1, 0), f(u0, y1, 0)], f.dir(0, 0, 1), "blanco", c)
        if i == 0:
            m.pared([f(-PUERTA[0], PUERTA[1], 0), f(PUERTA[0], PUERTA[1], 0), f(PUERTA[0], TY, 0), f(-PUERTA[0], TY, 0)], f.dir(0, 0, 1), "blanco", crema)
    for i in range(3):
        for j in range(2):
            x0, x1 = -TX + 3 * i, -TX + 3 * (i + 1)
            z0, z1 = -TZ + TZ * j, -TZ + TZ * (j + 1)
            m.cara([(x0, 0.0, z0), (x1, 0.0, z0), (x1, 0.0, z1), (x0, 0.0, z1)], (0, 1, 0), "piso", (1.05, 0.95, 0.85))
            m.cara([(x0, TY, z0), (x1, TY, z0), (x1, TY, z1), (x0, TY, z1)], (0, -1, 0), "madera", (0.8, 0.75, 0.7), eje=2)
    for k in range(6):
        x = -TX + 9 * (k + 0.5) / 6
        m.caja((x - 0.07, TY - 0.18, -TZ), (x + 0.07, TY, TZ), "madera", (0.7, 0.65, 0.6), caras="xXy", eje=2)
    # Mostrador con vitrina baja; detrás y a los lados, estantes.
    m.caja((-2.6, 0, 0.95), (2.6, 0.94, 1.5), "madera", (0.9, 0.85, 0.8), caras="xXzZ", eje=0)
    m.caja((-2.68, 0.94, 0.87), (2.68, 1.0, 1.56), "madera", (1.5, 1.35, 1.2), eje=0)
    for k in range(5):
        x = -2.08 + 1.04 * k
        m.caja((x - 0.42, 0.14, 0.925), (x + 0.42, 0.8, 0.95), "madera", (1.15, 1.05, 0.95), caras="xXyYz", eje=0)
    m.caja((1.5, 1.0, 1.0), (2.2, 1.28, 1.4), "vidrio", (0.75, 0.85, 0.85))
    m.caja((-2.2, 1.0, 1.05), (-1.85, 1.2, 1.35), "hierro", (3, 3, 3))
    anaquel(m, Cara((-4.1, TZ), (4.1, TZ), (0, -1)), 8.2, 2.4, 0.42)
    for s in (-1, 1):
        anaquel(m, Cara((s * TX, -2.1), (s * TX, 0.6), (-s, 0)), 2.7, 1.9, 0.4, 3)
    # Huacales de fruta y costales junto a la entrada.
    for x, z, c in ((-2.5, -2.2, (0.85, 0.42, 0.08)), (-1.75, -2.2, (0.45, 0.55, 0.15)), (2.3, -2.2, (0.7, 0.12, 0.08))):
        m.caja((x - 0.33, 0, z - 0.25), (x + 0.33, 0.34, z + 0.25), "madera", (1.6, 1.45, 1.2), caras="xXzZ", eje=0)
        m.cara([(x - 0.31, 0.3, z - 0.23), (x + 0.31, 0.3, z - 0.23), (x + 0.31, 0.3, z + 0.23), (x - 0.31, 0.3, z + 0.23)], (0, 1, 0), "liso", [0.4 * k for k in c])
        for i in range(3):
            for j in range(2):
                torno(m, [(0.06, 0), (0.1, 0.08), (0.06, 0.16), (0, 0.18)], 6, "liso", c, c=(x - 0.2 + 0.2 * i, 0.27, z - 0.11 + 0.22 * j))
    for x in (3.05, 3.5):
        torno(m, [(0.2, 0), (0.25, 0.2), (0.23, 0.5), (0.12, 0.62), (0, 0.6)], 8, "liso", (0.8, 0.7, 0.5), c=(x, 0, -2.25))
    letrero(m)
    return m


def colision_tienda():
    m = Malla()
    g = 0.25
    m.caja((-TX - g, -0.3, -TZ), (-TX, TY, TZ), "hierro")
    m.caja((TX, -0.3, -TZ), (TX + g, TY, TZ), "hierro")
    m.caja((-TX - g, -0.3, TZ), (TX + g, TY, TZ + g), "hierro")
    for s in (-1, 1):
        a, b = sorted((s * PUERTA[0], s * (TX + g)))
        m.caja((a, -0.3, -TZ - 0.1), (b, TY, -TZ), "hierro")
        m.caja((min(s * TX, s * (TX - 0.4)), 0, -2.1), (max(s * TX, s * (TX - 0.4)), 1.9, 0.6), "hierro")
    m.caja((-PUERTA[0], PUERTA[1], -TZ - 0.1), (PUERTA[0], TY, -TZ), "hierro")
    m.caja((-TX, TY, -TZ), (TX, TY + 0.2, TZ), "hierro")
    m.cara([(-TX, 0, -TZ - MURO_T), (TX, 0, -TZ - MURO_T), (TX, 0, TZ), (-TX, 0, TZ)], (0, 1, 0), "hierro")
    m.caja((-2.68, 0, 0.87), (2.68, 1.0, 1.56), "hierro")
    m.caja((-4.1, 0, TZ - 0.42), (4.1, 2.4, TZ), "hierro")
    m.caja((-2.85, 0, -2.47), (-1.4, 0.4, -1.95), "hierro")
    m.caja((1.95, 0, -2.5), (3.75, 0.5, -1.95), "hierro")
    return m


# ==================================================================== exportación
def exportar(archivo, piezas, material):
    """piezas: [(nombre, crear, colisión o None)]. Cada una sale como <nombre>, <nombre>Lejos y <nombre>Colision.
    El interior de abarrotes no lleva «Lejos»: se oculta a distancia."""
    global LEJOS
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for nombre, crear, col in piezas:
        cuenta = []
        for LEJOS in (False,) if nombre == "Abarrotes" else (False, True):
            ob = crear().objeto(nombre + ("Lejos" if LEJOS else ""), material)
            cuenta.append(len(ob.data.polygons))
        LEJOS = False
        tcol = len(col.objeto(nombre + "Colision-colonly").data.polygons) if col else 0
        print(f"KIT {archivo} / {nombre}: {cuenta[0]} triángulos, {cuenta[-1]} de lejos, {tcol} de colisión")
    bpy.ops.export_scene.gltf(filepath=os.path.join(K.SALIDA, archivo + ".glb"), export_format="GLB", export_yup=True, export_apply=True,
                              export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_image_format="NONE")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    solo = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    K.hacer_piezas = hacer_piezas
    original = K.guardar_imagen
    K.guardar_imagen = lambda nombre, datos, color: original(nombre.replace("portales_", "plaza_"), datos, color)
    material = K.crear_material(K.hornear_atlas())
    material.name = "PlazaAtlas"
    kits = {
        "santuario_la_piedad": [("Santuario", hacer_santuario, colision_santuario)],
        "plaza_kiosco_fuente": [("KioscoFuente", hacer_quiosco, colision_quiosco)],
        "plaza_fuentes_garza": [("FuenteGarza", hacer_garza, colision_garza)],
        "plaza_fuentes_bicentenario": [("FuenteBicentenario", hacer_bicentenario, colision_bicentenario)],
        "plaza_jardin": [("Jardin", hacer_jardin, colision_jardin)],
        "plaza_mobiliario_kit": [
            ("Banca", hacer_banca, lambda: col_caja((-0.85, -0.2, -0.34), (0.85, 0.9, 0.34))), ("Farola", hacer_farola, lambda: col_poste(0.2, 3.2)),
            ("Jardinera", hacer_jardinera, lambda: col_caja((-0.95, -0.3, -0.95), (0.95, 0.55, 0.95))), ("Laurel", hacer_laurel, lambda: col_poste(0.17, 2.2)),
            ("ArbolA", lambda: hacer_arbol(21), lambda: col_poste(0.2, 2.3)), ("ArbolB", lambda: hacer_arbol(58), lambda: col_poste(0.2, 2.3)),
            ("Palmera", hacer_palmera, lambda: col_poste(0.24, 5.0)), ("Rosal", hacer_rosal, None)],
        "abarrotes_interior": [("Abarrotes", hacer_tienda, colision_tienda)],
    }
    for archivo, piezas in kits.items():
        if not solo or archivo in solo:
            exportar(archivo, [(n, c, k() if k else None) for n, c, k in piezas], material)


if __name__ == "__main__":
    main()
