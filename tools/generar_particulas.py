"""Texturas de partículas (Pillow + numpy).

    python3 tools/generar_particulas.py <carpeta con los flipbooks de Unity Labs descomprimidos>

Convierte a PNG los flipbooks CC0 de Unity Labs (docs/CREDITOS_ARTE.md) y dibuja las propias:
fogonazo, agujero de bala y quemadura del suelo. Después: --import.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SALIDA = Path(__file__).resolve().parent.parent / "assets/textures/particles"
FLIPBOOKS = {
    "Explosion02HD/Explosion02HD_5x5.tga": "explosion_5x5.png",
    "Explosion01-light-nofire/Explosion01-light-nofire_5x5.tga": "bocanada_5x5.png",
    "WispySmoke01/WispySmoke01_8x8.tga": "humo_8x8.png",
    "Flame02/Flame02_16x4.tga": "llama_16x4.png",
}
azar = np.random.default_rng(7)


def ruido(n: int, celdas: int, octavas: int = 4) -> np.ndarray:
    """Ruido suave 0..1 de n x n."""
    total, peso, suma = np.zeros((n, n)), 1.0, 0.0
    for _ in range(octavas):
        capa = Image.fromarray(azar.random((celdas, celdas)).astype(np.float32), mode="F")
        total += peso * np.asarray(capa.resize((n, n), Image.Resampling.BICUBIC))
        suma += peso
        peso *= 0.5
        celdas *= 2
    return np.clip(total / suma, 0.0, 1.0)


def polar(n: int) -> tuple[np.ndarray, np.ndarray]:
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2.0 - 1.0
    return np.hypot(x, y), np.arctan2(y, x)


def paso(a: float, b: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def guardar(nombre: str, rgb: np.ndarray, alfa: np.ndarray) -> None:
    datos = np.dstack([rgb, alfa[..., None]]) if rgb.ndim == 3 else np.dstack([rgb] * 3 + [alfa])
    Image.fromarray((np.clip(datos, 0, 1) * 255).astype(np.uint8), "RGBA").save(SALIDA / nombre)


def fogonazo(n: int = 256) -> None:
    """Estrella irregular de gas ardiendo: núcleo blanco y lenguas naranjas."""
    r, a = polar(n)
    largo = np.zeros_like(r)
    for _ in range(9):
        centro, ancho, alcance = azar.uniform(-np.pi, np.pi), azar.uniform(0.10, 0.26), azar.uniform(0.45, 0.95)
        giro = np.abs((a - centro + np.pi) % (2 * np.pi) - np.pi)
        largo = np.maximum(largo, alcance * np.exp(-(giro / ancho) ** 2))
    largo = np.maximum(largo, 0.34) * (0.75 + 0.5 * ruido(n, 8))
    calor = np.clip(1.0 - r / np.maximum(largo, 0.01), 0.0, 1.0)
    rgb = np.dstack([paso(0.0, 0.15, calor), paso(0.05, 0.55, calor) * 0.95, paso(0.3, 0.8, calor) * 0.85])
    guardar("fogonazo.png", rgb, paso(0.0, 0.35, calor) * (1.0 - paso(0.85, 1.0, r)))


def agujero(n: int = 128) -> None:
    """Impacto en muro: orificio oscuro, cráter claro de borde roto y polvo alrededor."""
    r, a = polar(n)
    roto = r * (0.75 + 0.6 * ruido(n, 7))
    hueco, crater = 1.0 - paso(0.10, 0.17, roto), 1.0 - paso(0.34, 0.42, roto)
    luz = 0.62 + 0.22 * np.sin(a + 0.8) * paso(0.12, 0.35, roto) + 0.25 * (ruido(n, 20) - 0.5)
    rgb = luz * (1.0 - hueco) + 0.025 * hueco
    polvo = 0.22 * (1.0 - paso(0.35, 0.8, roto))
    guardar("agujero_bala.png", np.dstack([rgb, rgb * 0.97, rgb * 0.92]), np.maximum(np.maximum(hueco, crater * 0.9), polvo))


def quemadura(n: int = 512) -> None:
    r, a = polar(n)
    borde = r * (0.7 + 0.65 * ruido(n, 6, 5))
    rayos = ruido(n, 24) * 0.5 + 0.5
    alfa = (1.0 - paso(0.22, 0.78, borde)) * (0.7 + 0.3 * rayos) * (1.0 - paso(0.82, 1.0, r))
    tono = 0.02 + 0.05 * ruido(n, 30)
    guardar("quemadura.png", np.dstack([tono, tono * 0.95, tono * 0.9]), alfa * 0.93)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:
        for origen, destino in FLIPBOOKS.items():
            Image.open(Path(sys.argv[1]) / origen).convert("RGBA").save(SALIDA / destino, optimize=True)
    fogonazo()
    agujero()
    quemadura()
