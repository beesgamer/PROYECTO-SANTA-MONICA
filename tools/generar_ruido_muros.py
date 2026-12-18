"""Ruido en mosaico de los muros (assets/textures/architecture/ruido_muros.png, 512 px).

    python3 tools/generar_ruido_muros.py      (solo numpy y pillow)
R = manchas amplias, G = escurrimientos verticales, B = grano medio. Lo lee muro_comun.gdshaderinc.
"""
import os

import numpy as np
from PIL import Image

N = 512
rng = np.random.default_rng(11)


def ruido(beta, estira=(1, 1), corte=0):
    fy, fx = np.fft.fftfreq(N) * N * estira[0], np.fft.rfftfreq(N) * N * estira[1]
    f = np.hypot(fy[:, None], fx[None])
    f[0, 0] = 1
    a = f ** -beta
    a[f < corte] = 0
    a[0, 0] = 0
    n = np.fft.irfft2(a * np.exp(2j * np.pi * rng.random(f.shape)), (N, N))
    return np.clip(0.5 + n / n.std() * 0.19, 0, 1)


if __name__ == "__main__":
    im = np.stack([ruido(1.6), ruido(1.0, (10, 1)), ruido(1.05, corte=4)], -1)
    destino = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "textures", "architecture")
    os.makedirs(destino, exist_ok=True)
    Image.fromarray((im * 255).astype(np.uint8)).save(os.path.join(destino, "ruido_muros.png"))
