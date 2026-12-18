"""Biblioteca común de las calles del Centro: texturas PBR de 2048 px y piezas de fachada.

La importan los tools/build_calle_<nombre>.py. Las texturas son las mismas para todas las calles
(assets/models/streets/calles_*.png): un atlas de muros y seis que se repiten cada 5 m (adoquín, losa, explanada, mampostería, sillería y asfalto).
Ejes de Godot: frente -Z. En una fachada, u = a la derecha de quien la mira, y = arriba, d = hacia la calle.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_plaza_santuario_kit as P
from build_portales_kit import Pieza, junta, piedra, ruido, suave
import rotulos_kit
from rotulos_kit import cartel, letras, placa

K = P.K
CALLES = os.path.join(K.RAIZ, "assets", "models", "streets")
PLAZA_REG = dict(K.REG)
REG_MUROS = {
    "estuco": (0, 0, 1024, 1024), "cantera": (1024, 0, 512, 512), "cortina": (1536, 0, 512, 512),
    "loseta_negra": (1024, 512, 256, 256), "mosaico": (1280, 512, 256, 256), "tablas": (1536, 512, 256, 512), "puerta_metal": (1792, 512, 256, 512),
    "lona": (1024, 768, 256, 256), "vidrio": (1280, 768, 256, 256),
    "textil": (0, 1024, 512, 256), "cartel_a": (0, 1280, 256, 384), "cartel_b": (256, 1280, 256, 384), "azulejo": (0, 1664, 256, 256), "agua": (256, 1664, 256, 256),
    "liso": (0, 1920, 128, 128), "hierro": (128, 1920, 128, 128), "medidor": (256, 1920, 128, 128), "aluminio": (384, 1920, 128, 128),
    "aplanado": (512, 1024, 512, 512), "golosinas": (1024, 1024, 512, 512), "concreto": (1536, 1024, 512, 512), "hojas": (512, 1536, 512, 512),
    "azotea": (1024, 1536, 512, 512), "corteza": (1536, 1536, 128, 256), "telefono": (1664, 1536, 256, 384),
    "friso": (1920, 1536, 128, 512), "celosia": (1664, 1920, 128, 128), "persiana": (1536, 1792, 128, 256),
}
METROS_MUROS = {"estuco": (4, 4), "cantera": (2, 2), "cortina": (2, 2), "loseta_negra": (0.9, 0.9), "mosaico": (1.6, 1.6), "tablas": (1.2, 2.4), "puerta_metal": (1.2, 2.4),
                "lona": (2, 2), "vidrio": (2, 2), "textil": (2, 1), "cartel_a": (1, 1.5), "cartel_b": (1, 1.5), "azulejo": (0.8, 0.8), "agua": (3, 3), "liso": (2, 2),
                "hierro": (2, 2), "medidor": (1, 1), "aluminio": (2, 2), "aplanado": (3, 3), "golosinas": (2, 2), "concreto": (3, 3), "hojas": (2.2, 2.2), "azotea": (5, 5),
                "corteza": (0.8, 1.6), "telefono": (1, 1.5), "friso": (0.5, 2), "celosia": (0.8, 0.8), "persiana": (1, 2)}
SUELO_M = 5.0  # metros que cubre cada textura de suelo
BLANCO = (1, 1, 1)


# ==================================================================== texturas
def piezas_muros():
    t = []
    # De la plaza se reaprovechan las hojas, la corteza y el agua.
    K.REG.clear()
    K.REG.update(PLAZA_REG)
    prestadas = {}
    for nombre, p in zip(["cantera", "sillar", "blanco", "pasto", "piso", "azotea", "domo", "vitral", "ventanal", "puerta", "azulejo", "agua", "productos", "madera", "hierro", "corteza", "reloj", "hojas"], P.hacer_piezas()):
        prestadas[nombre] = p
    K.REG.clear()
    K.REG.update(REG_MUROS)
    for nombre in ("agua", "corteza", "hojas"):
        p = prestadas[nombre]
        p.x, p.y = REG_MUROS[nombre][:2]
        t.append(p)
    K.rng = np.random.default_rng(1809)

    # Muro encalado: solo llana, grano y un cambio de tono muy suave. Nada que se reconozca al repetirse cada
    # 4 m: la humedad, la salpicadura y la pintura caída las pone el shader según la altura del muro.
    # Las llamadas a ruido() son las de siempre, en el mismo orden: así no cambia el azar de las demás regiones.
    p = Pieza("estuco", (0.93, 0.925, 0.91), 0.88)
    s = (p.h, p.w)
    p.tono(1 + 0.035 * ruido(*s, 1.7) + 0.05 * ruido(*s, 0.5))
    p.a += 5.5 * ruido(*s, 1.5) + 1.2 * ruido(*s, 0.6)
    p.mezcla((0.8, 0.77, 0.71), suave(0.1, 0.9, ruido(*s, 1.35)) * 0.16)
    p.mezcla((0.6, 0.57, 0.52), suave(0.2, 0.9, ruido(*s, 1.0, (9, 1))) * 0.1)
    resane = suave(0.3, 0.42, ruido(*s, 1.25))  # capas de pintura: apenas cambia el brillo y 1 mm de canto
    p.tono(1 - 0.025 * resane)
    p.a += 0.7 * resane
    p.r -= 0.05 * resane
    grieta = (1 - suave(0.0, 0.004, np.abs(ruido(*s, 1.5)))) * suave(0.25, 0.5, ruido(*s, 1.8))
    p.tono(1 - 0.22 * grieta)
    p.a -= 1.5 * grieta
    t.append(p)

    p = Pieza("cantera", (0.63, 0.49, 0.43), 0.84)
    piedra(p, 2.0)
    cincel = np.sin(2 * np.pi * (p.u + 3 * ruido(p.h, p.w, 1.4) * 6) / 8) * suave(-0.2, 0.4, ruido(p.h, p.w, 1.6))
    p.a += 0.7 * cincel
    t.append(p)

    # Cortina de lámina troquelada: 26 tablillas en 2 m.
    p = Pieza("cortina", (0.76, 0.755, 0.73), 0.5)
    s = (p.h, p.w)
    f = (p.v * 26 / p.h) % 1
    tablilla = np.clip(np.sin(np.pi * np.clip(f / 0.82, 0, 1)), 0, 1) ** 0.55
    p.a += 7.5 * tablilla + 0.8 * ruido(*s, 1.4)
    p.tono(0.78 + 0.24 * tablilla + 0.05 * ruido(*s, 1.4))
    p.o *= 0.6 + 0.4 * tablilla
    p.m += 0.18
    mugre = suave(0.1, 0.7, ruido(*s, 1.0, (5, 1)))
    p.mezcla((0.42, 0.38, 0.33), mugre * 0.3)
    oxido = suave(0.36, 0.6, ruido(*s, 1.2)) * (1 - 0.6 * tablilla)
    p.mezcla((0.36, 0.2, 0.11), oxido * 0.7)
    p.r += 0.25 * oxido + 0.1 * mugre
    t.append(p)

    p = Pieza("loseta_negra", (0.055, 0.054, 0.056), 0.2)
    q = 128
    p.tono(1 + 0.5 * ruido(p.h, p.w, 0.9) + K.rng.uniform(-0.15, 0.15, (2, 2))[(p.v // q).astype(int), (p.u // q).astype(int)])
    d = np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2))
    junta(p, d, 3.5, 4)
    p.r += 0.5 * (1 - suave(1, 4, d))
    t.append(p)

    p = Pieza("mosaico", (0.66, 0.6, 0.52), 0.34)
    q = 64
    p.tono(1 + 0.1 * ruido(p.h, p.w, 1.2) + K.rng.uniform(-0.07, 0.07, (4, 4))[(p.v // q).astype(int), (p.u // q).astype(int)])
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)), 2.2, 2)
    p.mezcla((0.4, 0.36, 0.3), suave(0.1, 0.7, ruido(p.h, p.w, 1.5)) * 0.35)
    t.append(p)

    # Puerta de tablones pintada; neutra para teñirla.
    p = Pieza("tablas", (0.8, 0.79, 0.77), 0.66)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (0.12, 1))
    p.tono(1 + 0.16 * veta)
    p.a += 2.2 * veta
    q = p.w / 4
    junta(p, np.abs((p.u + q / 2) % q - q / 2), 3, 5)
    gastado = suave(0.3, 0.45, ruido(*s, 1.2, (0.4, 1)) + 0.25 * suave(0.75, 1, p.v / p.h))
    p.mezcla((0.4, 0.32, 0.25), gastado * 0.75)
    p.a -= 1.5 * gastado
    for y in (70, 440):
        z = p.rect(-9, y, 999, y + 34, 2)
        p.a += 5 * z
        p.o *= 1 - 0.3 * (p.rect(-9, y - 5, 999, y + 39, 4) - z)
    t.append(p)

    # Puerta de herrería con tableros de lámina y vidrio esmerilado arriba.
    p = Pieza("puerta_metal", (0.5, 0.5, 0.5), 0.55)
    s = (p.h, p.w)
    p.tono(1 + 0.12 * ruido(*s, 1.3))
    for hoja in (0, 1):
        x0 = 6 + hoja * 124
        for i, (y0, y1) in enumerate(((14, 118), (132, 244), (258, 370), (384, 498))):
            m1 = p.rect(x0 + 12, y0, x0 + 108, y1, 3)
            p.a -= 6 * m1
            p.o *= 1 - 0.4 * (m1 - p.rect(x0 + 18, y0 + 6, x0 + 102, y1 - 6, 6))
            if i < 2:
                p.mezcla((0.62, 0.66, 0.66), m1 * 0.75)
                p.r = p.r * (1 - m1) + 0.25 * m1
            else:
                p.a += 5 * p.rect(x0 + 26, y0 + 14, x0 + 94, y1 - 14, 12)
    junta(p, np.abs(p.u - 128), 3, 6)
    p.mezcla((0.33, 0.2, 0.12), suave(0.35, 0.6, ruido(*s, 1.2) + 0.35 * suave(0.85, 1, p.v / p.h)) * 0.6)
    chapa = np.clip(9 - np.hypot(p.u - 112, p.v - 250), 0, 1)
    p.mezcla((0.1, 0.1, 0.1), chapa)
    p.a += 4 * chapa
    t.append(p)

    p = Pieza("lona", (0.86, 0.86, 0.85), 0.8)
    s = (p.h, p.w)
    p.a += 0.5 * ruido(*s, 0.4) + 8 * ruido(*s, 1.9, (1, 3))
    p.tono(1 + 0.1 * ruido(*s, 1.6, (1, 3)))
    p.mezcla((0.45, 0.43, 0.38), suave(0.1, 0.7, ruido(*s, 1.1, (6, 1))) * 0.3)
    t.append(p)

    p = Pieza("vidrio", (0.1, 0.125, 0.14), 0.07)
    s = (p.h, p.w)
    p.mezcla((0.4, 0.48, 0.54), suave(-0.4, 0.7, ruido(*s, 2.2, (1, 2)) + 0.35 - 0.6 * p.v / p.h) * 0.55)
    p.r += 0.18 * suave(0, 0.8, ruido(*s, 1.3))
    t.append(p)

    # Ocho telas de 64 px de ancho: sarapes, cuadros, rayas y lisos.
    p = Pieza("textil", (0.5, 0.5, 0.5), 0.95)
    fr = p.v / p.h
    paletas = (((0.5, 0.05, 0.04), (0.75, 0.55, 0.06), (0.05, 0.28, 0.09), (0.03, 0.03, 0.03)), ((0.25, 0.08, 0.35), (0.1, 0.16, 0.45), (0.6, 0.3, 0.1), (0.55, 0.5, 0.4)),
               ((0.05, 0.05, 0.055),) * 2, ((0.75, 0.73, 0.68), (0.05, 0.08, 0.2)), ((0.6, 0.09, 0.07),) * 2, ((0.72, 0.16, 0.36),) * 2, ((0.07, 0.3, 0.14), (0.75, 0.6, 0.1)), ((0.78, 0.74, 0.66), (0.45, 0.4, 0.32)))
    for k, pal in enumerate(paletas):
        z = ((p.u // 64) == k) * 1.0
        franjas = np.repeat(K.rng.integers(0, len(pal), 40), 7)[:p.h][p.v]
        p.mezcla(0.5 * np.ones(3), z)
        p.c = np.where(z[..., None] > 0, np.array(pal)[franjas], p.c)
    cuadro = ((p.u // 8 + p.v // 8) % 2) * ((p.u // 64) == 2)
    p.mezcla((0.75, 0.74, 0.7), cuadro * (np.sin(fr * 25) > -0.2) * 0.9)
    p.a += 1.2 * np.sin(p.v * np.pi / 1.5) + 14 * ruido(p.h, p.w, 1.6, (0.3, 3))
    p.tono(1 + 0.5 * ruido(p.h, p.w, 1.5, (0.3, 3)))
    t.append(p)

    # Carteles inventados: una figura en contraluz y bloques de texto.
    for nombre, fondo, tinta, acento, sem in (("cartel_a", (0.62, 0.6, 0.55), (0.07, 0.07, 0.07), (0.3, 0.3, 0.3), 3), ("cartel_b", (0.74, 0.68, 0.55), (0.12, 0.08, 0.06), (0.55, 0.1, 0.07), 9)):
        p = Pieza(nombre, fondo, 0.6)
        al = random.Random(sem)
        p.mezcla(acento, p.rect(14, 14, 242, 200, 2) * 0.8)
        for x, r in ((92, 34), (164, 30)):
            p.mezcla(tinta, np.clip(r - np.hypot(p.u - x, (p.v - 90) * 0.8), 0, 1))
            p.mezcla(tinta, np.clip(1 - ((p.u - x) / (r * 1.7)) ** 2 - ((p.v - 205) / 78) ** 2, 0, 1) * 6 * (p.v < 200))
        for y in range(214, 366, 21):
            x = 20
            while x < 230:
                w = al.randint(14, 52)
                p.mezcla(tinta if y > 250 else acento, p.rect(x, y, min(x + w, 238), y + (14 if y < 250 else 8), 1.2) * 0.9)
                x += w + 8
        p.mezcla(fondo, (1 - p.rect(5, 5, p.w - 5, p.h - 5, 1)))
        p.tono(1 + 0.12 * ruido(p.h, p.w, 1.5))
        p.a += 3 * ruido(p.h, p.w, 1.7)
        t.append(p)

    p = Pieza("azulejo", (0.1, 0.3, 0.52), 0.15)
    q = 16
    p.tono(K.rng.uniform(0.7, 1.35, (16, 16))[(p.v // q).astype(int), (p.u // q).astype(int)])
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)), 1.4, 1.2)
    t.append(p)

    p = Pieza("liso", (0.85, 0.85, 0.85), 0.7)
    p.tono(1 + 0.06 * ruido(p.h, p.w, 1.2))
    t.append(p)
    p = Pieza("hierro", (0.045, 0.046, 0.048), 0.55)
    p.tono(1 + 0.3 * ruido(p.h, p.w, 0.8))
    p.a += 0.8 * ruido(p.h, p.w, 0.8)
    p.m += 0.2
    t.append(p)
    p = Pieza("aluminio", (0.6, 0.61, 0.62), 0.38)
    p.tono(1 + 0.1 * ruido(p.h, p.w, 1.0, (1, 8)))
    p.m += 0.5
    t.append(p)

    p = Pieza("medidor", (0.5, 0.52, 0.53), 0.3)
    d = np.hypot(p.u - 64, p.v - 64)
    p.mezcla((0.16, 0.18, 0.19), np.clip(52 - d, 0, 1) * 0.8)
    p.mezcla((0.78, 0.78, 0.74), p.rect(36, 40, 92, 62, 1.5))
    p.mezcla((0.05, 0.05, 0.05), p.rect(42, 45, 86, 56, 1) * ((p.u // 9) % 2))
    p.mezcla((0.6, 0.6, 0.57), p.rect(40, 72, 88, 88, 1.5) * 0.7)
    p.a += 5 * (np.clip(60 - d, 0, 1) - np.clip(50 - d, 0, 1))
    t.append(p)

    # Aplanado viejo: mortero con tabique asomando.
    p = Pieza("aplanado", (0.55, 0.5, 0.44), 0.95)
    s = (p.h, p.w)
    p.tono(1 + 0.2 * ruido(*s, 1.3) + 0.16 * ruido(*s, 0.4))
    p.a += 3 * ruido(*s, 1.0)
    fila = (p.v // 16).astype(int)
    corr = (p.u + (fila % 2) * 24) % p.w
    roto = suave(0.2, 0.26, ruido(*s, 1.4))
    ladrillo = suave(1, 3, np.minimum(np.abs((p.v + 8) % 16 - 8), np.abs((corr + 24) % 48 - 24)))
    p.mezcla((0.45, 0.24, 0.16), roto * ladrillo)
    p.a += roto * (3 * ladrillo - 5)
    t.append(p)

    p = Pieza("golosinas", (0.08, 0.06, 0.07), 0.55)
    al = random.Random(5)
    tintas = ((0.75, 0.1, 0.12), (0.85, 0.65, 0.1), (0.15, 0.45, 0.7), (0.8, 0.3, 0.5), (0.3, 0.6, 0.2), (0.85, 0.82, 0.75), (0.45, 0.15, 0.5), (0.85, 0.42, 0.1))
    for e in range(5):
        base = (e + 1) * 102 - 8
        x = 4
        while x < 500:
            w, h, c = al.randint(16, 34), al.randint(38, 76), al.choice(tintas)
            for _ in range(al.randint(1, 3)):
                if x + w > 508:
                    break
                z = p.rect(x, base - h, x + w - 2, base, 2)
                p.mezcla(c, z)
                p.mezcla((0.9, 0.87, 0.8), p.rect(x + 3, base - h * 0.7, x + w - 5, base - h * 0.4, 2) * 0.8)
                p.a += 4 * z
                x += w
            x += al.randint(0, 6)
        z = p.rect(-5, base, 520, base + 8, 1.5)
        p.mezcla((0.7, 0.68, 0.66), z)
        p.a += 5 * z
    t.append(p)

    p = Pieza("concreto", (0.52, 0.505, 0.48), 0.88)
    s = (p.h, p.w)
    p.tono(1 + 0.14 * ruido(*s, 1.5) + 0.1 * ruido(*s, 0.4))
    p.mezcla((0.3, 0.28, 0.26), suave(0.1, 0.7, ruido(*s, 1.0, (7, 1))) * 0.45)
    poros = suave(0.45, 0.6, ruido(*s, 0.7, corte=20))
    p.a += 2 * ruido(*s, 1.1) - 2.5 * poros
    p.tono(1 - 0.35 * poros)
    t.append(p)

    p = Pieza("azotea", (0.45, 0.31, 0.25), 0.93)
    piedra(p, 0.8)
    q = p.w / 20
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)), 1.8, 1.0)
    t.append(p)

    # Frente de una caseta de teléfono, sin marca.
    p = Pieza("telefono", (0.55, 0.56, 0.56), 0.4)
    p.m += 0.25
    cuerpo = p.rect(60, 30, 200, 300, 5)
    p.mezcla((0.36, 0.37, 0.38), cuerpo)
    p.a += 7 * cuerpo
    p.mezcla((0.16, 0.2, 0.17), p.rect(112, 48, 184, 78, 2))
    for i in range(4):
        for j in range(3):
            b = p.rect(118 + j * 23, 98 + i * 22, 134 + j * 23, 113 + i * 22, 2)
            p.mezcla((0.75, 0.75, 0.72), b)
            p.a += 4 * b
    asa = np.maximum(p.rect(76, 60, 92, 190, 6), np.maximum(p.rect(68, 52, 100, 84, 9), p.rect(68, 168, 100, 200, 9)))
    p.mezcla((0.03, 0.03, 0.035), asa)
    p.a += 10 * asa
    p.mezcla((0.05, 0.05, 0.05), p.rect(120, 205, 180, 212, 1))
    p.mezcla((0.08, 0.2, 0.42), p.rect(20, 318, 236, 374, 3))
    t.append(p)

    # ---- Las regiones nuevas van siempre al final: así no cambia el azar de las anteriores.
    azar_previo, K.rng = K.rng, np.random.default_rng(77)
    # Friso labrado: florón, triglifo, círculos y triglifo. Corre a lo largo de v (2 m).
    p = Pieza("friso", (0.72, 0.62, 0.53), 0.86)
    piedra(p, 0.8)
    for k in range(2):
        cy = 64 + 256 * k
        caja_ = p.rect(12, cy - 54, 116, cy + 54, 3) - p.rect(21, cy - 45, 107, cy + 45, 3)
        d, a = np.hypot(p.u - 64, p.v - cy), np.arctan2(p.v - cy, p.u - 64)
        if k == 0:
            motivo = suave(0, 5, 36 * np.abs(np.cos(3 * a)) ** 0.5 + 4 - d) * 0.9 + suave(0, 4, 9 - d) * 0.7
        else:
            motivo = suave(0, 4, 36 - d) * suave(0, 4, d - 25) + suave(0, 5, 16 - d)
        raya = p.rect(14, cy + 128 - 58, 106, cy + 128 + 58, 3) * suave(0.1, 0.5, np.cos(2 * np.pi * (p.v - cy - 128) / 39))
        gotas = p.rect(108, cy + 128 - 58, 118, cy + 128 + 58, 2) * suave(-0.2, 0.3, np.cos(2 * np.pi * (p.v - cy - 128) / 19.5))
        alto = np.clip(caja_ + motivo + raya + gotas, 0, 1.6)
        p.a += 9 * alto
        p.tono(0.9 + 0.12 * np.clip(alto, 0, 1))
        hueco_ = p.rect(21, cy - 45, 107, cy + 45, 3) * (1 - np.clip(motivo, 0, 1))
        p.tono(1 - 0.1 * hueco_)
        p.o *= 1 - 0.25 * hueco_
    t.append(p)

    # Rombos labrados en punta de diamante.
    p = Pieza("celosia", (0.74, 0.64, 0.55), 0.86)
    piedra(p, 0.8)
    a, b = ((p.u + p.v) / 32) % 1, ((p.u - p.v) / 32) % 1
    borde = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b))
    p.a += 9 * suave(0.06, 0.4, borde)
    p.tono(0.72 + 0.34 * suave(0.03, 0.2, borde))
    p.o *= 0.6 + 0.4 * suave(0.03, 0.2, borde)
    t.append(p)

    # Ventana con persianas a medio abrir.
    p = Pieza("persiana", (0.62, 0.63, 0.6), 0.4)
    f = (p.v / 8.0) % 1
    p.tono(0.5 + 0.6 * f + 0.06 * ruido(p.h, p.w, 1.4))
    p.mezcla((0.07, 0.08, 0.09), suave(0.75, 0.95, 1 - f) * 0.8)
    p.a += 3 * f
    t.append(p)
    K.rng = azar_previo
    return t


def piezas_suelo(nombre):
    n = 2048
    K.REG.clear()
    K.REG[nombre] = (0, 0, n, n)
    p = None
    if nombre == "adoquin":
        # Abanicos de piedra de 10 cm, gastados por el paso.
        p = Pieza(nombre, (0.5, 0.475, 0.445), 0.8)
        m = n / SUELO_M
        r = 1.25 * m  # cada fila asoma media altura: solo se ven los arcos, no los centros
        U, V = p.u + 9 * ruido(n, n, 1.6), p.v + 9 * ruido(n, n, 1.6)
        mejor = np.full((n, n), 1e9)
        clave = np.zeros((n, n), np.int64)
        anillo = r / 12
        for fila in range(-1, 12):  # cada fila tapa a la anterior, como las escamas
            cy = fila * r / 2 + r
            cx = (np.round((U - (fila % 2) * r) / (2 * r)) * 2 * r) + (fila % 2) * r
            dx, dy = U - cx, V - cy
            d = np.hypot(dx, dy)
            dentro = (d < r) & (dy <= r)
            k = np.floor(d / anillo)
            medio = (k + 0.5) * anillo
            piezas = np.maximum(np.round(2 * np.pi * medio / (anillo * 1.12)), 4)
            a = (np.arctan2(dy, dx) / (2 * np.pi) % 1) * piezas + (k % 2) * 0.5
            fa, fr = a % 1, d / anillo - k
            borde = np.minimum(np.minimum(fr, 1 - fr) * anillo, np.minimum(fa, 1 - fa) * 2 * np.pi * np.maximum(d, 1) / piezas)
            mejor = np.where(dentro, borde, mejor)
            ci = (np.round(cx / r).astype(np.int64)) % 4
            clave = np.where(dentro, (fila % 8) * 100003 + ci * 1009 + k.astype(np.int64) * 131 + np.floor(a).astype(np.int64) % piezas.astype(np.int64), clave)
        azar = np.random.default_rng(4).random(1 << 20)
        h1, h2 = azar[(clave * 7919) % (1 << 20)], azar[(clave * 104729 + 17) % (1 << 20)]
        p.tono(0.8 + 0.36 * h1)
        p.mezcla((0.47, 0.4, 0.36), (h2 > 0.8) * 0.4)
        p.mezcla((0.4, 0.41, 0.42), (h2 < 0.2) * 0.4)
        domo = 1 - np.exp(-np.clip(mejor, 0, 60) / 5.5)
        s = (n, n)
        grano = ruido(*s, 0.5)
        p.a += 13 * domo + 2.0 * grano + 5 * (h2 - 0.5) + 2.5 * ruido(*s, 1.2)
        p.tono(1 + 0.22 * grano + 0.16 * ruido(*s, 1.6))
        k = 1 - suave(0.8, 4.2, mejor)
        p.mezcla((0.23, 0.21, 0.185), k * 0.85)
        p.o *= 1 - 0.5 * k
        pulido = suave(0.0, 0.5, ruido(*s, 1.9))
        p.r += 0.12 * k - 0.16 * pulido * domo
        p.mezcla((0.17, 0.155, 0.14), suave(0.32, 0.5, ruido(*s, 1.5)) * 0.35)
        chicle = suave(0.62, 0.66, ruido(*s, 0.9, corte=22))
        p.mezcla((0.09, 0.085, 0.08), chicle * 0.6)
    elif nombre == "explanada":
        # Losas de cantera de la plaza, unos 50 × 25 cm, en hiladas con las juntas corridas al azar.
        p = Pieza(nombre, (0.56, 0.5, 0.465), 0.84)
        s = (n, n)
        hiladas, por = 20, 10
        hy, hx = n / hiladas, n / por
        fila = (p.v // hy).astype(int) % hiladas
        azar = np.random.default_rng(12)
        corre = (np.cumsum(azar.uniform(0.3, 0.7, hiladas)) % 1)[fila] * hx
        # Cada junta vertical se desplaza un poco: no hay dos losas del mismo largo.
        juntas = np.sort((np.arange(por) + azar.uniform(-0.2, 0.2, (hiladas, por))) * hx % n, axis=1)
        U = (p.u + corre + 2.5 * ruido(*s, 1.2)) % n
        cual, cerca = np.zeros((n, n), int), np.full((n, n), 1e9)
        for k in range(por):
            q = juntas[fila, k]
            cual += U >= q
            d = np.abs(U - q)
            cerca = np.minimum(cerca, np.minimum(d, n - d))
        losa = fila * por + cual % por
        V = p.v + 2.5 * ruido(*s, 1.3)
        d = np.clip(np.minimum(np.abs((V + hy / 2) % hy - hy / 2), cerca) + 2.2 * ruido(*s, 0.7), 0, None)
        h1, h2, h3 = azar.random((3, hiladas * por))
        p.tono((0.84 + 0.3 * h1)[losa])
        p.mezcla((0.53, 0.415, 0.375), np.where(h2 > 0.66, 0.42, 0.0)[losa])
        p.mezcla((0.46, 0.465, 0.46), np.where(h2 < 0.3, 0.42, 0.0)[losa])
        p.mezcla((0.6, 0.53, 0.43), np.where(h3 > 0.85, 0.35, 0.0)[losa])
        grano, medio = ruido(*s, 0.45), ruido(*s, 1.1)
        p.tono(1 + 0.2 * grano + 0.12 * medio)
        p.a += 2.6 * grano + 3.5 * medio + (6 * (h3 - 0.5))[losa]
        junta(p, d, 6, 8)
        k = 1 - suave(1.5, 6, d)
        p.mezcla((0.24, 0.215, 0.195), k * 0.8)
        # Picaduras de la piedra, mugre de las juntas y pulido del paso.
        pica = suave(0.52, 0.6, ruido(*s, 0.6, corte=26))
        p.a -= 4 * pica
        p.tono(1 - 0.3 * pica)
        p.mezcla((0.33, 0.3, 0.275), suave(0.25, 0.65, ruido(*s, 1.6)) * 0.38)
        p.r += 0.08 * k - 0.15 * suave(0.0, 0.5, ruido(*s, 1.9))
        p.mezcla((0.1, 0.095, 0.09), suave(0.64, 0.68, ruido(*s, 0.9, corte=20)) * 0.6)
    elif nombre == "mamposteria":
        # Muro de piedra braza: lajas irregulares de 20 a 45 cm con la junta rehundida.
        p = Pieza(nombre, (0.66, 0.55, 0.47), 0.88)
        s = (n, n)
        g = 15
        azar = np.random.default_rng(31)
        px, py = azar.uniform(0.06, 0.94, (2, g, g))
        peso = azar.uniform(-0.16, 0.16, (g, g))
        ond = [0.16 * ruido(*s, 1.5) + 0.03 * ruido(*s, 0.9) for _ in range(2)]
        U, V = (p.u / n * g + ond[0]) % g, (p.v / n * g * 1.0 + ond[1]) % g
        iu, iv = np.floor(U).astype(int), np.floor(V).astype(int)
        d1, d2, cual = np.full(s, 1e9), np.full(s, 1e9), np.zeros(s, int)
        for a in (-2, -1, 0, 1, 2):
            for b in (-2, -1, 0, 1, 2):
                ci, cj = iu + a, iv + b
                d = np.hypot(ci + px[cj % g, ci % g] - U, (cj + py[cj % g, ci % g] - V) * 1.18) + peso[cj % g, ci % g]
                menor = d < d1
                d2 = np.where(menor, d1, np.minimum(d2, d))
                cual = np.where(menor, (cj % g) * g + ci % g, cual)
                d1 = np.where(menor, d, d1)
        dist = (d2 - d1) * n / g / 2
        h1, h2, h3 = azar.random((3, g * g))
        p.tono((0.82 + 0.34 * h1)[cual])
        p.mezcla((0.7, 0.51, 0.42), np.where(h2 > 0.62, 0.5, 0.0)[cual])
        p.mezcla((0.54, 0.52, 0.49), np.where(h2 < 0.22, 0.55, 0.0)[cual])
        p.mezcla((0.76, 0.64, 0.49), np.where(h3 > 0.8, 0.45, 0.0)[cual])
        grano, medio = ruido(*s, 0.5), ruido(*s, 1.2)
        cara_ = suave(4, 17, dist + 3 * ruido(*s, 0.8))
        p.a += 17 * cara_ + (3 * grano + 11 * medio + (9 * (h3 - 0.5))[cual] + ((h1 - 0.5)[cual] * (p.u % 137) / 137) * 4) * cara_ + 1.5 * grano
        p.tono(1 + 0.26 * grano + 0.2 * medio)
        p.mezcla((0.47, 0.42, 0.365), (1 - cara_) * 0.8)
        p.o *= 0.7 + 0.3 * cara_
        p.mezcla((0.34, 0.3, 0.26), suave(0.15, 0.6, ruido(*s, 1.2, (3, 1))) * 0.3)
        p.r += 0.07 * (1 - cara_)
    elif nombre == "silleria":
        # Muro de sillares de cantera: hiladas de 42 cm, largos distintos, junta fina y cantos gastados.
        p = Pieza(nombre, (0.66, 0.525, 0.45), 0.86)
        s = (n, n)
        hiladas, por = 12, 7
        hy, hx = n / hiladas, n / por
        fila = (p.v // hy).astype(int) % hiladas
        azar = np.random.default_rng(57)
        corre = (np.cumsum(azar.uniform(0.3, 0.7, hiladas)) % 1)[fila] * hx
        juntas = np.sort((np.arange(por) + azar.uniform(-0.27, 0.27, (hiladas, por))) * hx % n, axis=1)
        U = (p.u + corre + 2 * ruido(*s, 1.2)) % n
        cual, cerca = np.zeros(s, int), np.full(s, 1e9)
        for k in range(por):
            q = juntas[fila, k]
            cual += U >= q
            d = np.abs(U - q)
            cerca = np.minimum(cerca, np.minimum(d, n - d))
        sillar = fila * por + cual % por
        V = p.v + 2 * ruido(*s, 1.3)
        d = np.clip(np.minimum(np.abs((V + hy / 2) % hy - hy / 2), cerca) + 2.5 * ruido(*s, 0.8), 0, None)
        h1, h2, h3 = azar.random((3, hiladas * por))
        p.tono((0.86 + 0.26 * h1)[sillar])
        p.mezcla((0.6, 0.44, 0.38), np.where(h2 > 0.6, 0.5, 0.0)[sillar])
        p.mezcla((0.6, 0.54, 0.49), np.where(h2 < 0.25, 0.5, 0.0)[sillar])
        piedra(p, 1.6)
        p.a += (7 * (h3 - 0.5))[sillar] + 5 * suave(2, 16, d)
        junta(p, d, 6, 9)
        pica = suave(0.5, 0.62, ruido(*s, 0.7, corte=18))
        p.a -= 4.5 * pica
        p.tono(1 - 0.22 * pica)
        p.mezcla((0.33, 0.28, 0.25), suave(0.18, 0.6, ruido(*s, 1.3, (1, 5))) * 0.38)
    elif nombre == "asfalto":
        # Carpeta gastada: grava a la vista, parches, grietas selladas y manchas de aceite.
        p = Pieza(nombre, (0.385, 0.378, 0.37), 0.93)
        s = (n, n)
        grava, fino = ruido(*s, 0.25, corte=60), ruido(*s, 0.5)
        p.tono(1 + 0.75 * grava + 0.3 * fino + 0.12 * ruido(*s, 1.7))
        p.mezcla((0.58, 0.56, 0.53), suave(0.28, 0.5, grava) * 0.55)
        p.a += 3.2 * grava + 1.2 * fino + 3 * ruido(*s, 1.8)
        parche = suave(0.3, 0.315, ruido(*s, 2.3))
        p.mezcla((0.2, 0.2, 0.205), parche * 0.2)
        p.a += 2.0 * parche
        for beta, desde in ((1.45, 0.12), (1.3, 0.3)):
            linea = (1 - suave(0.0, 0.007, np.abs(ruido(*s, beta)))) * suave(desde, desde + 0.15, ruido(*s, 1.9))
            p.mezcla((0.12, 0.118, 0.115), linea * 0.85)
            p.a -= 6 * linea
            p.o *= 1 - 0.4 * linea
        aceite = suave(0.42, 0.75, ruido(*s, 1.5))
        p.mezcla((0.14, 0.135, 0.13), aceite * 0.4)
        p.r -= 0.28 * aceite
        p.mezcla((0.4, 0.37, 0.33), suave(0.2, 0.7, ruido(*s, 1.6)) * 0.3)
    else:
        # Losas de 1.0 × 0.5 m con juntas, cantos despostillados y desgaste. Neutra: la tiñe cada uso.
        p = Pieza(nombre, (0.56, 0.55, 0.53), 0.82)
        s = (n, n)
        hy, hx = n / 10, n / 5
        fila = (p.v // hy).astype(int)
        corr = (p.u + (fila % 2) * hx / 2) % n
        losa = fila * 5 + (corr // hx).astype(int)
        azar = np.random.default_rng(6)
        p.tono(azar.uniform(0.84, 1.14, 60)[losa])
        ondula = 5 * ruido(*s, 1.1)
        d = np.minimum(np.abs((p.v + hy / 2) % hy - hy / 2), np.abs((corr + hx / 2) % hx - hx / 2)) + ondula
        grano = ruido(*s, 0.45)
        p.tono(1 + 0.24 * grano + 0.16 * ruido(*s, 1.5))
        p.a += 2.4 * grano + 5 * ruido(*s, 1.4) + azar.uniform(-2.5, 2.5, 60)[losa]
        junta(p, np.clip(d, 0, None), 9, 9)
        p.mezcla((0.3, 0.29, 0.28), (1 - suave(3, 9, np.clip(d, 0, None))) * 0.75)
        rotura = (1 - suave(0.0, 0.006, np.abs(ruido(*s, 1.5)))) * suave(0.2, 0.42, ruido(*s, 1.8))
        p.tono(1 - 0.5 * rotura)
        p.a -= 5 * rotura
        p.mezcla((0.3, 0.28, 0.25), suave(0.15, 0.6, ruido(*s, 1.6)) * 0.45)
        p.r -= 0.14 * suave(0.0, 0.5, ruido(*s, 1.9))
        p.mezcla((0.1, 0.095, 0.09), suave(0.6, 0.64, ruido(*s, 0.9, corte=20)) * 0.6)
    return [p]


def texturas():
    """Devuelve los materiales de Blender de los siete juegos (albedo, normal, orm).

    Hornear tarda más que modelar la calle y las texturas son las mismas para todas: solo se hace si falta
    alguna o con HORNEAR=1 en el entorno. Con las texturas ya hechas se pueden exportar varias calles a la vez."""
    os.makedirs(CALLES, exist_ok=True)
    K.SALIDA = CALLES
    base = K_guardar
    sal = {}
    for juego, crear in (("muros", piezas_muros), ("adoquin", lambda: piezas_suelo("adoquin")), ("losa", lambda: piezas_suelo("losa")), ("explanada", lambda: piezas_suelo("explanada")), ("mamposteria", lambda: piezas_suelo("mamposteria")), ("silleria", lambda: piezas_suelo("silleria")), ("asfalto", lambda: piezas_suelo("asfalto"))):
        if os.environ.get("HORNEAR") != "1" and all(os.path.exists(os.path.join(CALLES, f"calles_{juego}_{q}.png")) for q in ("albedo", "normal", "orm")):
            sal[juego] = bpy.data.materials.new("Calles" + juego.capitalize())
            continue
        K.hacer_piezas = crear
        K.guardar_imagen = lambda nombre, datos, color: base(nombre.replace("portales_", f"calles_{juego}_"), datos, color)
        mat = K.crear_material(K.hornear_atlas())
        mat.name = "Calles" + juego.capitalize()
        sal[juego] = mat
    K.REG.clear()
    K.REG.update(REG_MUROS)
    K.METROS.clear()
    K.METROS.update(METROS_MUROS)
    P.FOLLAJE = ("hojas",)
    return sal


K_guardar = K.guardar_imagen


# ==================================================================== malla
def lejos():
    return P.LEJOS


class Malla(P.Malla):
    """Añade sombreado por vértice (`ao`) y paños de textura continua."""

    def __init__(self, ao=None):
        super().__init__()
        self.ao = ao
        self.textos = []  # rótulos apuntados por letras(); los dibuja rotular() al exportar
        self.alfa, self.uv2, self.tipo, self.medida = [], [], 1.0, None

    def cara(self, pts, hacia, reg, color=BLANCO, uv=None, interior=False, eje=None):
        n = len(self.v)
        super().cara(pts, hacia, reg, color, uv, False, eje)
        nuevos = self.v[n:]
        self.alfa += [self.tipo] * len(nuevos)
        self.uv2 += [self.medida(p) if self.medida else None for p in nuevos]
        if self.ao:
            for i in range(n, len(self.v)):
                k = self.ao(self.v[i])
                self.c[i] = tuple(c * k for c in self.c[i])

    def plano(self, p, u0, u1, v0, v1, hacia, reg, color=BLANCO, desfase=(0.0, 0.0)):
        """Rectángulo p(u, v) con la textura seguida de un paño a otro: se parte donde acaba la región."""
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4:
            return
        mu = K.METROS[reg]
        if lejos():
            a, b = min(1, (u1 - u0) / mu[0]), min(1, (v1 - v0) / mu[1])
            self.cara([p(u0, v0), p(u1, v0), p(u1, v1), p(u0, v1)], hacia, reg, color, [(0, 0), (a, 0), (a, b), (0, b)])
            return

        def cortes(a, b, m, o):
            k = [a]
            x = (math.floor((a + o) / m + 1e-6) + 1) * m - o
            while x < b - 1e-4:
                k.append(x)
                x += m
            return k + [b]
        U, V = cortes(u0, u1, mu[0], desfase[0]), cortes(v0, v1, mu[1], desfase[1])
        for a, b in zip(U, U[1:]):
            for c, d in zip(V, V[1:]):
                i, j = math.floor((a + desfase[0]) / mu[0] + 1e-5), math.floor((c + desfase[1]) / mu[1] + 1e-5)
                q = [(x, y) for x, y in ((a, c), (b, c), (b, d), (a, d))]
                self.cara([p(*k) for k in q], hacia, reg, color, [((x + desfase[0]) / mu[0] - i, (y + desfase[1]) / mu[1] - j) for x, y in q])


    def objeto(self, nombre, material=None):
        # Altura sobre la banqueta y distancia al remate: el shader ensucia con ellas el pie y el alero del muro.
        suelo, tope = TERRENO or ((lambda x, z: 0.0), None)
        tope = tope or max((p[1] for p in self.v), default=0.0)
        self.uv2 = [q if q is not None else (min(max((p[1] - suelo(p[0], p[2]) + 2) / 18, 0.002), 1), min(max((tope - p[1]) / 18, 0), 1)) for q, p in zip(self.uv2, self.v)]
        return super().objeto(nombre, material)


TERRENO = None  # (altura de la banqueta en (x, z), cota del remate) del edificio que se exporta


def terreno_de(planta, suelo):
    """Altura de la banqueta en cualquier punto: la del punto más cercano del contorno de la planta."""
    q = np.array([(-u, d) for u, d in planta], float)
    r, s = np.roll(q, -1, 0) - q, np.array(suelo, float)
    s2 = np.roll(s, -1)

    def en(x, z):
        p = np.array((x, z)) - q
        t = np.clip((p * r).sum(1) / np.maximum((r * r).sum(1), 1e-9), 0, 1)
        i = int(np.argmin(((p - r * t[:, None]) ** 2).sum(1)))
        return float(s[i] + (s2[i] - s[i]) * t[i])
    return en


class MallaRepetida(Malla):
    """Malla de una textura que se repite (p. ej. "mamposteria"): su región ocupa la imagen entera."""

    def __init__(self, juego, ao=None):
        super().__init__(ao)
        self.juego = juego

    def cara(self, pts, hacia, reg, color=BLANCO, uv=None, interior=False, eje=None):
        guardado = dict(K.REG), dict(K.METROS)
        K.REG[self.juego], K.METROS[self.juego] = (0, 0, K.TAM, K.TAM), (SUELO_M, SUELO_M)
        super().cara(pts, hacia, self.juego, color, uv)
        for d, g in zip((K.REG, K.METROS), guardado):
            d.clear()
            d.update(g)

    def plano(self, p, u0, u1, v0, v1, hacia, reg, color=BLANCO, desfase=(0.0, 0.0)):
        K.METROS[self.juego] = (SUELO_M, SUELO_M)
        super().plano(p, u0, u1, v0, v1, hacia, self.juego, color, desfase)


class Frente:
    """Fachada de a hasta b, en (u, d hacia dentro) del predio. Origen del módulo: su esquina izquierda."""

    def __init__(self, a=(0, 0), b=(1, 0)):
        self.a, self.b = np.array(a, float), np.array(b, float)
        self.largo = float(np.linalg.norm(self.b - self.a))
        self.t = (self.b - self.a) / self.largo
        self.n = np.array([self.t[1], -self.t[0]])

    def __call__(self, u, y, d=0.0):
        q = self.a + self.t * u + self.n * d
        return (-q[0], y, q[1])

    def dir(self, u, y, d):
        q = self.t * u + self.n * d
        return (-q[0], y, q[1])


def caja(m, f, u0, u1, y0, y1, d0, d1, reg="cantera", color=BLANCO, caras="uUyYD"):
    for k in caras:
        if k in "dD":
            d, s = (d0, -1) if k == "d" else (d1, 1)
            m.plano(lambda u, y: f(u, y, d), u0, u1, y0, y1, f.dir(0, 0, s), reg, color)
        elif k in "uU":
            u, s = (u0, -1) if k == "u" else (u1, 1)
            m.plano(lambda d, y: f(u, y, d), d0, d1, y0, y1, f.dir(s, 0, 0), reg, color)
        else:
            y, s = (y0, -1) if k == "y" else (y1, 1)
            m.plano(lambda u, d: f(u, y, d), u0, u1, d0, d1, f.dir(0, s, 0), reg, color)


def muro(m, f, u0, u1, y0, y1, huecos=(), franjas=(), color=BLANCO, reg="estuco", d=0.0, dentro=False, desfase=(0, 0)):
    """Paño con huecos (u0, u1, y0, y1) y franjas horizontales de otro color (y0, y1, color)."""
    ys = sorted({y0, y1, *[min(max(y, y0), y1) for h in huecos for y in h[2:4]], *[min(max(y, y0), y1) for q in franjas for y in q[:2]], *([0.45] if y0 < 0.45 < y1 and not dentro else [])})
    us = sorted({u0, u1, *[min(max(u, u0), u1) for h in huecos for u in h[:2]]})
    for a, b in zip(ys, ys[1:]):
        if b - a < 1e-4:
            continue
        ym = (a + b) / 2
        c = next((q[2] for q in franjas if q[0] <= ym <= q[1]), color)
        ini = None
        for i, (s, e) in enumerate(zip(us, us[1:])):
            libre = any(h[0] - 1e-4 <= (s + e) / 2 <= h[1] + 1e-4 and h[2] <= ym <= h[3] for h in huecos)
            if not libre and ini is None:
                ini = s
            if ini is not None and (libre or i == len(us) - 2):
                m.plano(lambda u, y: f(u, y, d), ini, s if libre else e, a, b, f.dir(0, 0, -1 if dentro else 1), reg, c, desfase)
                ini = None


def derrame(m, f, h, fondo, reg="estuco", color=BLANCO, umbral="cantera", c_umbral=BLANCO, d=0.0):
    """Los cuatro costados de un hueco, de la fachada hacia dentro."""
    u0, u1, y0, y1 = h[:4]
    m.plano(lambda k, y: f(u0, y, d - k), 0, fondo, y0, y1, f.dir(1, 0, 0), reg, [0.8 * c for c in color])
    m.plano(lambda k, y: f(u1, y, d - k), 0, fondo, y0, y1, f.dir(-1, 0, 0), reg, [0.8 * c for c in color])
    m.plano(lambda u, k: f(u, y1, d - k), u0, u1, 0, fondo, f.dir(0, -1, 0), reg, [0.6 * c for c in color])
    m.plano(lambda u, k: f(u, y0, d - k), u0, u1, 0, fondo, f.dir(0, 1, 0), umbral, c_umbral)


def perfil(m, f, u0, u1, pts, reg="cantera", color=BLANCO, tapas=True):
    """Moldura recta: pts (d, y) de abajo arriba."""
    if lejos() and len(pts) > 4:
        pts = [pts[0], max(pts, key=lambda q: q[0]), pts[-1]]
    s = 0.0
    for (d0, y0), (d1, y1) in zip(pts, pts[1:]):
        L = math.hypot(d1 - d0, y1 - y0)
        m.plano(lambda u, k: f(u, y0 + (y1 - y0) * k / L, d0 + (d1 - d0) * k / L), u0, u1, 0, L, f.dir(0, -(d1 - d0), y1 - y0), reg, color, (u0, s % 1.0))
        s += L
    if tapas and not lejos():
        for u, k in ((u0, -1), (u1, 1)):
            q = [f(u, y, d) for d, y in pts] + [f(u, pts[-1][1], 0), f(u, pts[0][1], 0)]
            m.cara(q, f.dir(k, 0, 0), reg, color)


CORNISA = [(0, 0), (0.05, 0.03), (0.05, 0.1), (0.16, 0.2), (0.16, 0.26), (0.2, 0.3), (0.2, 0.36), (0, 0.4)]


def portada(m, f, h, jamba=0.3, sale=0.1, dintel=0.5, cornisa=True, color=BLANCO):
    """Marco colonial de cantera: jambas con canal, dintel estriado y guardapolvo."""
    u0, u1, y0, y1 = h[:4]
    abajo = min(y0, 0) - 0.35 if y0 < 1.5 else y0 - 0.1
    for a, b in ((u0 - jamba, u0), (u1, u1 + jamba)):
        caja(m, f, a, b, abajo, y1, -0.02, sale, color=color, caras="uUD")
        if not lejos():
            caja(m, f, a - 0.03, b + 0.03, abajo, y0 + (0.42 if y0 < 1.5 else 0.1), -0.02, sale + 0.04, color=[0.93 * c for c in color], caras="uUYD")
            for k in (0.28, 0.72):  # filetes verticales
                x = a + (b - a) * k
                caja(m, f, x - 0.03, x + 0.03, y0 + 0.5, y1, sale, sale + 0.025, color=[1.06 * c for c in color], caras="uUyD")
    caja(m, f, u0 - jamba, u1 + jamba, y1, y1 + dintel, -0.02, sale, color=color, caras="uUyYD")
    if not lejos():
        for k in range(4):
            y = y1 + 0.07 + k * (dintel - 0.1) / 4
            caja(m, f, u0 - jamba, u1 + jamba, y, y + (dintel - 0.1) / 4 - 0.045, sale, sale + 0.03, color=[1.04 * c for c in color], caras="uUyYD")
    if cornisa:
        perfil(m, f, u0 - jamba - 0.1, u1 + jamba + 0.1, [(sale * 0.8 + d, y1 + dintel + y * 0.8) for d, y in CORNISA[:-1]] + [(0, y1 + dintel + 0.32)], color=color)


def cortina(m, f, u0, u1, y0, y1, d, color=BLANCO, postigo=None):
    """Cortina metálica enrollable con guías, zócalo, cajón y, si se pide, postigo en u."""
    m.plano(lambda u, y: f(u, y, d), u0, u1, y0, y1, f.dir(0, 0, 1), "cortina", color, (-u0, -y0))
    if lejos():
        return
    for a in (u0, u1 - 0.07):
        caja(m, f, a, a + 0.07, y0, y1, d, d + 0.06, "aluminio", color, "uUD")
    caja(m, f, u0 + 0.07, u1 - 0.07, y0, y0 + 0.1, d, d + 0.05, "aluminio", [0.7 * c for c in color], "YD")
    if postigo is not None:
        a, b, alto = postigo, postigo + 0.85, y0 + 1.95
        for x in (a, b):
            caja(m, f, x - 0.035, x + 0.035, y0, alto, d, d + 0.045, "aluminio", color, "uUD")
        caja(m, f, a, b, alto, alto + 0.07, d, d + 0.045, "aluminio", color, "yYD")
        caja(m, f, a + 0.06, a + 0.17, y0 + 1.0, y0 + 1.12, d, d + 0.08, "hierro", (3, 3, 3), "uUyYD")


def hojas_puerta(m, f, h, d, reg, color=BLANCO):
    u0, u1, y0, y1 = h[:4]
    m.cara([f(u0, y0, d), f(u1, y0, d), f(u1, y1, d), f(u0, y1, d)], f.dir(0, 0, 1), reg, color, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if not lejos():
        for a, b in ((u0, u0 + 0.06), (u1 - 0.06, u1)):
            caja(m, f, a, b, y0, y1, d, d + 0.05, "liso", [0.75 * c for c in color], "uUD")
        caja(m, f, u0, u1, y1 - 0.06, y1, d, d + 0.05, "liso", [0.75 * c for c in color], "yD")


def ventana(m, f, h, fondo=0.25, cols=2, travesano=None, tinte=BLANCO, marco=(0.35, 0.36, 0.37), reg="estuco", color=BLANCO):
    """Ventana de aluminio hundida."""
    u0, u1, y0, y1 = h[:4]
    derrame(m, f, h, fondo, reg, color, "concreto")
    m.cara([f(u0, y0, -fondo), f(u1, y0, -fondo), f(u1, y1, -fondo), f(u0, y1, -fondo)], f.dir(0, 0, 1), "vidrio", tinte, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if lejos():
        return
    for k in range(cols + 1):
        x = min(max(u0 + (u1 - u0) * k / cols, u0 + 0.025), u1 - 0.025)
        caja(m, f, x - 0.025, x + 0.025, y0, y1, -fondo, -fondo + 0.05, "liso", marco, "uUD")
    for y in (y0 + 0.025, y1 - 0.025, *([y0 + (y1 - y0) * travesano] if travesano else [])):
        caja(m, f, u0, u1, y - 0.025, y + 0.025, -fondo, -fondo + 0.05, "liso", marco, "yYD")


def toldo(m, f, u0, u1, y, alto, vuelo, color, faldon=0.22, curvo=False, brazos=True, franja=None, lados=(True, True)):
    """Lona tensada: caída, faldón, costados y brazos de herrería. y = altura del borde exterior."""
    if curvo:
        c = [(vuelo * math.sin(a) ** 0.9, y + alto * (1 - (1 - math.cos(a)) ** 1.25)) for a in np.linspace(0, math.pi / 2, 4 if lejos() else 8)]
    else:
        c = [(0.02, y + alto), (vuelo, y)]
    n = 1 if lejos() else max(1, round((u1 - u0) / 1.3))
    cumbre = lambda k: -0.025 * math.sin(math.pi * (k % 1)) if not lejos() else 0.0
    q = c + [(vuelo + 0.005, y - faldon)]
    for i in range(n * (1 if lejos() else 4)):
        paso = (u1 - u0) / (n * (1 if lejos() else 4))
        a, b = u0 + i * paso, u0 + (i + 1) * paso
        ka, kb = cumbre(i / 4), cumbre((i + 1) / 4) if (i + 1) % 4 else 0.0
        for j, ((d0, y0), (d1, y1)) in enumerate(zip(q, q[1:])):
            fal = j == len(q) - 2
            onda = 0.0 if not fal or lejos() else 0.05
            tono = franja if fal and franja else color
            s0, s1 = (0, 0) if j == 0 else (ka, kb), (ka * (j < len(q) - 3), kb * (j < len(q) - 3))
            pts = [f(a, y0 + (s0[0] if j else 0), d0), f(b, y0 + (s0[1] if j else 0), d0), f(b, y1 + s1[1] + onda * ((i + 1) % 2), d1), f(a, y1 + s1[0] + onda * (i % 2), d1)]
            uv = [(i % 4 / 4, 1 - j / len(q)), ((i % 4 + 1) / 4, 1 - j / len(q)), ((i % 4 + 1) / 4, 1 - (j + 1) / len(q)), (i % 4 / 4, 1 - (j + 1) / len(q))]
            # doble(): el envés con los mismos vértices se perdía al soldar la malla (toldos sin cara de abajo).
            m.doble(pts, f.dir(0, d1 - d0 + 0.01, y0 - y1 + 0.01), "lona", tono, uv, enves=[0.5 * k for k in tono])
    for u, s, si in ((u0, -1, lados[0]), (u1, 1, lados[1])):
        if si:
            m.doble([f(u, yy, d) for d, yy in c] + [f(u, y - faldon, vuelo), f(u, y - faldon * 0.2, 0.02)], f.dir(s, 0, 0), "lona", [0.8 * k for k in color])
    if brazos and not lejos():
        for u in np.linspace(u0 + 0.12, u1 - 0.12, max(2, round((u1 - u0) / 2.4) + 1)):
            P.tubo(m, [f(u, y - 0.6, 0.03), f(u, y - 0.05, vuelo - 0.04)], 0.017, 4, "hierro", (2.5, 2.5, 2.5))
        P.tubo(m, [f(u0 + 0.05, y - 0.05, vuelo - 0.04), f(u1 - 0.05, y - 0.05, vuelo - 0.04)], 0.017, 4, "hierro", (2.5, 2.5, 2.5))


FUENTES = "/System/Library/Fonts/Supplemental/"


def lamina(m, f, u0, u1, y0, y1, d, reg, color=BLANCO, marco=None, g=0.05):
    """Cartel o tablero plano, con marco opcional."""
    if reg in ("liso", "lona") and min(u1 - u0, y1 - y0) > 0.15:
        rotulos_kit.cara_panel(m, f, u0, u1, y0, y1, d, color, reg)
        if not marco and not lejos() and 0 <= d < 0.3:
            rotulos_kit.marco(m, f, u0, u1, y0, y1, d, min(0.016, 0.06 * (y1 - y0)), 0.005, rotulos_kit.LAMINA_C)
    else:
        m.cara([f(u0, y0, d), f(u1, y0, d), f(u1, y1, d), f(u0, y1, d)], f.dir(0, 0, 1), reg, color, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if marco and not lejos():
        for a, b, c, e in ((u0 - g, u0, y0 - g, y1 + g), (u1, u1 + g, y0 - g, y1 + g), (u0, u1, y0 - g, y0), (u0, u1, y1, y1 + g)):
            caja(m, f, a, b, c, e, 0, d + 0.025, "tablas", marco, "uUyYD")


def descarapelado(m, f, zonas, semilla, reg="aplanado", color=BLANCO, d=0.004):
    """Ya no dibuja nada. Los parches recortados a media pared se repetían y delataban el modelo; el desgaste
    lo pone el shader de los muros, continuo: pintura caída al pie, salpicadura y escurrimientos bajo el
    remate. Se conserva para no reescribir las fichas que la llaman (`manchas=`)."""


def medidor(m, f, u, y):
    """Medidor de luz: base de lámina y vaso de vidrio."""
    if lejos():
        return
    caja(m, f, u - 0.11, u + 0.11, y - 0.2, y + 0.14, 0, 0.06, "aluminio", (0.8, 0.8, 0.8), "uUyYD")
    n, r = 12, 0.1
    c = [(u + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = c[k], c[(k + 1) % n]
        m.cara([f(*a, 0.06), f(*b, 0.06), f(*b, 0.16), f(*a, 0.16)], f.dir((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - y, 0), "aluminio")
    m.cara([f(*q, 0.16) for q in c], f.dir(0, 0, 1), "medidor", BLANCO, [(0.5 + (a - u) / r * 0.46, 0.5 + (b - y) / r * 0.46) for a, b in c])
    P.tubo(m, [f(u, y + 0.14, 0.03), f(u, y + 1.5, 0.03)], 0.014, 4, "aluminio", (0.7, 0.7, 0.7))


def farol(m, f, u, y):
    """Farol de herrería en ménsula. Solo malla: no alumbra."""
    if not lejos():
        P.tubo(m, [f(u, y - 0.55, 0.02), f(u, y - 0.1, 0.06), f(u, y + 0.28, 0.2), f(u, y + 0.42, 0.45), f(u, y + 0.38, 0.62)], 0.022, 5, "hierro")
        P.tubo(m, [f(u, y - 0.5, 0.02), f(u, y - 0.5, 0.45), f(u, y - 0.38, 0.58)], 0.018, 5, "hierro")
    c = f(u, y - 0.36, 0.6)
    P.torno(m, [(0.06, 0), (0.1, 0.03), (0.2, 0.42)], 6, "vidrio", (2.6, 2.5, 2.1), c=c, min_n=4)
    P.torno(m, [(0.24, 0.42), (0.23, 0.47), (0.1, 0.6), (0.05, 0.66), (0.0, 0.72)], 6, "hierro", c=c, min_n=4)


def prenda(m, f, u, y, d, talla, tela, falda=False):
    """Ropa colgada: silueta con un poco de vuelo. `tela` = muestra 0..7 de la región textil."""
    w, h = 0.3 * talla, 0.62 * talla
    if falda:
        s = [(-0.35, 0), (0.35, 0), (0.95, -1.25), (0.3, -1.32), (-0.3, -1.28), (-0.95, -1.25)]
    else:
        s = [(-0.35, 0), (0.35, 0), (1.15, -0.42), (0.92, -0.62), (0.6, -0.42), (0.62, -1.1), (0, -1.14), (-0.62, -1.1), (-0.6, -0.42), (-0.92, -0.62), (-1.15, -0.42)]
    pts = [(u + a * w, y + b * h, d + 0.05 * math.sin(a * 5 + u * 9)) for a, b in s]
    uv = [((tela + 0.12 + 0.76 * (a + 1.15) / 2.3) / 8, 1 + b / 1.33) for a, b in s]
    c = (u, y - 0.5 * h, d + 0.07)
    for i in range(len(s)):
        j = (i + 1) % len(s)
        m.doble([f(*c), f(*pts[i]), f(*pts[j])], f.dir(0, 0, 1), "textil", BLANCO, [((tela + 0.5) / 8, 0.6), uv[i], uv[j]])


def escalones(m, f, u0, u1, d0, d1, g0, g1, piso, n, reg="concreto", color=BLANCO, huella=None, c_huella=BLANCO):
    """n peldaños de la fachada (d0) hacia la calle (d1); g0, g1 = cota de la calle en u0 y u1."""
    baja = min(g0, g1) - 0.1
    alto = (piso - max(min(g0, g1), piso - 0.2 * n)) / n if n else 0
    for k in range(n):
        y = piso - alto * k
        a, b = d0 + (d1 - d0) * k / n, d0 + (d1 - d0) * (k + 1) / n
        caja(m, f, u0, u1, baja, y, d0, b, reg, color, "uUD")
        m.plano(lambda u, d: f(u, y, d), u0, u1, a, b, f.dir(0, 1, 0), huella or reg, c_huella)


# ------------------------------------------------------------------ volumen
def cuerpo(m, planta, frentes, y1, ytecho, c_pretil=(0.9, 0.88, 0.84), desde=3.0, color=(0.8, 0.77, 0.72)):
    """Azotea, pretil y muros que no dan a la calle. `planta` en (u, d); `frentes`: índices de lados con fachada."""
    q = [(-u, d) for u, d in planta]
    n = len(q)
    for i in range(n):
        a, b = q[i], q[(i + 1) % n]
        k = P.fuera_de(q, a, b)
        if i not in frentes:
            L = math.dist(a, b)
            m.plano(lambda s, y: (a[0] + (b[0] - a[0]) * s / L, y, a[1] + (b[1] - a[1]) * s / L), 0, L, desde, y1, (k[0], 0, k[1]), "estuco", color)
    dentro = P.desplazar([list(p) for p in q], -0.25)
    for i in range(n):
        j = (i + 1) % n
        m.cara([(q[i][0], y1, q[i][1]), (q[j][0], y1, q[j][1]), (dentro[j][0], y1, dentro[j][1]), (dentro[i][0], y1, dentro[i][1])], (0, 1, 0), "cantera", c_pretil)
        k = P.fuera_de(q, q[i], q[j])
        m.cara([(dentro[i][0], ytecho, dentro[i][1]), (dentro[j][0], ytecho, dentro[j][1]), (dentro[j][0], y1, dentro[j][1]), (dentro[i][0], y1, dentro[i][1])], (-k[0], 0, -k[1]), "estuco", color)
    P.tapa(m, [list(p) for p in dentro], ytecho, "azotea", (0.95, 0.9, 0.85))


MURO, TABIQUE = 0.3, 0.12


def local(planta, piso, alto, huecos, frentes, color=(0.8, 0.78, 0.74), suelo="mosaico", c_suelo=BLANCO, fondo_abierto=0.0):
    """Cascarón vacío del local: piso, muros y cielo, para amueblarlo después. `huecos`: {lado: [huecos]}."""
    def ao(p):
        d = max(0.0, p[2] - 0.3)
        return max(0.16, 0.5 - 0.06 * d) * (0.8 if p[1] > piso + alto - 0.01 else 1.0)
    m = Malla(ao)
    q = hueco_interior(planta, frentes)
    n = len(q)
    for i in range(n):
        a, b = q[i], q[(i + 1) % n]
        # Visto desde dentro, la normal del paño mira al centro.
        f = Frente(a, b)
        if i in frentes:
            g = Frente(planta[i], planta[(i + 1) % n])
            corre = float((np.array(a) - g.a) @ g.t)
            hs = [(h[0] - corre, h[1] - corre, h[2], h[3]) for h in huecos.get(i, [])]
            muro(m, f, 0, f.largo, piso, piso + alto, hs, color=color, dentro=True)
        else:
            muro(m, f, 0, f.largo, piso, piso + alto, color=color, dentro=True)
    xs, ds = [a for a, _ in q], [b for _, b in q]
    z = [(-a, b) for a, b in q]
    paso = K.METROS[suelo][0]
    for i in range(math.floor(min(xs) / paso), math.ceil(max(xs) / paso)):
        for j in range(math.floor(min(ds) / paso), math.ceil(max(ds) / paso)):
            c = z
            for eje, v, mayor in ((0, -(i + 1) * paso, True), (0, -i * paso, False), (1, j * paso, True), (1, (j + 1) * paso, False)):
                c = P.recorte(c, eje, v, mayor) if len(c) > 2 else c
            if len(c) > 2:
                m.cara([(x, piso, y) for x, y in c], (0, 1, 0), suelo, c_suelo, [(-x / paso - i, y / paso - j) for x, y in c])
    P.tapa(m, [list(p) for p in z], piso + alto, "estuco", color, arriba=False)
    return m


def hueco_interior(planta, frentes):
    """Planta libre entre muros: 0.30 m en la fachada, 0.12 m en los demás lados."""
    n = len(planta)
    lineas = []
    for i in range(n):
        f = Frente(planta[i], planta[(i + 1) % n])
        g = MURO if i in frentes else TABIQUE
        lineas.append((f.a - f.n * g, f.t))
    sal = []
    for i in range(n):
        (p, t), (q, s) = lineas[i - 1], lineas[i]
        k = np.linalg.solve(np.array([t, -s]).T, q - p)
        sal.append(tuple(p + t * k[0]))
    return sal


def colision(planta, piso, alto, huecos, frentes, y1, rampas=(), abajo=-0.6):
    """Muros, piso y azotea del local, con los huecos libres. rampas: (frente, u0, u1, d0, y0, y1)."""
    m = Malla()
    q = [[-u, d] for u, d in planta]
    P.prisma(m, q, abajo, piso)
    P.prisma(m, q, piso + alto, y1)
    n = len(planta)
    for i in range(n):
        f = Frente(planta[i], planta[(i + 1) % n])
        g = MURO if i in frentes else TABIQUE
        hs = sorted(huecos.get(i, []))
        u = 0.0
        for h in hs + [(f.largo, f.largo, 0, 0)]:
            if h[0] - u > 0.01:
                caja(m, f, u, h[0], piso, piso + alto, -g, 0, "liso", caras="uUdD")
            if h[1] > h[0]:
                if h[3] < piso + alto - 0.02:
                    caja(m, f, h[0], h[1], h[3], piso + alto, -g, 0, "liso", caras="ydD")
                if h[2] > piso + 0.02:
                    caja(m, f, h[0], h[1], piso, h[2], -g, 0, "liso", caras="YdD")
            u = h[1]
    for f, u0, u1, d0, ya, yb, dd in rampas:
        m.cara([f(u0, ya, d0), f(u1, ya, d0), f(u1, yb, dd), f(u0, yb, dd)], (0, 1, 0), "liso")
        for u, s in ((u0, -1), (u1, 1)):
            m.cara([f(u, ya, d0), f(u, yb, dd), f(u, ya, dd)], f.dir(s, 0, 0), "liso")
    return m


def tapon(cajas):
    """Colisión de las hojas o cortinas cerradas: (frente, hueco, d)."""
    m = Malla()
    for f, h, d in cajas:
        caja(m, f, h[0], h[1], h[2], h[3], d - 0.08, d, "liso", caras="uUyYdD")
    return m


# ------------------------------------------------------------------ exportación
def exportar(carpeta, archivo, piezas, material):
    """piezas: [(nombre, crear() -> Malla, con_lejos[, material])]; si el nombre acaba en -colonly va sin material."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    cuenta = {}
    for nombre, crear, con_lejos, *propio in piezas:
        for P.LEJOS in (False, True) if con_lejos else (False,):
            rotulos_kit.ACTUAL = archivo
            m = crear()
            if m is not None and not nombre.endswith("-colonly"):
                rotulos_kit.rotular(m)
            if m is None or not m.f:
                continue
            n = nombre + ("Lejos" if P.LEJOS else "")
            ob = m.objeto(n, None if n.endswith("-colonly") else (propio or [material])[0])
            cuenta[n] = len(ob.data.polygons)
    P.LEJOS = False
    escribir(carpeta, archivo)
    print("CALLE", archivo, cuenta)


