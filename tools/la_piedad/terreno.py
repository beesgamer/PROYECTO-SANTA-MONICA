"""Datos base de La Piedad en metros locales: x = este, y = norte, origen 20.3410 N, 102.0204 O."""
import json, math, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

AQUI = os.path.dirname(os.path.abspath(__file__)) + "/datos/"
LAT, LON = 20.3410, -102.0204
MX = 111320 * math.cos(math.radians(LAT)) * 1.00118
MY = 110700.0
NIVEL_RIO = 1668.5  # Elevación real del agua: Y = 0 en el juego.


def local(lat, lon):
    return ((lon - LON) * MX, (lat - LAT) * MY)


OSM = json.load(open(AQUI + "osm.json"))
for via in OSM:
    via["m"] = [local(*p) for p in via["geom"]]
EDIFICIOS = [Polygon([local(c[1], c[0]) for c in anillo]).buffer(0) for anillo in json.load(open(AQUI + "edificios.json"))]
POR_ID = {via["id"]: via for via in OSM}

# Polígono medido en Google Earth (captura del 15/12/2026).
POLIGONO = Polygon([(13.6, -235.0), (-288.8, -35.7), (-264.8, 219.5), (-213.2, 280.1), (257.8, 163.3), (351.3, -32.4)])

# Orillas del Lerma: ciudad (sur) y Santa Ana (norte), de oeste a este.
ORILLA_SUR = [(-420, 372), (-340, 322), (-300, 303), (-267, 288), (-225, 272), (-195, 264), (-170, 246), (-140, 231), (-100, 216), (-75, 211), (-37, 211), (-5, 208), (25, 209), (50, 209), (85, 204), (110, 200), (157, 194), (192, 188), (225, 178), (248, 171), (266, 161), (284, 136), (304, 95), (317, 57), (334, 10), (350, -31), (357, -63), (369, -93), (374, -122), (379, -166), (383, -200), (384, -300), (384, -420)]
ORILLA_NORTE = [(-405, 400), (-330, 350), (-290, 324), (-250, 306), (-225, 294), (-200, 283), (-170, 270), (-125, 257), (-87, 247), (-50, 238), (-17, 233), (25, 230), (50, 230), (75, 230), (119, 226), (170, 221), (207, 213), (248, 195), (272, 180), (292, 162), (307, 136), (323, 107), (337, 72), (354, 28), (361, -5), (369, -34), (378, -72), (387, -108), (395, -152), (401, -196), (404, -300), (404, -420)]
RIO = Polygon(ORILLA_SUR + ORILLA_NORTE[::-1])


def _dem():
    xs, ys = [7096, 7097, 7098], [14491, 14492, 14493]
    t = np.vstack([np.hstack([np.asarray(Image.open(f"{AQUI}{x}_{y}.png").convert("RGB")).astype(float) for x in xs]) for y in ys])
    return t[..., 0] * 256 + t[..., 1] + t[..., 2] / 256 - 32768


PASO = 5.0
X0, Y0, NX, NY = -520.0, -480.0, 211, 201


def _malla():
    """Relieve suavizado (SRTM trae ±2 m de ruido por techos) y calibrado con las elevaciones de Google Earth."""
    h = _dem()
    x, y = np.meshgrid(X0 + PASO * np.arange(NX), Y0 + PASO * np.arange(NY))
    lon, lat, n = x / MX + LON, y / MY + LAT, 2**15
    u = ((lon + 180) / 360 * n - 7096) * 256 - 0.5
    v = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - 14491) * 256 - 0.5
    z = map_coordinates(h, [v, u], order=1, mode="nearest")
    z = gaussian_filter(z, 42.0 / PASO, mode="nearest")
    return z


_Z = _malla()


def _leer(z, x, y):
    return map_coordinates(z, [(np.asarray(y, float) - Y0) / PASO, (np.asarray(x, float) - X0) / PASO], order=1, mode="nearest")


SESGO = 3.35  # SRTM mide techos: con esta resta, plaza y mediana dan lo que marca Google Earth.


def cota(x, y):
    """Altura de la calle (Y del juego) en un punto o arreglo de puntos."""
    return _leer(_Z, np.atleast_1d(x), np.atleast_1d(y)) - SESGO - NIVEL_RIO
