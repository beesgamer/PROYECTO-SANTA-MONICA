"""Fichas comunes de los lotes del sector 05_04 (zonas 4 y 5): `comercio` (local de 1 a 7 pisos), `nave`, `barda` y
`terreno`, con la paleta lineal de las calles del boulevard. Antes de usarlas: `usar("<calle>")`, que lee los anchos y las
plantas de datos/calle_<calle>.json (tools/la_piedad/calles_sector.py)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_cuestas import *
from fachadas_ribera import tejado

ANCHO, PLANTA, PISO = {}, {}, {}
# piso_max: cuánto puede quedar el piso del local por encima de la banqueta del frente (None = lo que pida el terreno del
# fondo). En aceras donde la manzana sube hacia dentro, el piso subía con ella y dejaba rampas de 0.9 m delante.
AJUSTE = {"piso_max": None}


def usar(calle):
    datos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "la_piedad", "datos", f"calle_{calle}.json")))["negocios"]
    ANCHO.clear(), PLANTA.clear(), PISO.clear()
    PISO.update({n["nombre"]: n["piso"] for n in datos})
    ANCHO.update({n["nombre"]: n["ancho"] for n in datos})
    PLANTA.update({n["nombre"]: n["planta"] for n in datos})


def costados(nombre, pisos, pb_alto, color):
    """Piezas de los lados de la planta que dan a la otra calle (edificios de esquina): todos menos el frente, el fondo y
    las medianeras con los vecinos. {lado: piezas}, con u desde el principio de cada lado."""
    q = PLANTA[nombre]
    fondo = max(d for _, d in q)
    u0, u1 = q[0][0], q[1][0]
    sal = {}
    for i in range(1, len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        largo = math.hypot(b[0] - a[0], b[1] - a[1])
        if largo < 2.6 or (a[1] > fondo - 0.05 and b[1] > fondo - 0.05):
            continue
        if abs(a[0] - b[0]) < 0.05 and min(abs(a[0] - u0), abs(a[0] - u1)) < 0.05 and min(a[1], b[1]) < 0.05:
            continue  # medianera
        piezas = [Pu(largo / 2 - 1.2, largo / 2 + 1.2, 2.9, lamina, marco=0)] if largo > 4.5 else []
        n = max(1, int(largo // 2.8))
        for p in range(1, pisos):
            y = pb_alto + (p - 1) * 3.0
            piezas += [V(largo / n * (j + 0.5) - 0.65, largo / n * (j + 0.5) + 0.65, y + 0.9, y + 2.4, marco=0, hoja=aluminio) for j in range(n)]
        if piezas:
            sal[i] = piezas
    return sal


BLANCO_H, HUESO, BEIGE, CREMA, SALMON_C = (0.9, 0.9, 0.88), (0.86, 0.82, 0.74), (0.82, 0.72, 0.56), (0.88, 0.8, 0.64), (0.86, 0.58, 0.46)
ROSA, ROSA_F, MORADO_C, LILA = (0.86, 0.5, 0.62), (0.82, 0.3, 0.5), (0.13, 0.03, 0.22), (0.56, 0.44, 0.7)  # colores lineales: el morado claro sale rosa
AZUL_R, AZUL_M, CELESTE_C, VERDE_L = (0.12, 0.3, 0.68), (0.2, 0.42, 0.72), (0.56, 0.74, 0.82), (0.62, 0.74, 0.32)
AMAR_F, NARANJA, ROJO_L, LADR = (0.92, 0.74, 0.12), (0.88, 0.46, 0.14), (0.72, 0.16, 0.12), (0.62, 0.32, 0.2)
GRIS_P, GRIS_M, NEGRO_T, PIEDRA_C = (0.66, 0.64, 0.6), (0.48, 0.48, 0.48), (0.16, 0.16, 0.17), (0.7, 0.6, 0.5)
VIDRIO_V, VIDRIO_A = (0.28, 0.48, 0.46), (0.3, 0.38, 0.46)

HOJAS = {"c": lamina, "n": negra, "a": abierto(3), "v": vitrina(), "p": parda, "b": blanca_p, "g": garage, "r": cuadros, "z": corre(GRIS_C)}


def rebaje(nombre):
    """Metros que se baja el piso (negativo) para que no pase de AJUSTE["piso_max"] sobre el frente."""
    if AJUSTE["piso_max"] is None:
        return 0.0
    p = PISO[nombre]
    return -round(max(0.0, max(0.0, *p) - max(p[0], p[1]) - AJUSTE["piso_max"]), 3)


def comercio(nombre, color, pisos, pb="cc", rotulo=None, arriba="pares", top=None, extra=(), toldo=None, balcon=None, zocalo=None, pb_alto=3.6, cornisa=None):
    """Ficha de local: pb = una letra por hueco de la planta baja (HOJAS; p y b son puertas de 1 m), rotulo = (texto, fondo,
    tinta), arriba = "pares" | "corrida" | "vidrio" | "nada", balcon = color del barandal de cada piso."""
    W = ANCHO[nombre]
    piezas = []
    k = len(pb)
    w = (W - 0.3) / max(1, k)
    for i, h in enumerate(pb):
        a, b = 0.15 + i * w + 0.12, 0.15 + (i + 1) * w - 0.12
        if h in "pb":
            c = (a + b) / 2
            a, b = c - 0.5, c + 0.5
        piezas.append(Pu(a, b, 2.4 if h in "pb" else 2.9, HOJAS[h], marco=0))
    if toldo:
        piezas.append(T(0.1, W - 0.1, 2.95, 0.9, toldo))
    if rotulo:
        texto, fondo, tinta = rotulo
        piezas.append(R(0.1, W - 0.1, 3.02, 3.52, fondo, (texto, 0.5, 0.32, tinta, NEGRITA, min(W - 0.5, 0.32 * len(texto))), d=0.1))
    for p in range(1, pisos):
        y = pb_alto + (p - 1) * 3.0
        if balcon:
            piezas += [volado(0, W, y - 0.3, 0.25, 0.7, color), Barandal(0.05, W - 0.05, y - 0.05, 0.65, balcon)]
        if arriba == "corrida":
            piezas.append(corrida(0.5, W - 0.5, y + 0.8, y + 2.4))
        elif arriba == "vidrio":
            piezas.append(M(0.3, W - 0.3, y + 0.25, y + 2.75, 0.04, VIDRIO_A, "vidrio"))
        elif arriba == "pares":
            n = max(1, int(W // 2.8))
            for j in range(n):
                c = W / n * (j + 0.5)
                piezas.append(V(c - 0.7, c + 0.7, y + 0.9, y + 2.4, marco=0, hoja=aluminio))
    top = top or pb_alto + (pisos - 1) * 3.0 + 0.5
    return casa(nombre, top, color, piezas + list(extra), lados=costados(nombre, pisos, pb_alto, color), marco=0, zocalo=zocalo,
                cornisa_=0.12 if cornisa else 0.0, c_cornisa=cornisa, sube=rebaje(nombre))


def espectacular(u0, u1, y, color, texto, tinta=BLANCA):
    """Anuncio grande sobre la azotea o el muro."""
    return R(u0, u1, y, y + 2.4, color, (texto, 0.5, 0.9, tinta, NEGRITA, (u1 - u0) * 0.8), d=0.25)


def vertical(u, y0, y1, color, texto, tinta=BLANCA):
    """Letrero alto y angosto pegado al muro (una letra encima de otra no se lee: va el texto girado como franja)."""
    return R(u - 0.35, u + 0.35, y0, y1, color, (texto[:1], 0.5, 0.45, tinta, NEGRITA, 0.5), d=0.14)




def nave(nombre, color, alto, pb="c", rotulo=None, extra=(), lamina=(0.72, 0.73, 0.74), toldo=None):
    """Nave o bodega de un piso alto: locales abajo y lámina acanalada hasta el remate."""
    W = ANCHO[nombre]
    return comercio(nombre, color, 1, pb, rotulo, "nada", top=alto, toldo=toldo, extra=[Lamina(0.1, W - 0.1, 3.7, alto - 0.35, lamina)] + list(extra))


def barda(nombre, color, alto=2.6, extra=(), puerta=None):
    """Barda de un predio cerrado: muro de concreto sin vanos (puerta = (u0, u1, hoja) de un portón)."""
    piezas = list(extra) + ([Pu(puerta[0], puerta[1], min(alto - 0.2, 2.6), puerta[2], marco=0)] if puerta else [])
    return casa(nombre, alto, color, piezas, marco=0, reg="concreto", pretil=0.1, sube=rebaje(nombre))


def terreno(nombre, color=(0.62, 0.6, 0.56), malla=2.2, extra=()):
    """Terreno baldío cercado: murete bajo con malla ciclónica encima."""
    W = ANCHO[nombre]
    return casa(nombre, 0.6, color, [Malla_(0.1, W - 0.1, 0.6, 0.6 + malla, 2.6)] + list(extra), marco=0, reg="concreto", pretil=0.0, sube=rebaje(nombre))
