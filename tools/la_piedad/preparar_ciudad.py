"""Blocking de toda La Piedad, la periferia y Santa Ana Pacueco: crea datos_ciudad/ciudad.json + ciudad.bin, que lee
tools/build_ciudad.gd. No toca las tres zonas vestidas: todo lo que cae en su huella (suelo, río, manzanas) se recorta.

Uso (numpy, scipy, pillow y shapely >= 2.1):
    uv run --python 3.12 --with "shapely>=2.1" --with numpy --with scipy --with pillow python tools/la_piedad/preparar_ciudad.py

Fuentes (datos_ciudad/): osm.json (Overpass, © colaboradores de OpenStreetMap, ODbL), edificios.json (Overture Maps,
ODbL) y relieve/ (Terrain Tiles z15, Mapzen/AWS). Mismo origen y mismos ejes que terreno.py: x = este, y = norte.
En el juego: X = x, Y = altura (0 = agua del Lerma), Z = -y.

Formato de ciudad.bin: float32. Vértices de 11 valores (posición, normal, color, UV2) y después los índices (uint32).
Cada malla de ciudad.json dice dónde empiezan sus vértices y sus índices; las posiciones van respecto al centro de su sector.
"""
import json, math, os, sys, zlib
from types import SimpleNamespace
import numpy as np
import shapely
from PIL import Image
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, minimum_filter, binary_dilation
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

AQUI = os.path.dirname(os.path.abspath(__file__)) + "/"
FUENTE = AQUI + "datos_ciudad/"
LAT, LON = 20.3410, -102.0204
MX = 111320 * math.cos(math.radians(LAT)) * 1.00118
MY = 110700.0
NIVEL_RIO = 1668.5
SESGO = 3.35  # Igual que terreno.py: SRTM mide techos.

# Extensión jugable (m locales) y rejillas.
XMIN, XMAX, YMIN, YMAX = -5600.0, 4600.0, -4500.0, 4300.0
SECTOR = 1000.0
TROZO = 250.0
PASO = 10.0
MEZCLA = 60.0  # Metros en los que el relieve nuevo se funde con el borde de las zonas vestidas.

ASFALTO = {"motorway": 16, "trunk": 14, "primary": 13, "secondary": 11, "tertiary": 9, "residential": 7.5, "unclassified": 7,
           "living_street": 6, "road": 7, "construction": 7, "service": 4.5, "motorway_link": 7, "trunk_link": 7,
           "primary_link": 7, "secondary_link": 6.5, "tertiary_link": 6}
ADOQUIN = {"pedestrian": 5, "footway": 2.5, "steps": 2.5, "cycleway": 2.5}
TERRACERIA = {"track": 3.5, "path": 1.8, "bridleway": 2}
CONDUCIBLE = {"motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "road",
              "construction", "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
CON_BANQUETA = {"primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "primary_link",
                "secondary_link", "tertiary_link", "road"}
BANQUETA = 1.8
ALTO_BANQUETA = 0.14
SOBRE_ASFALTO = 0.04

FACHADAS = [(0.87, 0.82, 0.73), (0.8, 0.68, 0.55), (0.84, 0.76, 0.62), (0.74, 0.71, 0.67), (0.78, 0.61, 0.51),
            (0.9, 0.87, 0.81), (0.86, 0.72, 0.5), (0.7, 0.52, 0.45), (0.62, 0.7, 0.66), (0.85, 0.66, 0.6)]
LADRILLO = [(0.62, 0.38, 0.27), (0.58, 0.34, 0.25), (0.66, 0.44, 0.32)]
TECHOS = [(0.62, 0.6, 0.57), (0.55, 0.53, 0.5), (0.6, 0.42, 0.33), (0.68, 0.66, 0.62)]
C_CAMPO, C_PARCELA, C_URBANO, C_PARQUE, C_PANTEON = (0.46, 0.47, 0.3), (0.52, 0.47, 0.33), (0.55, 0.5, 0.42), (0.34, 0.48, 0.24), (0.45, 0.5, 0.38)
C_BALASTO, C_ARROYO = (0.55, 0.53, 0.5), (1.0, 1.0, 1.0)


def local(lat, lon):
    return ((lon - LON) * MX, (lat - LAT) * MY)


def h1(*v):
    """Azar fijo a partir de números (la misma casa siempre sale igual)."""
    return (zlib.crc32(np.asarray(v, np.float32).tobytes()) & 0xFFFFFF) / 0xFFFFFF


# ====================================================================================
# Relieve
# ====================================================================================

def relieve_bruto():
    tiles = sorted(f for f in os.listdir(FUENTE + "relieve") if f.endswith(".png"))
    xs = sorted({int(f.split("_")[0]) for f in tiles}); ys = sorted({int(f.split("_")[1][:-4]) for f in tiles})
    t = np.vstack([np.hstack([np.asarray(Image.open(f"{FUENTE}relieve/{x}_{y}.png").convert("RGB")).astype(float) for x in xs]) for y in ys])
    return t[..., 0] * 256 + t[..., 1] + t[..., 2] / 256 - 32768, xs[0], ys[0]


GX = np.arange(XMIN, XMAX + PASO / 2, PASO)
GY = np.arange(YMIN, YMAX + PASO / 2, PASO)


def malla_relieve():
    dem, tx, ty = relieve_bruto()
    x, y = np.meshgrid(GX, GY)
    lon, lat, n = x / MX + LON, y / MY + LAT, 2**15
    u = ((lon + 180) / 360 * n - tx) * 256 - 0.5
    v = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - ty) * 256 - 0.5
    z = map_coordinates(dem, [v, u], order=1, mode="nearest")
    bruto = z - SESGO - NIVEL_RIO
    return gaussian_filter(z, 42.0 / PASO, mode="nearest") - SESGO - NIVEL_RIO, bruto


def leer(z, x, y):
    return map_coordinates(z, [(np.asarray(y, float) - YMIN) / PASO, (np.asarray(x, float) - XMIN) / PASO], order=1, mode="nearest")


def mascara(geom):
    x, y = np.meshgrid(GX, GY)
    return shapely.contains_xy(geom, x, y) if geom is not None and not geom.is_empty else np.zeros(x.shape, bool)


# ====================================================================================
# Zonas vestidas (no se tocan)
# ====================================================================================

# Zonas vestidas añadidas después (tools/la_piedad/preparar_sector.py), con el formato de mapa.json.
ZONAS_NUEVAS = [AQUI + "datos/sector_05_04"]


def fuentes_vestidas(extra=None):
    """mapa.json y las zonas nuevas que ya existen, en el orden en que se unen sus redes."""
    return [AQUI + "datos/mapa"] + [f for f in (extra or []) if os.path.exists(f + ".json")]


def red_vestida(extra=None):
    """Red de calles de todas las zonas vestidas, en un solo grafo (mismo orden que build_ciudad.gd)."""
    puntos, enlaces = [], []
    for f in fuentes_vestidas(extra):
        r = json.load(open(f + ".json"))["red_calles"]
        # "uniones": pares (punto de mapa.json, punto propio) donde la zona nueva toca la red original.
        for a, k in zip(r.get("uniones", [])[::2], r.get("uniones", [])[1::2]):
            enlaces += [int(a), int(k) + len(puntos)]
        enlaces += [int(i) + len(puntos) for i in r["enlaces"]]
        puntos += r["puntos"]
    return dict(puntos=puntos, enlaces=enlaces)


def zonas_existentes(extra=None):
    """Huella de las zonas vestidas (en x, y locales), sus alturas de suelo, la red de calles y lo que hay que conservar."""
    tris, arriba, fondo, solidos, jugables = [], [], [], [], []
    for f in fuentes_vestidas(extra):
        m = json.load(open(f + ".json"))
        v = np.fromfile(f + ".bin", dtype="<f4").reshape(-1, 6)
        jugables.append(Polygon([(q[0], -q[1]) for q in m["limites"]]) if m.get("region") is None else shapely.from_geojson(json.dumps(m["region"])))
        _leer_mallas(m, v, tris, arriba, fondo, solidos)
    return _huella(tris, arriba, fondo, solidos, jugables, red_vestida(extra))


def _leer_mallas(m, v, tris, arriba, fondo, solidos):
    for e in m["mallas"]:
        if e["tipo"] in ("arboles", "troncos", "pintura"):
            continue
        # mapa.bin guarda posiciones globales: `origen` solo lo resta build_santa_monica.gd al crear la malla.
        t = v[e["desde"]:e["desde"] + e["vertices"], :3].reshape(-1, 3, 3)
        tris.append(t)
        if e["tipo"] == "suelo":
            nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            arriba.append(t[np.abs(nrm[:, 1]) > 0.5 * np.linalg.norm(nrm, axis=1)].reshape(-1, 3))
        if e["tipo"] == "fondo":
            fondo.append(t)
        if e["tipo"] in ("fondo", "manzana"):
            solidos.append(t)


def _huella(tris, arriba, fondo, solidos, jugables, red):
    t = np.concatenate(tris)
    polys = shapely.polygons(np.stack([t[:, :, 0], -t[:, :, 2]], -1))
    polys = polys[shapely.area(polys) > 1e-4]
    huella = shapely.union_all(polys).buffer(0.25)
    partes = huella.geoms if huella.geom_type == "MultiPolygon" else [huella]
    huella = unary_union([Polygon(p.exterior) for p in partes]).simplify(0.2)
    arriba = np.unique(np.round(np.concatenate(arriba), 2), axis=0)
    alturas = (LinearNDInterpolator(np.c_[arriba[:, 0], -arriba[:, 2]], arriba[:, 1]), NearestNDInterpolator(np.c_[arriba[:, 0], -arriba[:, 2]], arriba[:, 1]))
    jugable = unary_union([j if j.is_valid else j.buffer(0) for j in jugables])
    # Planta de lo construido (manzanas y predios de fondo): las uniones de la red no deben cruzarla.
    s = np.concatenate(solidos)
    ps = shapely.polygons(np.stack([s[:, :, 0], -s[:, :, 2]], -1))
    construido = shapely.union_all(ps[shapely.area(ps) > 0.05]).buffer(-0.3)
    return huella, alturas, red, jugable, np.concatenate(fondo) if fondo else np.zeros((0, 3, 3)), construido


def altura_existente(alturas, x, y):
    lin, cerca = alturas
    h = lin(x, y)
    falta = np.isnan(h)
    if falta.any():
        h[falta] = cerca(np.asarray(x)[falta], np.asarray(y)[falta])
    return h


# ====================================================================================
# OSM
# ====================================================================================

def leer_osm():
    datos = json.load(open(FUENTE + "osm.json"))
    vias, agua_pol = [], []
    for e in datos:
        if e["type"] == "way" and "geometry" in e:
            e["m"] = [local(*p) for p in e["geometry"]]
            vias.append(e)
        elif e["type"] == "relation" and e.get("tags", {}).get("natural") == "water":
            fuera = [LineString([local(*p) for p in mb["geometry"]]) for mb in e["members"] if mb.get("role", "outer") != "inner" and "geometry" in mb]
            dentro = [LineString([local(*p) for p in mb["geometry"]]) for mb in e["members"] if mb.get("role") == "inner" and "geometry" in mb]
            pol = unary_union(list(polygonize(unary_union(fuera))))
            if dentro:
                pol = pol.difference(unary_union(list(polygonize(unary_union(dentro)))))
            agua_pol.append(pol)
    return vias, agua_pol


def poligono_via(via):
    pts = via["m"]
    if len(pts) >= 4 and via["nodes"][0] == via["nodes"][-1]:
        return Polygon(pts).buffer(0)
    return None


# ====================================================================================
# Salida
# ====================================================================================

class Salida:
    def __init__(self):
        self.v, self.i, self.mallas, self.nv, self.ni = [], [], [], 0, 0

    def malla(self, info, pos, nrm, col, uv2, idx, centro):
        if len(idx) == 0:
            return
        pos = np.asarray(pos, np.float32).copy()
        pos[:, 0] -= centro[0]; pos[:, 2] -= centro[2]
        bloque = np.hstack([pos, np.asarray(nrm, np.float32), np.asarray(col, np.float32), np.asarray(uv2, np.float32)])
        info = dict(info, desde=self.nv, vertices=len(pos), idx_desde=self.ni, indices=len(idx))
        self.v.append(bloque); self.i.append(np.asarray(idx, np.uint32))
        self.nv += len(pos); self.ni += len(idx)
        self.mallas.append(info)

    def guardar(self, extra):
        v = np.concatenate(self.v).astype("<f4"); i = np.concatenate(self.i).astype("<u4")
        with open(FUENTE + "ciudad.bin", "wb") as f:
            f.write(v.tobytes()); f.write(i.tobytes())
        json.dump(dict(extra, mallas=self.mallas, total_vertices=self.nv, total_indices=self.ni, stride=11), open(FUENTE + "ciudad.json", "w"))
        print(f"ciudad.bin: {self.nv} vértices, {self.ni // 3} triángulos, {os.path.getsize(FUENTE + 'ciudad.bin') / 1e6:.0f} MB")


class Lote:
    """Triángulos indexados de una capa de un trozo."""
    def __init__(self):
        self.p, self.n, self.c, self.u, self.i = [], [], [], [], []
        self.k = 0

    def add(self, p, n, c, u, idx):
        p = np.asarray(p, float)
        self.p.append(p); self.n.append(np.broadcast_to(np.asarray(n, float), p.shape) if np.ndim(n) == 1 else np.asarray(n, float))
        self.c.append(np.broadcast_to(np.asarray(c, float), p.shape) if np.ndim(c) == 1 else np.asarray(c, float))
        self.u.append(np.zeros((len(p), 2)) if u is None else np.asarray(u, float))
        self.i.append(np.asarray(idx, np.int64) + self.k)
        self.k += len(p)

    def quad(self, a, b, c, d, color, uv=None, fuera=None):
        """a-b-c-d en sentido antihorario visto desde fuera (o en cualquier orden si se da `fuera`, la dirección hacia la que mira)."""
        n = np.cross(np.subtract(b, a), np.subtract(d, a))
        ln = np.linalg.norm(n)
        if ln < 1e-9:
            return
        if fuera is not None and np.dot(n, fuera) < 0:
            a, b, c, d = a, d, c, b
            n = -n
            if uv is not None:
                uv = [uv[0], uv[3], uv[2], uv[1]]
        self.add([a, b, c, d], n / ln, color, uv, [0, 2, 1, 0, 3, 2])

    def vaciar(self, salida, info, centro):
        if self.k:
            salida.malla(info, np.concatenate(self.p), np.concatenate(self.n), np.concatenate(self.c), np.concatenate(self.u), np.concatenate(self.i), centro)


def triangular(pol):
    """Triángulos (N, 3, 2) de un polígono, con sus aristas cada 10 m para que sigan el relieve (suavizado a 42 m)."""
    pol = solo_poligonos(pol)
    if pol.is_empty or pol.area < 0.05:
        return np.zeros((0, 3, 2))
    out = []
    for parte in shapely.get_parts(pol):
        parte = parte.segmentize(10.0)
        try:
            tris = shapely.get_parts(shapely.constrained_delaunay_triangles(parte))
        except shapely.errors.GEOSException:
            # Polígono que GEOS no sabe recortar: Delaunay de sus vértices y se quedan los triángulos de dentro.
            limpio = parte.buffer(0.01).buffer(-0.01).simplify(0.02)
            tris = [t for t in shapely.get_parts(shapely.delaunay_triangles(limpio)) if limpio.contains(t.representative_point())]
        out += [np.asarray(t.exterior.coords)[:3] for t in tris if t.area > 1e-4]
    return np.asarray(out) if out else np.zeros((0, 3, 2))


def superficie(lote, pol, altura, dy, color):
    t = triangular(pol)
    if len(t) == 0:
        return
    xy = t.reshape(-1, 2)
    y = altura(xy[:, 0], xy[:, 1]) + dy
    p = np.c_[xy[:, 0], y, -xy[:, 1]]
    # Antihorario en (x, y) local = antihorario visto desde arriba con Z = -y: hay que invertir el orden.
    idx = np.arange(len(p)).reshape(-1, 3)
    area = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])
    idx = np.where((area > 0)[:, None], idx[:, [0, 2, 1]], idx)
    lote.add(p, (0, 1, 0), color, None, idx.ravel())


def hacia_fuera(pol, p0, p1):
    """Dirección (en el juego) que sale del polígono por la arista p0-p1."""
    t = p1 - p0
    n = np.array([t[1], -t[0]]) / (np.hypot(*t) + 1e-12)
    m = (p0 + p1) / 2 + n * 0.05
    if pol.contains(Point(m)):
        n = -n
    return np.array([n[0], 0.0, -n[1]])


def solo_poligonos(g):
    partes = [p for p in shapely.get_parts(g) if p.geom_type == "Polygon" and not p.is_empty]
    if any(p.geom_type == "GeometryCollection" for p in shapely.get_parts(g)):
        partes = [q for p in shapely.get_parts(g) for q in shapely.get_parts(p) if q.geom_type == "Polygon"]
    return MultiPolygon(partes) if partes else Polygon()


def anillos(pol):
    for p in shapely.get_parts(solo_poligonos(pol)):
        yield np.asarray(p.exterior.coords), True
        for r in p.interiors:
            yield np.asarray(r.coords), False


# ====================================================================================
# Principal
# ====================================================================================

def relieve_y_agua(extra=None):
    """Relieve de la ciudad con el Lerma excavado y fundido con el borde de las zonas vestidas (y, si se da,
    con las zonas nuevas de `extra`: lista de rutas sin extensión a .json/.bin con el formato de mapa.json)."""
    print("Relieve…")
    h, bruto = malla_relieve()
    huella, alturas, red_base, jugable, fondo, construido = zonas_existentes(extra)
    print(f"Zonas vestidas: {huella.area / 1e4:.1f} ha excluidas")
    gx, gy = np.meshgrid(GX, GY)
    en_huella = shapely.contains_xy(huella, gx, gy)

    # --- Agua: el Lerma (polígonos) se excava; arroyos y zanjas son tiras sobre el suelo.
    vias, agua_rel = leer_osm()
    marcar_pasos_superiores(vias)
    lerma = [p for p in agua_rel]
    for via in vias:
        t = via["tags"]
        if t.get("natural") == "water" or t.get("waterway") == "riverbank":
            p = poligono_via(via)
            if p is not None:
                lerma.append(p)
    lerma = unary_union(lerma).buffer(0)
    rios = unary_union([LineString(v["m"]).buffer(22) for v in vias if v["tags"].get("waterway") == "river"])
    lerma = unary_union([lerma, rios.difference(lerma.buffer(30))]).simplify(1.0)
    arroyos = unary_union([LineString(v["m"]).buffer({"stream": 2.0, "ditch": 1.0, "drain": 1.0, "canal": 4.0}.get(v["tags"]["waterway"], 1.5))
                           for v in vias if v["tags"].get("waterway") in ("stream", "ditch", "drain", "canal")]).difference(lerma)
    zona = box(XMIN, YMIN, XMAX, YMAX)
    lerma = lerma.intersection(zona)
    m_lerma = mascara(lerma)
    # Nivel del agua: lo más bajo del relieve en el cauce, suavizado (SRTM es ruidoso sobre el agua).
    bajo = np.where(m_lerma, bruto, np.inf)
    bajo = minimum_filter(bajo, size=21)
    peso = gaussian_filter(np.isfinite(bajo).astype(float), 12)
    nivel = gaussian_filter(np.where(np.isfinite(bajo), bajo, 0), 12) / np.maximum(peso, 1e-6)
    # Cerca de las zonas vestidas el agua está en Y = 0.
    dist_huella = distance_transform_edt(~en_huella) * PASO
    w = np.clip(dist_huella / 500.0, 0, 1)
    nivel = nivel * w
    d_agua, (iy, ix) = distance_transform_edt(~m_lerma, return_indices=True)
    d_agua *= PASO
    nivel_cerca = nivel[iy, ix]
    # La orilla se rebaja hacia el agua, salvo en los accesos de los puentes (el tablero arranca en su altura real).
    accesos = unary_union([LineString(v["m"]) for v in vias if v["tags"].get("bridge") in ("yes", "viaduct") and "highway" in v["tags"] and len(v["m"]) >= 2 and not v.get("paso_superior")])
    m_accesos = mascara(accesos.buffer(30))
    excavado = np.where(m_lerma, np.minimum(h, nivel - 2.5), np.where((d_agua < 25) & ~m_accesos, np.minimum(h, nivel_cerca + 0.35 + d_agua * 0.12), h))
    h = excavado

    # --- Fundido con las zonas vestidas: dentro de la huella, su propia altura; fuera, se mezcla en MEZCLA m.
    cerca = (dist_huella < MEZCLA + PASO) & ~en_huella
    if en_huella.any():
        h[en_huella] = altura_existente(alturas, gx[en_huella], gy[en_huella])
    borde = huella.boundary
    pts = shapely.points(gx[cerca], gy[cerca])
    lineas = shapely.shortest_line(pts, borde)
    q = shapely.get_coordinates(shapely.get_point(lineas, 1))
    hb = altura_existente(alturas, q[:, 0], q[:, 1])
    d = shapely.length(lineas)
    s = np.clip(d / MEZCLA, 0, 1); s = s * s * (3 - 2 * s)
    h[cerca] = hb + (h[cerca] - hb) * s
    return SimpleNamespace(h=h, bruto=bruto, m_lerma=m_lerma, d_agua=d_agua, gx=gx, gy=gy, lerma=lerma, arroyos=arroyos,
                           vias=vias, huella=huella, alturas=alturas, red_base=red_base, jugable=jugable, fondo=fondo,
                           construido=construido, nivel=nivel, zona=zona, en_huella=en_huella)


def main():
    R = relieve_y_agua(ZONAS_NUEVAS)
    h, bruto, m_lerma, d_agua, gx, gy, lerma, arroyos = R.h, R.bruto, R.m_lerma, R.d_agua, R.gx, R.gy, R.lerma, R.arroyos
    vias, huella, alturas, red_base, jugable, fondo = R.vias, R.huella, R.alturas, R.red_base, R.jugable, R.fondo
    construido, nivel, zona, en_huella = R.construido, R.nivel, R.zona, R.en_huella

    def altura(x, y):
        return leer(h, x, y)

    def altura_solape(x, y):
        """Bajo el borde de las zonas vestidas, 5 cm por debajo de su suelo."""
        return altura(x, y) - 0.05 * shapely.contains_xy(huella, np.asarray(x), np.asarray(y))

    def nivel_agua(x, y):
        return leer(nivel, x, y)

    # --- Calles.
    print("Calles…")
    asf, adoq, terr, puentes, aceras, vias_tren = [], [], [], [], [], []
    for via in vias:
        t = via["tags"]; k = t.get("highway")
        if len(via["m"]) < 2:
            continue
        if "railway" in t and t["railway"] in ("rail", "abandoned", "disused") and not t.get("tunnel"):
            vias_tren.append(LineString(via["m"]).buffer(2.2, cap_style="flat"))
            continue
        if k is None or t.get("tunnel") in ("yes", "culvert") or t.get("area") == "yes":
            continue
        ancho = ASFALTO.get(k) or ADOQUIN.get(k) or TERRACERIA.get(k)
        if ancho is None:
            continue
        if t.get("lanes", "").isdigit() and k in ASFALTO:
            ancho = max(ancho, int(t["lanes"]) * 3.3 + 1.0)
        linea = LineString(via["m"])
        pol = linea.buffer(ancho / 2, quad_segs=3)
        if t.get("bridge") in ("yes", "viaduct"):
            if not via.get("paso_superior"):
                puentes.append((via, linea, ancho))
                continue
            if k not in CONDUCIBLE:
                continue  # Puente peatonal sobre una calle: se omite en el blocking.
            # Paso superior de calle: a nivel (ver marcar_pasos_superiores).
        (asf if k in ASFALTO else adoq if k in ADOQUIN else terr).append(pol)
        if k in CON_BANQUETA:
            aceras.append((linea, ancho))
    asfalto = unary_union(asf)
    adoquin = unary_union(adoq).difference(asfalto)
    terraceria = unary_union(terr).difference(asfalto).difference(adoquin)
    tren = unary_union(vias_tren).difference(asfalto)

    print("Edificios…")
    crudos = []
    for anillo in json.load(open(FUENTE + "edificios.json")):
        try:
            p = Polygon([local(c[1], c[0]) for c in anillo[0]], [[local(c[1], c[0]) for c in r] for r in anillo[1:]]).buffer(0)
        except Exception:
            continue
        if p.area >= 15:
            crudos.append(p)
    arbol_ed = STRtree(crudos)
    centros = shapely.centroid(np.asarray(crudos))
    # Banquetas solo donde hay casas: al menos 2 edificios a menos de 30 m de la calle.
    banq = []
    for linea, ancho in aceras:
        cerca_ed = arbol_ed.query(linea.buffer(30), predicate="intersects")
        if len(cerca_ed) >= 2:
            banq.append(linea.buffer(ancho / 2 + BANQUETA, quad_segs=3))
    puente_pol = unary_union([l.buffer(a / 2, cap_style="flat") for _, l, a in puentes])
    banquetas = unary_union(banq).difference(asfalto).difference(adoquin).difference(puente_pol)
    calzadas = unary_union([asfalto, adoquin, banquetas, puente_pol])

    # La huella está 0.25 m fuera del borde real de las zonas vestidas: el suelo nuevo entra 0.35 m por debajo
    # de ese borde para no dejar rendijas. El agua no se solapa (estaría a la misma altura y parpadearía).
    fuera = huella.buffer(-0.6)
    fuera_agua = huella.buffer(0.05)
    def recorta(g):
        return g.difference(fuera).difference(lerma).intersection(zona)
    asfalto, adoquin, terraceria, banquetas, tren = map(recorta, (asfalto, adoquin, terraceria, banquetas, tren))
    arroyos = arroyos.difference(fuera_agua).difference(calzadas).intersection(zona)

    # Edificios: fuera de calles, banquetas, agua y zonas vestidas.
    centro_ciudad = np.array([0.0, 0.0])
    piezas = list(shapely.get_parts(unary_union([calzadas.buffer(0.2), lerma, huella.buffer(4), tren])))
    estorbos = STRtree(piezas)
    edificios = []
    for p in crudos:
        c = p.centroid
        if not zona.buffer(-30).contains(c):
            continue
        tocan = estorbos.query(p, predicate="intersects")
        q = p
        if len(tocan):
            q = p.difference(unary_union([piezas[j] for j in tocan]))
            q = max(shapely.get_parts(q), key=lambda g: g.area) if not q.is_empty else q
            if q.is_empty or q.area < 15 or q.area < 0.4 * p.area:
                continue
        edificios.append(q.simplify(0.25))
    print(f"{len(edificios)} de {len(crudos)} edificios")

    # --- Color del suelo por uso.
    print("Suelo…")
    usos = {"parque": [], "parcela": [], "panteon": []}
    for via in vias:
        t = via["tags"]
        pol = poligono_via(via)
        if pol is None:
            continue
        if t.get("leisure") in ("park", "garden", "pitch", "stadium", "sports_centre") or t.get("landuse") in ("grass", "recreation_ground", "meadow"):
            usos["parque"].append(pol)
        elif t.get("landuse") in ("farmland", "farmyard", "orchard"):
            usos["parcela"].append(pol)
        elif t.get("landuse") == "cemetery" or t.get("amenity") == "grave_yard":
            usos["panteon"].append(pol)
    m_urb = np.zeros(gx.shape, bool)
    cc = shapely.get_coordinates(np.asarray([e.centroid for e in edificios]))
    ix_e = np.clip(((cc[:, 0] - XMIN) / PASO).astype(int), 0, len(GX) - 1); iy_e = np.clip(((cc[:, 1] - YMIN) / PASO).astype(int), 0, len(GY) - 1)
    m_urb[iy_e, ix_e] = True
    urb = gaussian_filter(binary_dilation(m_urb, iterations=3).astype(float), 2.0)
    ruido = gaussian_filter(np.random.default_rng(7).random(gx.shape), 6)
    ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
    col = np.empty(gx.shape + (3,))
    for k in range(3):
        campo = C_CAMPO[k] + (C_PARCELA[k] - C_CAMPO[k]) * np.clip(0.5 + ruido * 0.6, 0, 1)
        col[..., k] = campo + (C_URBANO[k] - campo) * np.clip(urb * 1.4, 0, 1)
    for nombre, cdest in (("parcela", C_PARCELA), ("parque", C_PARQUE), ("panteon", C_PANTEON)):
        if usos[nombre]:
            mk = mascara(unary_union(usos[nombre]))
            col[mk] = cdest
    orilla = (d_agua < 20) & ~m_lerma
    col[orilla] = col[orilla] * 0.75 + np.array(C_PARQUE) * 0.25
    col[m_lerma] = (0.32, 0.3, 0.24)

    # Normales del relieve.
    dzdx = np.gradient(h, PASO, axis=1); dzdy = np.gradient(h, PASO, axis=0)
    nrm = np.stack([-dzdx, np.ones_like(h), dzdy], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)

    salida = Salida()
    sectores = []
    nx_s = int(math.ceil((XMAX - XMIN) / SECTOR)); ny_s = int(math.ceil((YMAX - YMIN) / SECTOR))
    capas = {"Asfalto": (asfalto, SOBRE_ASFALTO, (1, 1, 1)), "Adoquin": (adoquin, ALTO_BANQUETA * 0.3, (0.92, 0.9, 0.86)),
             "Terraceria": (terraceria, 0.03, (1, 1, 1)), "Vias": (tren, 0.08, C_BALASTO), "Arroyos": (arroyos, 0.03, C_ARROYO)}
    capa_arbol = {k: STRtree(list(shapely.get_parts(g))) if not g.is_empty else None for k, (g, _, _) in capas.items()}
    capa_partes = {k: list(shapely.get_parts(g)) for k, (g, _, _) in capas.items()}
    banq_partes = list(shapely.get_parts(banquetas)); banq_arbol = STRtree(banq_partes) if banq_partes else None
    ed_arbol = STRtree(edificios)
    asf_borde_arbol = STRtree(list(shapely.get_parts(asfalto.buffer(0.05))))
    asf_buf = list(shapely.get_parts(asfalto.buffer(0.05)))

    for sj in range(ny_s):
        for si in range(nx_s):
            x0, y0 = XMIN + si * SECTOR, YMIN + sj * SECTOR
            x1, y1 = min(x0 + SECTOR, XMAX), min(y0 + SECTOR, YMAX)
            centro = ((x0 + x1) / 2, 0.0, -(y0 + y1) / 2)
            nombre = f"Sector_{si:02d}_{sj:02d}"
            celda = box(x0, y0, x1, y1)
            toca_huella = celda.intersects(huella)
            info = dict(sector=nombre)
            # Relieve: rejilla de 10 m; las celdas que tocan la huella se recortan con ella.
            i0, i1 = int(round((x0 - XMIN) / PASO)), int(round((x1 - XMIN) / PASO))
            j0, j1 = int(round((y0 - YMIN) / PASO)), int(round((y1 - YMIN) / PASO))
            sx, sy = gx[j0:j1 + 1, i0:i1 + 1], gy[j0:j1 + 1, i0:i1 + 1]
            P = np.stack([sx, h[j0:j1 + 1, i0:i1 + 1], -sy], -1).reshape(-1, 3)
            N = nrm[j0:j1 + 1, i0:i1 + 1].reshape(-1, 3); C = col[j0:j1 + 1, i0:i1 + 1].reshape(-1, 3)
            W = i1 - i0 + 1
            idx, extra = [], Lote()
            for j in range(j1 - j0):
                for i in range(i1 - i0):
                    a = j * W + i
                    cx, cy = sx[j, i], sy[j, i]
                    if toca_huella:
                        cuad = box(cx, cy, cx + PASO, cy + PASO)
                        if fuera.contains(cuad):
                            continue
                        if huella.intersects(cuad) or fuera.intersects(cuad):
                            resto = cuad.difference(fuera)
                            if not resto.is_empty:
                                superficie(extra, resto, altura_solape, 0.0, tuple(C[a]))
                            continue
                    # (x, y) antihorario: a, a+1, a+W+1, a+W. Con Z = -y se invierte.
                    idx += [a, a + W, a + 1, a + 1, a + W, a + W + 1]
            terreno = Lote()
            terreno.add(P, N, C, None, idx)
            if extra.k:
                for p_, n_, c_, u_, i_ in zip(extra.p, extra.n, extra.c, extra.u, extra.i):
                    terreno.add(p_, n_, c_, u_, i_ - (i_.min() if len(i_) else 0))
            terreno.vaciar(salida, dict(info, tipo="terreno", capa="Terreno"), centro)
            # Altura para la colisión (HeightMapShape3D) si el sector no toca la huella.
            hm = None
            if not toca_huella:
                hm = h[j0:j1 + 1, i0:i1 + 1].round(3).tolist()
            # Terreno lejano: cada 4 celdas (40 m), para cuando la cámara vea más lejos.
            lej = Lote()
            sub = np.arange(0, j1 - j0 + 1, 4), np.arange(0, i1 - i0 + 1, 4)
            if len(sub[0]) > 1 and len(sub[1]) > 1:
                ss = np.ix_(sub[0], sub[1])
                Pl = np.stack([sx[ss], h[j0:j1 + 1, i0:i1 + 1][ss], -sy[ss]], -1).reshape(-1, 3)
                Nl = nrm[j0:j1 + 1, i0:i1 + 1][ss].reshape(-1, 3); Cl = col[j0:j1 + 1, i0:i1 + 1][ss].reshape(-1, 3)
                Wl = len(sub[1]); il = []
                for j in range(len(sub[0]) - 1):
                    for i in range(Wl - 1):
                        a = j * Wl + i
                        # Junto a las zonas vestidas, la celda de 40 m entera queda fuera (se ve de lejos).
                        if toca_huella and huella.intersects(box(sx[sub[0][j], sub[1][i]], sy[sub[0][j], sub[1][i]], sx[sub[0][j], sub[1][i]] + 4 * PASO, sy[sub[0][j], sub[1][i]] + 4 * PASO)):
                            continue
                        il += [a, a + Wl, a + 1, a + 1, a + Wl, a + Wl + 1]
                lej.add(Pl, Nl, Cl, None, il)
                lej.vaciar(salida, dict(info, tipo="terreno", capa="TerrenoLejos"), centro)

            # Capas planas por trozos de 250 m.
            for tj in range(int(math.ceil((y1 - y0) / TROZO))):
                for ti in range(int(math.ceil((x1 - x0) / TROZO))):
                    tb = box(x0 + ti * TROZO, y0 + tj * TROZO, min(x0 + (ti + 1) * TROZO, x1), min(y0 + (tj + 1) * TROZO, y1))
                    trozo = f"{ti}{tj}"
                    for capa, (g, dy, color) in capas.items():
                        arbol = capa_arbol[capa]
                        if arbol is None:
                            continue
                        sel = arbol.query(tb, predicate="intersects")
                        if not len(sel):
                            continue
                        lote = Lote()
                        pieza = unary_union([capa_partes[capa][k] for k in sel]).intersection(tb)
                        if capa == "Arroyos":
                            superficie(lote, pieza, altura, 0.03, color)
                        else:
                            superficie(lote, pieza, altura, dy, color)
                        lote.vaciar(salida, dict(info, tipo=capa.lower(), capa=capa, trozo=trozo), centro)
                    # Banquetas: superficie a +0.14, guarnición hacia la calle y faldón hacia el terreno.
                    if banq_arbol is not None:
                        sel = banq_arbol.query(tb, predicate="intersects")
                        if len(sel):
                            pieza = unary_union([banq_partes[k] for k in sel]).intersection(tb)
                            lote = Lote()
                            superficie(lote, pieza, altura, ALTO_BANQUETA, (0.95, 0.93, 0.9))
                            cerca_asf = asf_borde_arbol.query(tb, predicate="intersects")
                            asf_local = unary_union([asf_buf[k] for k in cerca_asf]) if len(cerca_asf) else Polygon()
                            for anillo, ext in anillos(pieza):
                                a2 = np.asarray(LineString(anillo).segmentize(10.0).coords)
                                for k in range(len(a2) - 1):
                                    p0, p1 = a2[k], a2[k + 1]
                                    mid = Point((p0 + p1) / 2)
                                    if not tb.buffer(-0.01).contains(mid):
                                        continue
                                    ha, hb2 = altura([p0[0], p1[0]], [p0[1], p1[1]])
                                    pega = asf_local.contains(mid)
                                    abajo = SOBRE_ASFALTO if pega else -0.1
                                    A = (p0[0], ha + ALTO_BANQUETA, -p0[1]); B = (p1[0], hb2 + ALTO_BANQUETA, -p1[1])
                                    Cq = (p1[0], hb2 + abajo, -p1[1]); D = (p0[0], ha + abajo, -p0[1])
                                    lote.quad(D, Cq, B, A, (0.85, 0.84, 0.82), fuera=hacia_fuera(pieza, p0, p1))
                            lote.vaciar(salida, dict(info, tipo="banquetas", capa="Banquetas", trozo=trozo), centro)
                    # Edificios.
                    sel = ed_arbol.query(tb)
                    lote = Lote()
                    for k in sel:
                        e = edificios[k]
                        c = e.centroid
                        if not tb.contains(c):
                            continue
                        construir_edificio(lote, e, altura, centro_ciudad)
                    lote.vaciar(salida, dict(info, tipo="edificios", capa="Blockout", trozo=trozo), centro)

            # Puentes del sector (por su punto medio).
            lote = Lote()
            for via, linea, ancho in puentes:
                mid = linea.interpolate(0.5, normalized=True)
                if not celda.contains(mid) or huella.buffer(2).intersects(linea):
                    continue
                construir_puente(lote, linea, ancho, altura, nivel_agua, lerma)
            lote.vaciar(salida, dict(info, tipo="puente", capa="Puentes"), centro)

            # Agua del Lerma.
            pieza = lerma.intersection(celda).difference(fuera_agua)
            lote = Lote()
            if not pieza.is_empty:
                superficie(lote, pieza, nivel_agua, 0.0, (1, 1, 1))
            lote.vaciar(salida, dict(info, tipo="agua", capa="Agua"), centro)

            sectores.append(dict(nombre=nombre, centro=centro, rect=[x0, y0, x1, y1], altura=hm, paso=PASO,
                                 ancho=i1 - i0 + 1, alto=j1 - j0 + 1))
            print(f"  {nombre}: {salida.nv} vértices acumulados", flush=True)

    # Colisión de los predios de fondo de las zonas vestidas (antes estaban tras el límite del mapa).
    salida_fondo = []
    for t in fondo:
        salida_fondo += t.reshape(-1).round(3).tolist()

    red = red_ciudad(vias, altura, jugable, red_base, nivel_agua, lerma, construido, calzadas)
    salida.guardar(dict(sectores=sectores, red=red, red_base=red_base, fondo=salida_fondo, extension=[XMIN, YMIN, XMAX, YMAX],
                        lerma_nivel_min=float(nivel[m_lerma].min()) if m_lerma.any() else 0.0))


def construir_edificio(lote, e, altura, centro_ciudad):
    c = e.centroid
    r1, r2, r3 = h1(c.x, c.y), h1(c.y, c.x), h1(c.x + 1, c.y)
    d = math.hypot(c.x - centro_ciudad[0], c.y - centro_ciudad[1])
    area = e.area
    if area > 1500:
        alto = 6.5 + r1 * 3.0
    else:
        p3 = 0.25 if d < 800 else 0.12 if d < 2000 else 0.04
        p2 = 0.5 if d < 2000 else 0.32
        pisos = 3 + (r1 > 0.9) if r1 < p3 else 2 if r1 < p3 + p2 else 1
        alto = pisos * 3.0 + 0.5
    if d > 1500 and r2 < 0.22:
        fachada = LADRILLO[int(r3 * len(LADRILLO)) % len(LADRILLO)]
    else:
        fachada = FACHADAS[int(r3 * len(FACHADAS)) % len(FACHADAS)]
    techo = TECHOS[int(r2 * 97) % len(TECHOS)]
    coords = shapely.get_coordinates(e.exterior)
    hs = altura(coords[:, 0], coords[:, 1])
    base, cima = float(hs.min()) - 0.4, float(hs.max()) + alto
    alto_m = cima - base
    # UV2 = ((altura sobre la calle + 2) / 18, distancia al remate / 18), como acabar_genericos.gd.
    pie, remate = (2 / 18, alto_m / 18), ((alto_m + 2) / 18, 0.0)
    for anillo, ext in anillos(e):
        for k in range(len(anillo) - 1):
            p0, p1 = anillo[k], anillo[k + 1]
            if np.hypot(*(p1 - p0)) < 0.05:
                continue
            A = (p0[0], base, -p0[1]); B = (p1[0], base, -p1[1]); Cq = (p1[0], cima, -p1[1]); D = (p0[0], cima, -p0[1])
            lote.quad(A, B, Cq, D, fachada, [pie, pie, remate, remate], fuera=hacia_fuera(e, p0, p1))
    t = triangular(e)
    if len(t):
        xy = t.reshape(-1, 2)
        p = np.c_[xy[:, 0], np.full(len(xy), cima), -xy[:, 1]]
        idx = np.arange(len(p)).reshape(-1, 3)
        area_t = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])
        idx = np.where((area_t > 0)[:, None], idx[:, [0, 2, 1]], idx)
        lote.add(p, (0, 1, 0), techo, np.tile([[(alto_m + 2) / 18, 0]], (len(p), 1)), idx.ravel())


RAMPA_PUENTE = 0.08   # pendiente hasta la altura libre
RAMPA_EXTREMO = 0.18  # pendiente máxima desde los extremos, que se quedan a la altura de su calle


def marcar_pasos_superiores(vias):
    """Marca via["paso_superior"] en los puentes que cruzan sobre otra calle. OSM solo marca como puente el claro
    (25–85 m) y los accesos son calles normales al nivel del suelo: sin terraplenes no hay altura libre, así que en el
    blocking estos cruces van a nivel (los peatonales se omiten). Solo los puentes sobre agua quedan elevados."""
    calles = [v for v in vias if v["tags"].get("highway") in CONDUCIBLE and len(v["m"]) >= 2
              and v["tags"].get("bridge") not in ("yes", "viaduct") and v["tags"].get("tunnel") not in ("yes", "culvert")]
    lineas = [LineString(v["m"]) for v in calles]
    arbol = STRtree(lineas)
    for v in vias:
        if v["tags"].get("bridge") not in ("yes", "viaduct") or "highway" not in v["tags"] or len(v["m"]) < 2:
            continue
        linea, nodos = LineString(v["m"]), set(v["nodes"])
        v["paso_superior"] = any(lineas[i].crosses(linea) and not (set(calles[i]["nodes"]) & nodos) for i in arbol.query(linea))


def perfil_puente(linea, altura, nivel_agua, lerma, paso=4.0):
    """Puntos y altura del tablero cada `paso` m: recto entre las alturas de sus extremos y, sobre el Lerma, al menos
    3 m sobre el agua, con rampas para llegar (sin escalones). La red de calles usa el mismo perfil."""
    largo = linea.length
    n = max(2, int(math.ceil(largo / paso)) + 1)
    s = np.linspace(0, largo, n)
    pts = np.asarray([linea.interpolate(v).coords[0] for v in s])
    ha, hb = altura([pts[0, 0], pts[-1, 0]], [pts[0, 1], pts[-1, 1]])
    y = ha + (hb - ha) * (s / max(largo, 1e-6))
    minimo = np.full(n, -np.inf)
    sobre_agua = shapely.contains_xy(lerma, pts[:, 0], pts[:, 1])
    minimo[sobre_agua] = (nivel_agua(pts[:, 0], pts[:, 1]) + 3.0)[sobre_agua]
    if np.isfinite(minimo).any():
        k = np.isfinite(minimo)
        pedido = np.max(minimo[k][None, :] - RAMPA_PUENTE * np.abs(s[:, None] - s[k][None, :]), axis=1)
        tope = y + RAMPA_EXTREMO * np.minimum(s, largo - s)
        y = np.maximum(y, np.minimum(pedido, tope))
    return s, pts, y + SOBRE_ASFALTO


def construir_puente(lote, linea, ancho, altura, nivel_agua, lerma):
    """Tablero (perfil_puente) con pretiles bajos y canto inferior."""
    s, pts, y = perfil_puente(linea, altura, nivel_agua, lerma)
    n = len(s)
    t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    lado = np.c_[-t[:, 1], t[:, 0]] * ancho / 2
    gris = (0.62, 0.6, 0.57)
    for k in range(n - 1):
        L0, R0 = pts[k] + lado[k], pts[k] - lado[k]
        L1, R1 = pts[k + 1] + lado[k + 1], pts[k + 1] - lado[k + 1]
        P = lambda q, yy: (q[0], yy, -q[1])
        lote.quad(P(R0, y[k]), P(R1, y[k + 1]), P(L1, y[k + 1]), P(L0, y[k]), (1, 1, 1), fuera=np.array([0, 1.0, 0]))
        # Pretiles de 0.9 m (las dos caras) y canto inferior del tablero.
        for a0, a1, sgn in ((L0, L1, 1), (R0, R1, -1)):
            q = [P(a0, y[k] - 0.8), P(a1, y[k + 1] - 0.8), P(a1, y[k + 1] + 0.9), P(a0, y[k] + 0.9)]
            afuera = np.array([lado[k][0], 0, -lado[k][1]]) * sgn
            lote.quad(*q, gris, fuera=afuera)
            lote.quad(*q, gris, fuera=-afuera)
        lote.quad(P(L0, y[k] - 0.8), P(L1, y[k + 1] - 0.8), P(R1, y[k + 1] - 0.8), P(R0, y[k] - 0.8), gris, fuera=np.array([0, -1.0, 0]))


def red_ciudad(vias, altura, jugable, red_base, nivel_agua, lerma, construido, calzadas):
    """Red de calles para patrullas y minimapa. Llega hasta el límite jugable de las zonas vestidas y se une con su red
    donde una calle lo cruza."""
    puntos, enlaces, por_nodo = [], [], {}
    base = np.asarray(red_base["puntos"], float)
    base_xy = np.c_[base[:, 0], -base[:, 2]]
    dentro = lambda p: jugable.contains(Point(p))

    tablero = {}

    def punto(clave, p):
        if clave not in por_nodo:
            por_nodo[clave] = len(puntos)
            y = tablero.get(clave, float(altura([p[0]], [p[1]])[0]))
            puntos.append([round(p[0], 2), round(y + 0.05, 3), round(-p[1], 2)])
        return por_nodo[clave]

    uniones = 0

    def unir(a, cruce):
        """Punto vestido más cercano al cruce cuya recta desde `a` siga una calle y no atraviese manzanas (o None).
        Las casas de las calles vestidas no están en mapa.bin: por eso la recta tiene que ir por la calzada de OSM."""
        pa = (puntos[a][0], -puntos[a][2])
        dd = np.hypot(base_xy[:, 0] - cruce.x, base_xy[:, 1] - cruce.y)
        for j in np.argsort(dd)[:16]:
            if dd[j] > 90:
                break
            recta = LineString([pa, tuple(base_xy[j])])
            if recta.length > 70 or construido.intersects(recta) or recta.difference(calzadas.buffer(1.5)).length > 2.0:
                continue
            return int(j)
        return None
    for via in vias:
        t = via["tags"]
        if t.get("highway") not in CONDUCIBLE or t.get("tunnel") == "yes":
            continue
        m, nodos = via["m"], via["nodes"]
        es_puente = t.get("bridge") in ("yes", "viaduct") and not via.get("paso_superior")
        if es_puente:
            # Mismo tablero que construir_puente().
            linea = LineString(m)
            ps, _, py = perfil_puente(linea, altura, nivel_agua, lerma, 2.0)
            deck = lambda q, ps=ps, py=py, linea=linea: float(np.interp(linea.project(Point(q)), ps, py))
            for k in range(1, len(m) - 1):
                tablero[nodos[k]] = deck(m[k])
        prev = None
        for k in range(len(m)):
            p = m[k]
            if not (XMIN + 40 < p[0] < XMAX - 40 and YMIN + 40 < p[1] < YMAX - 40):
                prev = None
                continue
            if dentro(p):
                # Cruce hacia la red vestida: unir el último punto de fuera con el punto vestido más cercano.
                if prev is not None:
                    j = unir(prev, jugable.boundary.interpolate(jugable.boundary.project(Point(p))))
                    if j is not None:
                        enlaces.append([prev, -1 - j]); uniones += 1
                prev = None
                continue
            a = punto(nodos[k], p)
            if prev is not None and construido.intersects(LineString([(puntos[prev][0], -puntos[prev][2]), (p[0], p[1])])):
                prev = None  # Atraviesa un predio de las zonas vestidas: OSM no coincide con lo modelado.
            if prev is not None:
                pa = np.asarray(puntos[prev]); pb = np.asarray(puntos[a])
                tramos = int(np.linalg.norm(pb - pa) // 40)
                ult = prev
                for s in range(1, tramos + 1):
                    q = pa + (pb - pa) * s / (tramos + 1)
                    if es_puente:
                        tablero[("m", prev, a, s)] = deck((q[0], -q[2]))
                    b = punto(("m", prev, a, s), (q[0], -q[2]))
                    enlaces.append([ult, b]); ult = b
                enlaces.append([ult, a])
            elif k > 0 and dentro(m[k - 1]):
                j = unir(a, jugable.boundary.interpolate(jugable.boundary.project(Point(m[k - 1]))))
                if j is not None:
                    enlaces.append([a, -1 - j]); uniones += 1
            prev = a
    print(f"Red: {len(puntos)} puntos, {len(enlaces)} enlaces, {uniones} uniones con la red vestida")
    return dict(puntos=puntos, enlaces=enlaces)


if __name__ == "__main__":
    main()
