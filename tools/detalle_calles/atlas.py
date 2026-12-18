"""Atlas 2048 de detalles de la calle: detalle_albedo.png (RGB + cobertura) y detalle_normal.png (XY + rugosidad).
    python3 tools/detalle_calles/atlas.py      Celdas de 512, 4 × 4, en el orden de CELDAS."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(A, "../../assets/textures/ground/")
N = 512; R = np.random.default_rng(11)
yy, xx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
CELDAS = ["tapa", "rejilla", "aceite_a", "aceite_b", "grietas", "grieta", "chapopote", "bache_tapado", "bache", "derrape", "flecha", "registro", "alto", "flecha_der", "goteo", "polvo"]


def ruido(f, oct_=5):
    s = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(oct_):
        k = int(f * 2 ** o) + 2
        if k > N: break
        s += amp * np.asarray(Image.fromarray(R.random((k, k)).astype("f4")).resize((N, N), Image.BICUBIC)); tot += amp; amp *= .55
    s /= tot; return np.clip((s - s.mean()) / (s.std() * 5) + .5, 0, 1)


def paso(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(r))) / 255.
def normal(h, k):
    gy, gx = np.gradient(h); n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def borde(m=.12): return paso(1, 1 - m, np.abs(xx)) * paso(1, 1 - m, np.abs(yy))
def celda(col, alfa, h=None, k=6., rug=.85):
    c = np.ones((N, N, 3)) * np.asarray(col) if np.ndim(col) == 1 else col
    n = normal(h, k) if h is not None else np.dstack([np.zeros((N, N))] * 2 + [np.ones((N, N))])
    return c, np.clip(alfa, 0, 1), n, np.broadcast_to(rug, (N, N))


def trazo(ancho, amp, ramas=0):
    im = Image.new("L", (N, N)); d = ImageDraw.Draw(im)
    def camina(x, y, dx, dy, w, n):
        for i in range(n):
            x2, y2 = x + dx * 9 + R.normal(0, amp), y + dy * 9 + R.normal(0, amp)
            ww = max(1, int(w * (.6 + .8 * R.random()))); d.line([x, y, x2, y2], fill=255, width=ww); d.ellipse([x2 - ww / 2, y2 - ww / 2, x2 + ww / 2, y2 + ww / 2], fill=255)
            x, y = x2, y2
            if ramas and R.random() < ramas and w > 1.5:
                s = R.choice([-1, 1]); camina(x, y, dx * .5 + s * .8 * abs(dy) , dy * .5 + s * .6 * abs(dx), w * .6, int(R.integers(5, 16)))
    camina(N / 2 + R.normal(0, 25), 6, 0, 1, ancho, 56); return blur(np.asarray(im) / 255., .9)


def pinta(dib):
    im = Image.new("L", (N, N)); dib(ImageDraw.Draw(im)); m = np.asarray(im) / 255.
    g = ruido(7) * .55 + ruido(40, 3) * .45
    return celda(np.array([.80, .80, .77]) * (.86 + .2 * ruido(20))[..., None], m * paso(.40, .54, g) * .9, rug=.7)


g1, g2 = ruido(3), ruido(24)
C = {}
# tapa de fierro fundido: aro, letrero en círculo y relieve antiderrapante
r = np.hypot(xx, yy); K = 4; im = Image.new("L", (N * K, N * K)); ft = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 46 * K)
for txt, ini, sg in (("DRENAJE", -90, 1), ("SANTA MÓNICA", 90, -1)):
    for q, ch in enumerate(txt):
        an = ini + sg * (q - (len(txt) - 1) / 2) * 15.5; tl = Image.new("L", (80 * K, 80 * K)); ImageDraw.Draw(tl).text((40 * K, 40 * K), ch, font=ft, fill=255, anchor="mm")
        tl = tl.rotate(-(an + 90 * sg), resample=Image.BICUBIC); x, y = [int(N * K / 2 + f(np.radians(an)) * N * K * .335 - 40 * K) for f in (np.cos, np.sin)]; im.paste(255, (x, y), tl)
let = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.
tacos = ((np.abs(((xx + yy) * 7) % 1 - .5) < .33) & (np.abs(((xx - yy) * 7) % 1 - .5) < .33)) & (r < .50)
h = blur(np.where(((r > .93) & (r < .985)) | ((r > .84) & (r < .88)) | ((r > .52) & (r < .55)) | tacos, 1., 0.) * .9 + let * .9, 1.4); h[(r > .885) & (r < .925)] = -.5
ox = paso(.42, .72, g1 * .6 + g2 * .4)[..., None]; col = (np.array([.085, .078, .072]) * (1 - ox) + np.array([.17, .085, .045]) * ox) * (.55 + .75 * np.clip(h, 0, 1)[..., None])
C["tapa"] = celda(col, paso(.99, .975, r), blur(np.clip(h, 0, 1), .8), 8., .5)
# coladera de rejilla: marco y barrotes
m = (np.abs(xx) < .95) & (np.abs(yy) < .95); marco = (np.abs(xx) > .84) | (np.abs(yy) > .84) | (np.abs(xx) < .045)
bar = np.abs(((yy + 1) * 6.5) % 1 - .5) < .25; h = np.where(marco | bar, 1., 0.); hb = blur(h, 1.6)
C["rejilla"] = celda((np.array([.085, .076, .068]) * (.7 + .6 * g2[..., None])) * hb[..., None] + .008, m * 1., hb, 9., .6)
for n, (cx, e) in {"aceite_a": (0, 1.), "aceite_b": (.1, 1.5)}.items():
    f = ruido(3); r = np.hypot(xx * e, yy) + (f - .5) * 1.1; mm = paso(.78, .15, r)
    for _ in range(26):
        x, y, q = R.normal(0, .42), R.normal(0, .42), R.uniform(.012, .05); mm = np.maximum(mm, .8 * paso(q, q * .5, np.hypot(xx - x, yy - y)))
    C[n] = celda((.018, .016, .015), mm * (.75 + .3 * g2) * borde(), rug=np.clip(.85 - .25 * mm, .3, 1))
# piel de cocodrilo: bordes de Voronoi deformado
P = R.uniform(-1.1, 1.1, (95, 2)); wx, wy = xx + (ruido(9) - .5) * .22, yy + (ruido(9) - .5) * .22
D = np.sort(np.stack([np.hypot(wx - a, wy - b) for a, b in P]), 0); ed = D[1] - D[0]
m = paso(.020, .004, ed) * paso(.98, .45, np.hypot(xx, yy) + (g1 - .5) * .9); C["grietas"] = celda((.03, .028, .026), m * .92, 1 - blur(m, 1.2), 7.)
m = trazo(4, 4.2, .10); C["grieta"] = celda((.03, .028, .026), m * .95 * paso(1, .9, np.abs(yy)), 1 - blur(m, 1.2), 7.)
m = blur(trazo(26, 3.6), 1.5); m = paso(.35, .6, m + (g2 - .5) * .25); C["chapopote"] = celda((.022, .022, .024), m * paso(1, .93, np.abs(yy)), blur(m, 5), 7., .72)
w = (ruido(5) - .5) * .10; b = np.maximum(np.abs(xx), np.abs(yy)) + w; m = paso(.90, .86, b); filo = paso(.80, .86, b) * m
C["bache_tapado"] = celda((np.array([.062, .062, .065]) * (.55 + .9 * ruido(90, 3))[..., None]) * (1 - .5 * filo[..., None]), m * (.82 + .15 * filo), blur(m, 4) * .9 + ruido(110, 2) * .12, 9., .86)
r = np.hypot(xx, yy * 1.15) + (ruido(5) - .5) * .75; h = paso(.35, .72, r); m = paso(.86, .70, r); ped = ruido(70, 3)
C["bache"] = celda((np.array([.15, .13, .105]) * (.45 + ped[..., None] * 1.1)) * (.55 + .45 * h[..., None]), m, h + ped * .10, 16., .95)
m = sum(paso(.16, .10, np.abs(np.abs(xx) - .0 - s * .55)) for s in (1,)) * (.35 + .65 * (np.abs(((xx * 24) % 1) - .5) < .32)); m = blur(m, 1.5) * paso(1, .3, yy) * paso(-1, -.8, yy) * (.5 + .6 * g2)
C["derrape"] = celda((.02, .02, .02), m * .75, rug=.7)
fu = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf", 300)
C["flecha"] = pinta(lambda d: (d.rectangle([232, 200, 280, 500], fill=255), d.polygon([(256, 10), (345, 215), (167, 215)], fill=255)))
C["flecha_der"] = pinta(lambda d: (d.rectangle([170, 230, 215, 500], fill=255), d.rectangle([170, 190, 330, 235], fill=255), d.polygon([(500, 212), (320, 120), (320, 305)], fill=255)))
def alto(d):
    im = Image.new("L", (700, 320)); ImageDraw.Draw(im).text((350, 160), "ALTO", font=fu, fill=255, anchor="mm"); d._image.paste(im.crop(im.getbbox()).resize((470, 480)), (21, 16))
C["alto"] = pinta(alto)
m = (np.abs(xx) < .93) & (np.abs(yy) < .93); j = (np.maximum(np.abs(xx), np.abs(yy)) > .80) & (np.maximum(np.abs(xx), np.abs(yy)) < .84); h = blur(1 - j * 1., 1.5)
C["registro"] = celda(np.array([.33, .32, .30]) * (.7 + .5 * ruido(30))[..., None] * h[..., None], m * 1., h + ruido(60, 3) * .1, 8.)
m = np.zeros((N, N))
for _ in range(70):
    y = R.uniform(-.9, .9); q = R.uniform(.015, .07); m = np.maximum(m, R.uniform(.4, 1) * paso(q, q * .4, np.hypot(xx - R.normal(0, .07), yy - y)))
C["goteo"] = celda((.02, .018, .016), m * .8, rug=.5)
C["polvo"] = celda(np.array([.36, .30, .22]) * (.8 + .4 * g2)[..., None], paso(.25, .85, ruido(3) * .55 + ruido(60, 3) * .45) * paso(1, .2, np.abs(yy)) * paso(1, .4, np.abs(xx)) * .75, rug=.97)
al, no = np.zeros((2048, 2048, 4)), np.zeros((2048, 2048, 3))
for i, n in enumerate(CELDAS):
    c, a, nn, ru = C[n]; f = 4; s = (slice(i // 4 * N, i // 4 * N + N), slice(i % 4 * N, i % 4 * N + N)); k = np.ones((N, N)); k[:f] = k[-f:] = 0; k[:, :f] = k[:, -f:] = 0
    lin = np.clip(c, 0, 1) ** (1 / 2.2)
    al[s] = np.dstack([np.broadcast_to(lin, (N, N, 3)), a * k]); no[s] = np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, ru])
Image.fromarray((np.clip(al, 0, 1) * 255).astype("u1")).save(OUT + "detalle_albedo.png"); Image.fromarray((np.clip(no, 0, 1) * 255).astype("u1")).save(OUT + "detalle_normal.png")
fo = Image.new("RGBA", (2048, 2048), (96, 94, 92, 255)); fo.alpha_composite(Image.open(OUT + "detalle_albedo.png")); w = Image.new("RGB", (2048, 1024)); w.paste(fo.convert("RGB").resize((1024, 1024)), (0, 0)); w.paste(Image.open(OUT + "detalle_normal.png").resize((1024, 1024)), (1024, 0)); w.save("/private/tmp/claude-501/s/733556962824/scratchpad/atlas.jpg")
