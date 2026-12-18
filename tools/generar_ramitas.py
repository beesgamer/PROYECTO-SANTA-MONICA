"""Atlas de ramitas para las copas (tools/build_arboles.gd): compone hojas ESCANEADAS sobre tallos.
   python3 tools/generar_ramitas.py  ->  assets/textures/vegetation/ramitas_{albedo,normal}.png (2048, 2x2 celdas)
Hojas: ambientCG LeafSet022 (ficus) y LeafSet024 (almez), CC0, recortadas en tools/arboles/.
Celdas: 0 y 1 ficus (tupida y abierta), 2 y 3 almez. El tallo nace abajo al centro y crece hacia arriba."""
import math, os
import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, "..", "assets", "textures", "vegetation")
C = 1024


def hojas(nombre):
    """Recorta cada hoja del escaneo, con la punta hacia arriba: [(color rgba, normal xyz)]."""
    img = Image.open(os.path.join(AQUI, "arboles", nombre + "_color.png"))
    nor = Image.open(os.path.join(AQUI, "arboles", nombre + "_normal.jpg"))
    a = np.array(img)[..., 3] > 128
    filas, cols = (2, 3) if nombre == "ficus" else (3, 3)
    H, W = a.shape
    # Cajas por proyección: las hojas están en retícula.
    def tramos(v, n):
        on = v > 2
        t, ini = [], None
        for i, x in enumerate(on):
            if x and ini is None: ini = i
            if not x and ini is not None:
                if i - ini > 60: t.append((ini, i))
                ini = None
        return t
    sal = []
    for y0, y1 in tramos(a.sum(1), filas):
        for x0, x1 in tramos(a[y0:y1].sum(0), cols):
            caja = (x0 - 4, y0 - 4, x1 + 4, y1 + 4)
            sal.append((img.crop(caja), nor.crop(caja)))
    return sal


def celda(juego, semilla, tallos, tono, largo):
    al = np.random.default_rng(semilla)
    col = np.zeros((C, C, 3), np.float32); alfa = np.zeros((C, C), np.float32)
    nor = np.zeros((C, C, 3), np.float32); nor[..., 2] = 1
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)

    def tallo(p, q, r):
        d = q - p; L = np.linalg.norm(d); d /= L
        s = np.clip((xx - p[0]) * d[0] + (yy - p[1]) * d[1], 0, L)
        dist = np.hypot(xx - p[0] - d[0] * s, yy - p[1] - d[1] * s)
        m = np.clip(r - dist + 0.5, 0, 1)
        luz = 0.6 + 0.4 * np.clip(1 - dist / r, 0, 1)
        col[:] = col * (1 - m[..., None]) + np.array((0.2, 0.16, 0.1)) * luz[..., None] * m[..., None]
        alfa[:] = np.maximum(alfa, m)

    def hoja(p, ang, esc):
        k = al.integers(len(juego))
        if len(juego) == 6 and k in (0, 3) and al.uniform() < 0.85: k = (1, 2, 4, 5)[al.integers(4)]  # hojas enfermas: pocas
        im, no = juego[k]
        h = int(esc); w = max(8, int(esc * im.width / im.height * al.uniform(0.62, 1.0)))  # escorzo
        g = math.degrees(ang)
        im2 = im.resize((w, h), Image.LANCZOS); no2 = no.resize((w, h), Image.LANCZOS)
        # El pecíolo (abajo al centro) queda en el centro del lienzo girado.
        lado = int(h * 2.2) | 1
        base = Image.new("RGBA", (lado, lado)); base.paste(im2, (lado // 2 - w // 2, lado // 2 - h))
        bn = Image.new("RGB", (lado, lado), (128, 128, 255)); bn.paste(no2, (lado // 2 - w // 2, lado // 2 - h))
        base = np.array(base.rotate(-g, Image.BICUBIC)).astype(np.float32) / 255
        bn = np.array(bn.rotate(-g, Image.BICUBIC)).astype(np.float32) / 127.5 - 1
        x0, y0 = int(p[0]) - lado // 2, int(p[1]) - lado // 2
        sx, sy = max(0, -x0), max(0, -y0); ex, ey = min(lado, C - x0), min(lado, C - y0)
        if ex <= sx or ey <= sy: return
        z = np.s_[y0 + sy:y0 + ey, x0 + sx:x0 + ex]; b = base[sy:ey, sx:ex]; n = bn[sy:ey, sx:ex]
        m = b[..., 3:]
        c, s = math.cos(-ang), math.sin(-ang)
        inc = al.normal(0, 0.28, 2)
        nx = (n[..., 0] * c - n[..., 1] * s) * 0.8 + inc[0]; ny = (n[..., 0] * s + n[..., 1] * c) * 0.8 + inc[1]
        N = np.dstack([nx, ny, np.full_like(nx, 1.0)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
        # Sombra de contacto sobre lo que ya hay debajo.
        som = np.array(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32)[..., None] / 255
        col[z] *= 1 - 0.45 * som
        t = np.array(tono) * al.uniform(0.72, 1.18) * np.array((al.uniform(0.9, 1.12), 1, al.uniform(0.85, 1.05)))
        col[z] = col[z] * (1 - m) + np.clip(b[..., :3] ** 2.2 * t, 0, 1) * m
        nor[z] = nor[z] * (1 - m) + N * m
        alfa[z] = np.maximum(alfa[z], m[..., 0])

    # Tallo principal con curva y laterales alternos: primero todos los tallos, luego las hojas de atrás adelante.
    puntos = []
    p = np.array([C * 0.5, C * 0.995]); ang = al.uniform(-0.12, 0.12)
    pasos = 9
    for i in range(pasos):
        q = p + np.array([math.sin(ang), -math.cos(ang)]) * C * 0.088
        tallo(p, q, 5.5 - 0.45 * i); ang += al.uniform(-0.16, 0.16)
        puntos.append((q.copy(), ang, 1.0))
        if 1 <= i < pasos - 1:
            for lado in ((1, -1) if i % 2 == 0 and tallos > 6 else ((1,) if i % 2 else (-1,))):
                a2 = ang + lado * al.uniform(0.65, 1.05); r = q.copy(); n = int(round((1 - abs(i / pasos - 0.4)) * 4.6))
                for j in range(n):
                    r2 = r + np.array([math.sin(a2), -math.cos(a2)]) * C * 0.074
                    tallo(r, r2, 3.2 - 0.4 * j); r = r2; a2 += al.uniform(-0.2, 0.12 if lado > 0 else 0.2)
                    puntos.append((r.copy(), a2, 0.95))
        p = q
    al.shuffle(puntos)
    for q, a, k in puntos:
        for lado in (1, -1, 0):
            if lado == 0 and al.uniform() < 0.35: continue
            hoja(q, a + lado * al.uniform(0.5, 1.15) + al.uniform(-0.15, 0.15), largo * C * k * al.uniform(0.75, 1.15))
    return col, alfa, nor


def main():
    f, z = hojas("ficus"), hojas("almez")
    print("hojas recortadas:", len(f), len(z))
    celdas = [celda(f, 3, 9, (0.42, 0.56, 0.4), 0.15), celda(f, 8, 6, (0.5, 0.64, 0.4), 0.155), celda(z, 5, 9, (0.62, 0.72, 0.5), 0.135), celda(z, 12, 6, (0.75, 0.8, 0.5), 0.14)]
    A = np.zeros((2 * C, 2 * C, 4), np.float32); N = np.zeros((2 * C, 2 * C, 3), np.float32)
    for i, (c, a, n) in enumerate(celdas):
        s = np.s_[i // 2 * C:(i // 2 + 1) * C, i % 2 * C:(i % 2 + 1) * C]
        c = np.clip(c, 0, 1) ** (1 / 2.2)
        # Sangrado del color bajo el alfa, en varias escalas: sin halos en los mipmaps.
        m = (a > 0.5).astype(np.float32); media = (c * m[..., None]).sum((0, 1)) / m.sum()
        relleno = np.tile(media, (C, C, 1))
        for radio in (64, 16, 4):
            num = np.dstack([np.array(Image.fromarray((c[..., k] * m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radio))) for k in range(3)]).astype(np.float32) / 255
            den = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radio))).astype(np.float32)[..., None] / 255
            relleno = np.where(den > 0.1, num / np.maximum(den, 0.1), relleno)
        A[s][..., :3] = c * m[..., None] + relleno * (1 - m[..., None]); A[s][..., 3] = a; N[s] = n * 0.5 + 0.5
        print("celda", i, "cobertura %.2f" % a.mean())
    Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(SAL, "ramitas_albedo.png"))
    Image.fromarray((np.clip(N, 0, 1) * 255).astype(np.uint8), "RGB").save(os.path.join(SAL, "ramitas_normal.png"))


main()
