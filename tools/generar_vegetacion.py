"""Texturas de vegetación (procedurales, sin fotos de terceros):
    racimo de hojas con alfa (copas), briznas de pasto con alfa y sus normales.
    /private/.../venv/bin/python tools/generar_vegetacion.py   (numpy + Pillow)
Salida: assets/textures/vegetation/{hojas,pasto}_{albedo,normal}.png (1024 y 512, RGBA)."""
import math
import os

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, "..", "assets", "textures", "vegetation")


def normal_de(h, fuerza):
    gy, gx = np.gradient(h)
    n = np.dstack([-gx * fuerza, -gy * fuerza, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def guardar(nombre, c, a, h, fuerza):
    os.makedirs(SAL, exist_ok=True)
    rgba = np.dstack([np.clip(c, 0, 1) * 255, np.clip(a, 0, 1) * 255]).astype(np.uint8)
    # Sangrado del color bajo el alfa: sin halos claros en los mipmaps.
    img = Image.fromarray(rgba, "RGBA")
    fondo = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").filter(__import__("PIL.ImageFilter").ImageFilter.GaussianBlur(6))
    base = np.array(fondo).astype(np.float32) / 255
    mezcla = c * a[..., None] + base * (1 - a[..., None]) * 0.9
    rgba[..., :3] = (np.clip(mezcla, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(SAL, nombre + "_albedo.png"))
    Image.fromarray(normal_de(h, fuerza), "RGB").save(os.path.join(SAL, nombre + "_normal.png"))


def hojas(t=1024, cuantas=520, semilla=7):
    """Racimo de hojas de laurel/ficus: elipses puntiagudas con nervadura, más claras arriba."""
    al = np.random.default_rng(semilla)
    v, u = np.mgrid[0:t, 0:t].astype(np.float32)
    c = np.zeros((t, t, 3), np.float32) + np.array((0.12, 0.2, 0.06))
    a = np.zeros((t, t), np.float32)
    h = np.zeros((t, t), np.float32)
    cx = cy = t / 2
    for k in range(cuantas):
        # Más densas al centro del racimo, que es redondo: el borde queda recortado por hojas sueltas.
        r = t * 0.43 * math.sqrt(al.uniform(0, 1))
        g = al.uniform(0, 2 * math.pi)
        x, y = cx + r * math.cos(g), cy + r * math.sin(g)
        ang = al.uniform(0, 2 * math.pi)
        L, A = al.uniform(34, 58) * t / 1024, al.uniform(12, 20) * t / 1024
        x0, x1, y0, y1 = max(int(x - L) - 1, 0), min(int(x + L) + 2, t), max(int(y - L) - 1, 0), min(int(y + L) + 2, t)
        z = np.s_[y0:y1, x0:x1]
        du, dv = u[z] - x, v[z] - y
        pa, pb = du * math.cos(ang) + dv * math.sin(ang), -du * math.sin(ang) + dv * math.cos(ang)
        s = pa / L  # -1 (pecíolo) .. 1 (punta)
        ancho = A * np.clip(1 - s * s, 0, 1) ** 0.75 * (1 - 0.25 * np.clip(s, 0, 1))
        dentro = np.clip((ancho - np.abs(pb)) * 0.9, 0, 1) * (np.abs(s) < 1)
        prof = k / cuantas
        luz = (0.6 + 0.55 * prof) * al.uniform(0.82, 1.18)
        tono = np.array((al.uniform(0.11, 0.2), al.uniform(0.24, 0.33), al.uniform(0.05, 0.1)))
        if al.uniform() < 0.07:
            tono = np.array((0.32, 0.33, 0.1))  # hoja vieja, amarillenta
        nervio = 1 - 0.28 * np.exp(-(pb / 1.1) ** 2)
        brillo = luz * nervio * (0.85 + 0.3 * (pb / (A + 1e-3)))
        c[z] = c[z] * (1 - dentro[..., None]) + tono * brillo[..., None] * dentro[..., None]
        h[z] = h[z] * (1 - dentro) + (prof * 3 + (1 - (pb / (A + 1e-3)) ** 2) * 1.5 - np.exp(-(pb / 1.1) ** 2) * 0.6) * dentro
        a[z] = np.maximum(a[z], dentro)
    guardar("hojas", c, a, h, 2.5)


def pasto(t=512, semilla=3):
    """Briznas de pasto: abajo tupido y oscuro, puntas claras y secas. Alfa recortado."""
    al = np.random.default_rng(semilla)
    v, u = np.mgrid[0:t, 0:t].astype(np.float32)
    alto = 1 - v / t  # 0 abajo, 1 arriba
    c = np.zeros((t, t, 3), np.float32) + np.array((0.08, 0.13, 0.04))
    a = np.zeros((t, t), np.float32)
    h = np.zeros((t, t), np.float32)
    for k in range(150):
        x0 = al.uniform(0.04, 0.96) * t
        largo = al.uniform(0.55, 1.0)
        curva = al.uniform(-0.18, 0.18) * t
        ancho = al.uniform(5, 10) * t / 512
        y = np.clip(alto / largo, 0, 1)
        centro = x0 + curva * y * y
        w = ancho * (1 - y) ** 0.8
        dentro = np.clip(w - np.abs(u - centro), 0, 1) * (alto < largo)
        seco = al.uniform() < 0.18
        base = np.array((0.2, 0.32, 0.08)) if not seco else np.array((0.42, 0.4, 0.18))
        punta = np.array((0.42, 0.5, 0.18)) if not seco else np.array((0.62, 0.55, 0.3))
        col = base[None, None, :] * (1 - y[..., None]) + punta[None, None, :] * y[..., None]
        col *= al.uniform(0.8, 1.15) * (0.55 + 0.45 * y[..., None])
        c = c * (1 - dentro[..., None]) + col * dentro[..., None]
        h = h * (1 - dentro) + (1 - np.abs(u - centro) / (w + 1e-3)) * dentro
        a = np.maximum(a, dentro)
    guardar("pasto", c, a, h, 1.5)


if __name__ == "__main__":
    hojas()
    pasto()
    print("texturas de vegetación en", os.path.normpath(SAL))