def escribir(carpeta, archivo):
    os.makedirs(os.path.join(CALLES, carpeta), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(CALLES, carpeta, archivo + ".glb"), export_format="GLB", export_yup=True, export_apply=True,
                              export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_image_format="NONE")


def suelo(nombre, capas, origen, materiales):
    """Malla del suelo con un material por capa; la textura se repite cada SUELO_M metros."""
    v, uv, col, mat = [], [], [], []
    for i, (capa, tris) in enumerate(capas):
        for t in tris:
            a, b, c = (np.array(q[:3]) for q in t[:3])
            orden = (0, 1, 2) if np.cross(b - a, c - a)[1] > 0 else (0, 2, 1)
            for k in orden:
                x, y, z, u, w = t[k]
                v.append((x - origen[0], -(z - origen[2]), y - origen[1]))
                uv.append((u / SUELO_M, w / SUELO_M))
                col.append((*(t[3][k] if isinstance(t[3][0], list) else t[3]), 1))  # un color por triángulo o por vértice
            mat.append(i)
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(v, [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(mat))])
    for capa, _ in capas:
        me.materials.append(materiales[capa])
    U, C = me.uv_layers.new(name="UVMap"), me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for i in range(len(v)):
        U.data[i].uv, C.data[i].color = uv[i], col[i]
    me.polygons.foreach_set("material_index", mat)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-6], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(20))
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob
