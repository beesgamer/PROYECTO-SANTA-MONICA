"""Haz de los faros (proyector de VehicleHeadlight): python3 tools/generar_haz_faros.py → assets/textures/vehicles/haz_faros.png
Luz baja: corte arriba (a la derecha sube un poco), dos focos que se juntan y caída suave a los lados y al pie."""
import os
import numpy as np
from PIL import Image
N = 512
y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1          # y: -1 arriba … 1 abajo
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
foco = lambda cx, cy, sx, sy: np.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2))
h = .75 * foco(-.17, .07, .2, .1) + .75 * foco(.17, .06, .2, .1) + .2 * foco(0, .14, .5, .2) + .035 * foco(0, .4, .62, .5)
corte = -.04 - .05 * ss(.05, .35, x)
h *= .035 + .965 * ss(0, .075, y - corte)               # por encima del corte queda un resto muy tenue
h *= 1 - ss(.75, .98, np.hypot(x, y))
h = np.clip(h / h.max(), 0, 1) ** (1 / 2.2)
h = h + np.random.default_rng(3).uniform(-.5, .5, h.shape) / 255 * (h > .01)
c = np.stack([h, h * .99, h * .965], -1)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
Image.fromarray((np.clip(c, 0, 1) * 255).astype("u1")).save("assets/textures/vehicles/haz_faros.png")
