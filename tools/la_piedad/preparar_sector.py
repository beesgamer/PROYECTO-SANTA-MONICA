"""Zona vestida nueva: el resto del sector 05_04 alrededor de las tres zonas originales, sin tocarlas.

Genera datos/sector_05_04.json + .bin con el formato de mapa.json (mallas de suelo, manzanas, árboles, pintura y
agua; manzanas; redes de calles y banquetas), que monta tools/build_sector.gd. Es el punto de partida de los lotes de
calle (receta de docs/ZONE01_PROGRESS.md), igual que mapa.json lo fue para las zonas 1 a 3.

Uso (desde la raíz del proyecto):
    uv run --python 3.12 --with "shapely>=2.1" --with numpy --with scipy --with pillow \\
        python tools/la_piedad/preparar_sector.py

Relieve, Lerma, calles y huellas salen de datos_ciudad/ (las mismas fuentes que el blocking de la ciudad), así que el
suelo empata con el de la ciudad por fuera y con el de las zonas originales por dentro (se funde con su borde).
"""
import json, math, os, random, sys
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

AQUI = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, AQUI)
import preparar_ciudad as pc  # noqa: E402
import calles  # noqa: E402
import calles_sector  # noqa: E402
from malla import Malla, triangulos  # noqa: E402

random.seed(504)
NOMBRE = "sector_05_04"
SECTOR = box(-600, -500, 400, 500)
ZONAS = ["Poniente", "SantaAna"]

# Media calzada y banqueta (m), como red.py. Los tipos que no están ahí usan el más parecido.
ANCHOS = {"primary": (4.2, 2.4), "secondary": (4.0, 2.0), "primary_link": (3.0, 1.5), "secondary_link": (3.0, 1.5),
          "tertiary": (3.6, 1.7), "tertiary_link": (3.0, 1.5), "residential": (3.2, 1.5), "unclassified": (3.2, 1.5),
          "road": (3.2, 1.5), "service": (2.8, 1.2)}
PEATONALES = {"pedestrian": 4.0, "living_street": 3.0}
BISEL, ALTO = 0.45, 0.14
CELDA = 6.0
PISO = 3.6
TROZO = 120

BLANCO = (1.0, 1.0, 1.0)
FACHADAS = [(0.87, 0.82, 0.73), (0.8, 0.68, 0.55), (0.84, 0.76, 0.62), (0.74, 0.71, 0.67), (0.78, 0.61, 0.51), (0.9, 0.87, 0.81), (0.86, 0.72, 0.5), (0.7, 0.52, 0.45)]
TECHOS = [(0.6, 0.36, 0.28), (0.66, 0.44, 0.35), (0.55, 0.5, 0.45), (0.72, 0.7, 0.67), (0.5, 0.34, 0.27)]
VIDRIO, PUERTA, CORTINA = (0.17, 0.2, 0.24), (0.33, 0.22, 0.15), (0.45, 0.46, 0.47)
CESPED = (0.72, 0.95, 0.55)


def polis(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for p in getattr(g, "geoms", []) for q in polis(p)]


def lineas_de(g):
    if g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    return [q for p in getattr(g, "geoms", []) for q in lineas_de(p)]


def redondo(g, r):
    return g.buffer(r, quad_segs=4).buffer(-r, quad_segs=4)


def g3(x, n, y):
    return [round(float(x), 3), round(float(y), 3), round(float(-n), 3)]


# ====================================================================================
# Relieve, agua y huella de las zonas originales
# ====================================================================================
R = pc.relieve_y_agua(None)
HUELLA = R.huella
LERMA = R.lerma.intersection(SECTOR.buffer(60))
# El suelo nuevo entra 0.35 m por debajo del borde de las zonas originales (como el blocking); las manzanas no.
FUERA = HUELLA.buffer(-0.6)
REGION = SECTOR.difference(FUERA)
LIBRE = SECTOR.difference(HUELLA.buffer(1.5))
for g in (HUELLA, LERMA, REGION):
    shapely.prepare(g)


def base(x, n):
    """Altura de la calzada (Y del juego); bajo el borde de las zonas originales, 5 cm por debajo de su suelo."""
    x, n = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(n, float))
    return pc.leer(R.h, x, n) - 0.05 * shapely.contains_xy(HUELLA, x, n)


def terreno(x, n):
    """Suelo fuera de la calzada (banqueta, predios, tierra): un bordillo más arriba, salvo en el cauce."""
    x, n = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(n, float))
    h = base(x, n)
    agua = shapely.distance(shapely.points(x, n), LERMA)
    return h + ALTO * np.clip((agua - 6) / 10, 0, 1)


def nivel_agua(x, n):
    return pc.leer(R.nivel, np.atleast_1d(x), np.atleast_1d(n))


def suelo_en(x, n):
    return float(terreno([x], [n])[0])


# Santa Ana Pacueco: la orilla norte del Lerma.
_tierra = polis(SECTOR.difference(LERMA.buffer(1)))
SUR = max(_tierra, key=lambda p: p.intersection(box(-600, -500, 400, 0)).area)
SANTA_ANA = unary_union([p for p in _tierra if p is not SUR]).buffer(0.5)
shapely.prepare(SANTA_ANA)


def zona(x, n):
    return 1 if SANTA_ANA.contains(Point(x, n)) else 0


# ====================================================================================
# Calles
# ====================================================================================
VISTA = SECTOR.buffer(60, join_style="mitre")
VIAS, PEATONAL, PUENTES = [], [], []
for via in R.vias:
    t = via["tags"]
    tipo = t.get("highway")
    if tipo is None or len(via["m"]) < 2 or t.get("tunnel") in ("yes", "culvert") or t.get("area") == "yes":
        continue
    linea = LineString(via["m"])
    if not linea.intersects(VISTA):
        continue
    if t.get("bridge") in ("yes", "viaduct") and not via.get("paso_superior"):
        if tipo in ANCHOS:
            PUENTES.append((linea, *ANCHOS[tipo], via))
        continue
    if tipo in PEATONALES:
        PEATONAL.append((linea, PEATONALES[tipo], via))
    elif tipo in ANCHOS:
        dos = t.get("oneway") != "yes" and tipo != "service"
        VIAS.append((linea, *ANCHOS[tipo], dos, via))

TABLEROS = unary_union([l.buffer(m + b + 0.35, cap_style="flat") for l, m, b, _ in PUENTES]) if PUENTES else Polygon()
_cruda = unary_union([l.buffer(m, quad_segs=5) for l, m, *_ in VIAS])
_blvd = [(l, m) for l, m, _, _, v in VIAS if "Cárdenas" in v["tags"].get("name", "")]
CAMELLON = unary_union([l for l, _ in _blvd]).buffer(12, quad_segs=3).buffer(-12, quad_segs=3).difference(_cruda.buffer(0.2)).buffer(-0.7).buffer(0.7, quad_segs=3) if _blvd else Polygon()
CAMELLON = unary_union([p for p in polis(CAMELLON) if p.area > 14])
CALZADA = redondo(_cruda, 3.0).difference(CAMELLON).difference(TABLEROS)
CALZADA = unary_union([p for p in polis(CALZADA.buffer(-0.3).buffer(0.3, quad_segs=3)) if p.area > 40]).intersection(VISTA).simplify(0.05).difference(LERMA)
CAMELLON = CAMELLON.intersection(VISTA)
for g in (CALZADA,):
    shapely.prepare(g)

# Parques, jardines y canchas: sin predios.
_verdes = []
for via in R.vias:
    t = via["tags"]
    p = pc.poligono_via(via)
    if p is None or not p.intersects(VISTA):
        continue
    if t.get("leisure") in ("park", "garden", "pitch", "playground") or t.get("landuse") in ("grass", "recreation_ground"):
        _verdes.append(p)
PARQUES = unary_union(_verdes).difference(CALZADA.buffer(BISEL)) if _verdes else Polygon()

_fachada = unary_union([l.buffer(m + b, quad_segs=3, join_style="mitre", mitre_limit=2) for l, m, b, _, _ in VIAS]
                       + [l.buffer(m, cap_style="square", join_style="mitre", mitre_limit=2) for l, m, _ in PEATONAL]
                       + [CALZADA.buffer(1.2), TABLEROS.buffer(1.0)])
_fachada = unary_union([_fachada, _fachada.buffer(5).buffer(-5)])  # rellena rendijas
RIBERA = LERMA.buffer(16)
_resto = SECTOR.buffer(30, join_style="mitre").difference(_fachada).difference(RIBERA).difference(PARQUES).buffer(-1.0).buffer(1.0, join_style="mitre", mitre_limit=2)
MANZANAS = []
for p in polis(_resto):
    if p.area <= 70:
        continue
    q = max(polis(p.intersection(LIBRE)), key=lambda g: g.area, default=Polygon())
    if q.area > 70:
        MANZANAS.append(q.simplify(0.25))
RALAS = [m.distance(RIBERA) < 1.5 for m in MANZANAS]

BORDE = CALZADA.buffer(BISEL, quad_segs=3).difference(CALZADA).difference(TABLEROS)
SUELO = VISTA.difference(CALZADA).difference(BORDE).difference(TABLEROS).difference(LERMA)
VERDE = unary_union([RIBERA.difference(LERMA), PARQUES, CAMELLON.buffer(-BISEL)] + [m for m, r in zip(MANZANAS, RALAS) if r]).buffer(0)


def bisel(x, n):
    d = np.clip(shapely.distance(shapely.points(x, n), CALZADA) / BISEL, 0, 1)
    return base(x, n) + ALTO * np.where(d > 0.8, 1, 0)


# ====================================================================================
# Salida
# ====================================================================================
SALIDA = {"mallas": [], "manzanas": [], "puentes": [], "locales": [], "region": mapping(SECTOR), "zonas": ZONAS}
_bin, _n = [], 0


def guardar(m, **datos):
    global _n
    v, c = (m.v, m.c) if isinstance(m, Malla) else m
    if len(v) == 0:
        return False
    v = np.asarray(v, np.float32)
    c = np.asarray(c, np.float32)
    _bin.append(np.concatenate([v, c], 1).astype("<f4").tobytes())
    SALIDA["mallas"].append(dict(datos, desde=_n, vertices=len(v)))
    _n += len(v)
    return True


def trozo(i, j):
    return f"{i + 9:02d}{j + 9:02d}"


def cortar(g, altura, color):
    """Trocea un polígono en celdas de CELDA m apoyadas en el relieve: {(zona, i, j): [(tri, color)]}."""
    sal = {}
    g = shapely.make_valid(shapely.set_precision(g.intersection(REGION), 0.001))
    if g.is_empty:
        return sal
    x0, n0, x1, n1 = g.bounds
    for i in range(int(x0 // TROZO), int(x1 // TROZO) + 1):
        for j in range(int(n0 // TROZO), int(n1 // TROZO) + 1):
            grande = g.intersection(box(i * TROZO, j * TROZO, (i + 1) * TROZO, (j + 1) * TROZO))
            if grande.is_empty:
                continue
            for a in range(4):
                for b in range(4):
                    x, n = i * TROZO + a * 30, j * TROZO + b * 30
                    medio = grande.intersection(box(x, n, x + 30, n + 30))
                    if medio.is_empty:
                        continue
                    for zz in (0, 1):
                        parte = medio.intersection(SANTA_ANA) if zz else medio.difference(SANTA_ANA)
                        if parte.is_empty:
                            continue
                        xs, ns = np.meshgrid(x + CELDA * np.arange(5), n + CELDA * np.arange(5))
                        celdas = shapely.intersection(parte, shapely.box(xs.ravel(), ns.ravel(), xs.ravel() + CELDA, ns.ravel() + CELDA))
                        ts = [triangulos(p) for c in celdas for p in polis(c) if p.area > 1e-4]
                        if not ts:
                            continue
                        ts = np.concatenate(ts)
                        k = ts.reshape(-1, 2)
                        h = altura(k[:, 0], k[:, 1]).reshape(-1, 3)
                        v = np.stack([ts[..., 0], h, -ts[..., 1]], 2)
                        cr = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
                        mal = cr[:, 1] > 0
                        v[mal] = v[mal][:, [0, 2, 1]]
                        v = v[np.linalg.norm(cr, axis=1) > 1e-6]
                        cv = np.broadcast_to(np.asarray(color), (len(v) * 3, 3))
                        sal.setdefault((zz, i, j), []).append((v.reshape(-1, 3), cv))
    return sal


def hacer_suelo():
    capas = [("Asfalto", CALZADA, base, BLANCO), ("Banquetas", BORDE, bisel, (1.06, 1.04, 1.0)),
             ("Banquetas", SUELO.difference(VERDE), terreno, BLANCO), ("Tierra", SUELO.intersection(VERDE), terreno, CESPED),
             ("Tierra", LERMA.difference(TABLEROS), base, (0.55, 0.58, 0.45))]  # lecho del río, bajo el agua
    junto = {}
    for nombre, g, f, color in capas:
        for k, lista in cortar(g, f, color).items():
            junto.setdefault((nombre, k), []).extend(lista)
    for (nombre, (z, i, j)), lista in sorted(junto.items()):
        guardar((np.concatenate([v for v, _ in lista]), np.concatenate([c for _, c in lista])), tipo="suelo", capa=nombre, zona=z, trozo=trozo(i, j))
    # Agua del Lerma a su nivel (cerca de las zonas originales, Y = 0).
    agua = LERMA.intersection(SECTOR).difference(HUELLA.buffer(0.05))
    for z, g in ((0, agua.difference(SANTA_ANA)), (1, agua.intersection(SANTA_ANA))):
        m = Malla()
        for p in polis(g):
            for t in triangulos(p.segmentize(10.0)):
                m.tri(*[(x, float(nivel_agua(x, n)[0]), -n) for x, n in t], (0, 1, 0), BLANCO)
        guardar(m, tipo="rio", zona=z)


# ====================================================================================
# Puentes (calles sobre el Lerma o arroyos dentro del sector): tablero como suelo, pretiles como manzana
# ====================================================================================
def hacer_puentes():
    for k, (l, m, b, via) in enumerate(PUENTES):
        if not l.intersects(SECTOR) or l.intersects(HUELLA):
            continue
        s, pts, y = pc.perfil_puente(l, lambda x, n: base(x, n), nivel_agua, R.lerma)
        ancho = m + b
        tablero, pretil = Malla(), Malla()
        t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        lado = np.c_[-t[:, 1], t[:, 0]]
        for i in range(len(s) - 1):
            P = lambda q, yy: (q[0], yy, -q[1])
            for u0, u1, alto in ((-m, m, 0.0), (m, ancho, ALTO), (-ancho, -m, ALTO)):
                a0, a1 = pts[i] + lado[i] * u0, pts[i] + lado[i] * u1
                b0, b1 = pts[i + 1] + lado[i + 1] * u0, pts[i + 1] + lado[i + 1] * u1
                tablero.cuad(P(a0, y[i] + alto), P(b0, y[i + 1] + alto), P(b1, y[i + 1] + alto), P(a1, y[i] + alto), (0, 1, 0), BLANCO)
            for u in (-ancho, ancho):
                a0, b0 = pts[i] + lado[i] * u, pts[i + 1] + lado[i + 1] * u
                a1, b1 = pts[i] + lado[i] * (u + np.sign(u) * 0.3), pts[i + 1] + lado[i + 1] * (u + np.sign(u) * 0.3)
                g = Polygon([a0, b0, b1, a1])
                if g.area > 0.01:
                    pretil.prisma(g, min(y[i], y[i + 1]) - 0.8, max(y[i], y[i + 1]) + 0.9, (0.62, 0.6, 0.57), (0.7, 0.68, 0.64))
        c = l.interpolate(0.5, normalized=True)
        nombre = f"Puente_{ZONAS[zona(c.x, c.y)]}_{k:02d}"
        o = g3(c.x, c.y, float(y[len(y) // 2]))
        guardar(tablero, tipo="suelo", capa="Asfalto", zona=zona(c.x, c.y), trozo=nombre.lower())
        guardar(pretil, tipo="manzana", nombre=nombre, capa="Blockout", zona=zona(c.x, c.y), origen=o, especial=True)


# ====================================================================================
# Manzanas y predios
# ====================================================================================
EDIFICIOS = []
for anillo in json.load(open(pc.FUENTE + "edificios.json")):
    try:
        p = Polygon([pc.local(c[1], c[0]) for c in anillo[0]], [[pc.local(c[1], c[0]) for c in r] for r in anillo[1:]]).buffer(0)
    except Exception:
        continue
    if p.area >= 12 and p.intersects(VISTA):
        EDIFICIOS.append(p)
_arbol_ed = shapely.STRtree(EDIFICIOS)


def partir(g, objetivo):
    """División recursiva en predios por la caja orientada mínima."""
    g = g.buffer(0)
    if g.is_empty or g.area < 6:
        return []
    if g.geom_type != "Polygon":
        return [q for p in polis(g) for q in partir(p, objetivo)]
    r = np.asarray(g.minimum_rotated_rectangle.exterior.coords)
    e1, e2 = r[1] - r[0], r[2] - r[1]
    if np.hypot(*e1) < np.hypot(*e2):
        e1, e2 = e2, e1
    largo, corto = np.hypot(*e1), np.hypot(*e2)
    if g.area < objetivo * 1.5 and largo < 30 or largo < 9:
        return [g]
    c = np.asarray(g.minimum_rotated_rectangle.centroid.coords[0]) + e1 * random.uniform(-0.09, 0.09)
    n = e2 / corto
    d = e1 / largo
    corte = Polygon([c - n * 999, c + n * 999, c + n * 999 + d * 999, c - n * 999 + d * 999])
    return partir(g.intersection(corte), objetivo) + partir(g.difference(corte), objetivo)


def lotes(b, rala):
    """Predios de una manzana: huellas reales y, salvo en la ribera, relleno hasta la línea de calle."""
    reales = sorted([EDIFICIOS[i] for i in _arbol_ed.query(b, predicate="intersects")
                     if EDIFICIOS[i].intersection(b).area > max(18, EDIFICIOS[i].area * 0.4)], key=lambda e: -e.area)
    sal, ocupado = [], Polygon()
    crudo = unary_union(reales) if reales else Polygon()
    for e in reales:
        g = e.simplify(0.8)
        if not rala:
            g = g.buffer(3.0, join_style="mitre").difference(crudo.difference(e.buffer(0.1))) if e.area > 60 else g.buffer(1.2, join_style="mitre")
        g = g.intersection(b).difference(ocupado).buffer(-0.6).buffer(0.6, join_style="mitre")
        for p in polis(g):
            if p.area > 16:
                sal += [(q, True) for q in (partir(p, 420) if p.area > 900 and not rala else [p])]
        ocupado = ocupado.union(g)
    if not rala:
        resto = b.difference(ocupado.buffer(0.02)).buffer(-1.1).buffer(1.1, join_style="mitre").intersection(b)
        sal += [(q, False) for p in polis(resto) for q in partir(p, 190) if q.area > 8]
    return [(p.simplify(0.12), r) for p, r in sal if p.geom_type == "Polygon"]


def hueco(m, a, b, t, ancho, y0, y1, color, sep=0.05):
    """Puerta o ventana pintada sobre el muro a→b (puntos en planta, t = metros desde a)."""
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([d[1], -d[0]])
    c = a + d * t + n * sep
    f = lambda u, y: (c[0] + d[0] * u, y, -(c[1] + d[1] * u))
    w = ancho / 2
    m.cuad(f(-w, y0), f(w, y0), f(w, y1), f(-w, y1), (n[0], 0, -n[1]), color)


def edificio(muro, det, g, borde, pisos, color, techo):
    g = shapely.geometry.polygon.orient(g)
    q = np.asarray(g.exterior.coords)
    h = terreno(q[:, 0], q[:, 1])
    arriba = float(h.max()) + pisos * PISO + 0.5
    muro.prisma(g, float(h.min()) - 0.8, arriba, color, techo)
    for a, b in zip(q[:-1], q[1:]):
        l = np.hypot(*(b - a))
        if l < 2.6 or borde.distance(Point((a + b) / 2)) > 0.4:
            continue
        n = max(1, int(l // 3.4))
        for k in range(n):
            t = l * (k + 0.5) / n
            y = float(terreno(*(a + (b - a) / l * t))[0])
            if k % 3 == 1 or n == 1:
                hueco(det, a, b, t, 1.3, y, y + 2.8, PUERTA)
            elif random.random() < 0.55:
                hueco(det, a, b, t, 2.5, y, y + 2.9, CORTINA)
            else:
                hueco(det, a, b, t, 1.3, y + 1.0, y + 2.8, VIDRIO)
            for s in range(1, pisos):
                yy = arriba - 0.5 - PISO * (pisos - s)
                if yy > y + 3.0:
                    hueco(det, a, b, t, 1.2, yy + 0.5, yy + 2.6, VIDRIO)


def calles_de(g):
    ls = sorted([(l.distance(g), v["tags"].get("name", "")) for l, *_, v in VIAS] + [(l.distance(g), v["tags"].get("name", "")) for l, _, v in PEATONAL], key=lambda z: z[0])
    r = []
    for d, n in ls:
        n = n.replace("Calle ", "").replace("Avenida ", "Av. ").replace("Boulevard", "Blvd.").replace("Licenciado ", "")
        if d < 9 and n and n not in r:
            r.append(n)
    return r[:5]


def hacer_manzanas():
    cuenta = [0, 0]
    orden = sorted(range(len(MANZANAS)), key=lambda i: (zona(*MANZANAS[i].representative_point().coords[0]), -round(MANZANAS[i].centroid.y / 60), MANZANAS[i].centroid.x))
    predios = 0
    for i in orden:
        b, rala = MANZANAS[i], RALAS[i]
        c = b.representative_point() if not b.contains(b.centroid) else b.centroid
        z = zona(c.x, c.y)
        ls = lotes(b, rala)
        if not ls:
            continue
        muro, det = Malla(), Malla()
        ocup = unary_union([p for p, _ in ls])
        borde = ocup.boundary if rala else b.exterior
        for p, real in ls:
            p = max(polis(p.intersection(b)), key=lambda g: g.area, default=p)
            pisos = random.choices([1, 2, 3], [3, 5, 1 if p.area > 60 else 0])[0]
            if p.area > 600 or p.area < 30:
                pisos = 1
            color, techo = random.choice(FACHADAS), random.choice(TECHOS)
            queda = calles_sector.recortar(p)  # lo que no tapan los edificios de las calles vestidas
            if queda is p:
                edificio(muro, det, p, borde, pisos, color, techo)
            else:
                # Mismo consumo de azar que el predio entero: las demás manzanas no cambian al vestir una calle.
                antes = random.getstate()
                edificio(Malla(), Malla(), p, borde, pisos, color, techo)
                despues = random.getstate()
                random.setstate(antes)
                for q in polis(queda):
                    if q.area > 3:
                        edificio(muro, det, q, borde, pisos, color, techo)
                random.setstate(despues)
            predios += 1
        cuenta[z] += 1
        nombre = f"Block_{ZONAS[z]}_{cuenta[z]:02d}"
        o = g3(c.x, c.y, suelo_en(c.x, c.y))
        guardar(muro, tipo="manzana", nombre=nombre, capa="Blockout", zona=z, origen=o)
        guardar(det, tipo="manzana", nombre=nombre, capa="Detalles", zona=z, origen=o)
        x0, n0, x1, n1 = b.bounds
        SALIDA["manzanas"].append(dict(nombre=nombre, zona=z, origen=o, area=round(b.area), ancho=round(x1 - x0, 1), fondo=round(n1 - n0, 1),
                                       predios=len(ls), reales=sum(r for _, r in ls), calles=calles_de(b),
                                       contorno=[[round(x - c.x, 2), round(-(n - c.y), 2)] for x, n in b.exterior.coords]))
    return cuenta, predios


# ====================================================================================
# Árboles (camellón y ribera), como preparar_mapa.py: los cambia por los de la plaza tools/arbolado_zonas.gd
# ====================================================================================
TRONCOS = []


def hacer_arboles():
    puntos = []

    def libre(x, n, sep):
        return all((x - a) ** 2 + (n - b) ** 2 > sep * sep for a, b, *_ in puntos)
    for g in polis(CAMELLON.intersection(LIBRE)):
        nucleo = g.buffer(-0.9)
        if nucleo.is_empty:
            continue
        x0, n0, x1, n1 = g.bounds
        for x in np.arange(x0, x1, 1.5):
            for n in np.arange(n0, n1, 1.5):
                if nucleo.contains(Point(x, n)) and libre(x, n, 9):
                    puntos.append((x, n, random.uniform(1.2, 1.7)))
    verde = unary_union([RIBERA, PARQUES]).intersection(LIBRE).difference(LERMA.buffer(3.5)).difference(CALZADA.buffer(3.5)).difference(TABLEROS.buffer(5))
    for g in polis(verde):
        x0, n0, x1, n1 = g.bounds
        for _ in range(int(g.area / 18)):
            x, n = random.uniform(x0, x1), random.uniform(n0, n1)
            if g.contains(Point(x, n)) and libre(x, n, 11):
                puntos.append((x, n, random.uniform(1.3, 2.4)))
    trozos = {}
    for x, n, s in puntos:
        k = (zona(x, n), int(x // TROZO), int(n // TROZO))
        a, t = trozos.setdefault(k, (Malla(), Malla()))
        y = suelo_en(x, n)
        a.arbol(x, n, y, s)
        TRONCOS.append(Point(x, n).buffer(0.2 * s))
        t.cono(x, n, y - 0.3, 0.2 * s, 0.2 * s, 2.6 * s, 4, BLANCO)
    for (z, i, j), (a, t) in sorted(trozos.items()):
        guardar(a, tipo="arboles", zona=z, trozo=trozo(i, j))
        guardar(t, tipo="troncos", zona=z, trozo=trozo(i, j))
    return len(puntos)


# ====================================================================================
# Pintura vial
# ====================================================================================
_cr = {}
for l, m, b, _, v in VIAS:
    for i, q in enumerate(v["m"]):
        k = (round(q[0], 1), round(q[1], 1))
        _cr.setdefault(k, []).extend([v["id"]] * (1 if i in (0, len(v["m"]) - 1) else 2))
CRUCES = [Point(k) for k, v in _cr.items() if len(v) >= 3]


def hacer_pintura():
    capas = [Malla(), Malla()]
    amarillo, blanco = (0.85, 0.68, 0.2), (0.88, 0.88, 0.85)
    nodos = unary_union(CRUCES)
    pintable = CALZADA.intersection(SECTOR).difference(HUELLA.buffer(1.0))

    def barra(p, d, largo, ancho, color):
        n = np.array([-d[1], d[0]])
        e = [p - d * largo / 2 - n * ancho / 2, p + d * largo / 2 - n * ancho / 2, p + d * largo / 2 + n * ancho / 2, p - d * largo / 2 + n * ancho / 2]
        if not pintable.contains(Polygon(e)):
            return
        y = [float(base(*q)[0]) + 0.025 for q in e]
        capas[zona(*p)].cuad(*[(q[0], h, -q[1]) for q, h in zip(e, y)], (0, 1, 0), color)
    for l, m, b, dos, v in VIAS:
        if l.length < 25:
            continue
        for s in np.arange(4, l.length - 3, 6.0):
            p, q = l.interpolate(s), l.interpolate(s + 0.5)
            if nodos.distance(p) < 12:
                continue
            d = np.array([q.x - p.x, q.y - p.y]) / 0.5
            d /= np.hypot(*d)
            if dos:
                barra(np.array([p.x, p.y]), d, 2.2, 0.14, amarillo)
            elif m > 4:
                for o in (-1.35, 1.35):
                    barra(np.array([p.x, p.y]) + np.array([-d[1], d[0]]) * o, d, 2.2, 0.12, blanco)
        if m < 3.1 or (m > 4 and "Cárdenas" in v["tags"].get("name", "")):
            continue
        for c in CRUCES:
            if l.distance(c) > 0.2:
                continue
            s0 = l.project(c)
            for lado in (-1, 1):
                s = s0 + lado * 7.2
                if not 2 < s < l.length - 2:
                    continue
                p, q = l.interpolate(s), l.interpolate(s + 0.3)
                d = np.array([q.x - p.x, q.y - p.y])
                d /= np.hypot(*d)
                for o in np.arange(-m + 0.7, m - 0.5, 1.0):
                    barra(np.array([p.x, p.y]) + np.array([-d[1], d[0]]) * o, d, 2.2, 0.5, blanco)
    for z, m in enumerate(capas):
        guardar(m, tipo="pintura", zona=z)


# ====================================================================================
# Redes (calles y banquetas), unidas a las de las zonas originales
# ====================================================================================
class Red:
    def __init__(self):
        self.p, self.e, self.k = [], set(), {}

    def nodo(self, x, n):
        k = (round(x * 2), round(n * 2))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (k[0] + a, k[1] + b) in self.k:
                    return self.k[(k[0] + a, k[1] + b)]
        self.k[k] = len(self.p)
        self.p.append((x, n))
        return self.k[k]

    def une(self, a, b):
        if a != b:
            self.e.add((min(a, b), max(a, b)))

    def salida(self, altura, uniones):
        """Todos los puntos (cada pieza suelta se une después a la red original o a la ciudad)."""
        return dict(puntos=[g3(x, n, altura(x, n)) for x, n in self.p], enlaces=[i for e in sorted(self.e) for i in e],
                    uniones=[i for par in uniones for i in par])


def altura_red(x, n):
    return float(base(x, n)[0]) if CALZADA.buffer(0.1).contains(Point(x, n)) else suelo_en(x, n)


def unir_con(r, base_pts, puntos_borde, estorbo, camino, maximo, candidatos=0):
    """Une cada punto propio del borde con el punto original más cercano cuya recta vaya por `camino`. Con
    `candidatos` > 0 devuelve en cambio, por punto, hasta ese número de opciones (las elige build_sector.gd contra la
    colisión real: las casas de las calles vestidas no están en mapa.bin)."""
    if not base_pts:
        return []
    bp = np.asarray(base_pts, float)
    bxy = np.c_[bp[:, 0], -bp[:, 2]]
    uniones = []
    for k in puntos_borde:
        p = r.p[k]
        dd = np.hypot(bxy[:, 0] - p[0], bxy[:, 1] - p[1])
        for j in np.argsort(dd)[:12]:
            if dd[j] > maximo:
                break
            recta = LineString([p, tuple(bxy[j])])
            if estorbo.intersects(recta) or recta.difference(camino).length > 1.0:
                continue
            if candidatos:
                if not uniones or uniones[-1][0] != k:
                    uniones.append((k, []))
                uniones[-1][1].append(int(j))
                if len(uniones[-1][1]) >= candidatos:
                    break
                continue
            uniones.append((int(j), k))
            break
    return uniones


# Lo no construido de las zonas originales (calles, banquetas y patios de su borde).
LIBRE_VIEJO = HUELLA.difference(R.construido.buffer(0.3))


def hacer_red_calles(original):
    r = Red()
    util = SECTOR.buffer(-4).difference(HUELLA)
    lineas = [l for l, *_ in VIAS] + [l for l, *_ in PUENTES]
    borde = set()
    for l in lineas_de(unary_union([shapely.set_precision(l, 0.01) for l in lineas])):
        q = list(l.coords)
        for a, b in zip(q[:-1], q[1:]):
            n = max(1, math.ceil(math.dist(a, b) / 12))
            ant = None
            for i in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                if not util.contains(Point(x, y)):
                    if ant is not None and HUELLA.distance(Point(x, y)) < 14:
                        borde.add(ant)
                    ant = None
                    continue
                k = r.nodo(x, y)
                if ant is not None:
                    r.une(ant, k)
                elif HUELLA.distance(Point(x, y)) < 14:
                    borde.add(k)
                ant = k
    # Las rectas de unión no cruzan manzanas, ni nuevas ni de las zonas originales.
    construido = unary_union([unary_union(MANZANAS).buffer(-0.3), R.construido])
    camino = unary_union([CALZADA, _cruda]).buffer(1.5).union(LIBRE_VIEJO)
    uniones = unir_con(r, original["puntos"], sorted(borde), construido, camino, 70)
    SALIDA["red_calles"] = r.salida(altura_red, uniones)
    return len(r.p), len(r.e), len(uniones)


def hacer_red_banquetas(original):
    r = Red()
    solido = unary_union([*MANZANAS, *TRONCOS])
    gordo = solido.buffer(0.5)
    util = SECTOR.buffer(-2.5).difference(HUELLA.buffer(0.5))
    pisable = SUELO.difference(gordo).difference(RIBERA.difference(PARQUES)).difference(TABLEROS.buffer(1.3)).intersection(util)
    for g in (gordo, CALZADA, pisable):
        shapely.prepare(g)
    anillos, borde = [], []
    for m in MANZANAS:
        c = m.buffer(0.78, join_style="mitre").exterior.simplify(0.3)
        q = list(c.coords)
        pts = []
        for a, b in zip(q[:-1], q[1:]):
            k = max(1, math.ceil(math.dist(a, b) / 9))
            pts += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
        ids = [r.nodo(*p) if pisable.buffer(0.05).contains(Point(p)) else None for p in pts]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            if a is not None and b is not None and a != b:
                t = LineString([r.p[a], r.p[b]])
                if not gordo.intersects(t) and CALZADA.intersection(t).length < 0.1:
                    r.une(a, b)
        anillo = [i for i in dict.fromkeys(ids) if i is not None]
        anillos.append(anillo)
        borde += [i for i in anillo if HUELLA.distance(Point(r.p[i])) < 12]
    cruces = [c for c in CRUCES if util.contains(c)]
    for i in range(len(anillos)):
        for j in range(i + 1, len(anillos)):
            cand = []
            for a in anillos[i]:
                for b in anillos[j]:
                    d = math.dist(r.p[a], r.p[b])
                    if 0.6 < d < 22:
                        cand.append((d, a, b))
            hechos = []
            for d, a, b in sorted(cand):
                t = LineString([r.p[a], r.p[b]])
                c = t.centroid
                if any(math.dist(h, (c.x, c.y)) < 28 for h in hechos) or gordo.intersects(t) or LERMA.intersects(t):
                    continue
                if CALZADA.intersection(t).length > 0.5 and (not cruces or min(c.distance(k) for k in cruces) > 17):
                    continue
                if t.difference(CALZADA).difference(BORDE).difference(pisable.buffer(0.1)).length > 0.2:
                    continue
                r.une(a, b)
                hechos.append((c.x, c.y))
    # La red original acaba ~50 m antes del borde de su malla (fin del área jugable de entonces).
    candidatos = unir_con(r, original["puntos"], sorted(set(borde)), unary_union([gordo, R.construido.buffer(0.4)]),
                          unary_union([pisable.buffer(0.3), BORDE, LIBRE_VIEJO]), 70, candidatos=8)
    SALIDA["red_banquetas"] = r.salida(lambda x, n: suelo_en(x, n), [])
    SALIDA["red_banquetas"]["candidatos"] = [[k, js] for k, js in candidatos]
    return len(r.p), len(r.e), len(candidatos)


def main():
    print(f"Sector 05_04: {REGION.area / 1e4:.1f} ha nuevas, {len(VIAS)} calles, {len(PEATONAL)} peatonales, {len(PUENTES)} puentes, {len(MANZANAS)} manzanas")
    mapa = json.load(open(AQUI + "datos/mapa.json"))
    hacer_suelo()
    hacer_puentes()
    cuenta, predios = hacer_manzanas()
    print(f"Manzanas: {cuenta[0]} {ZONAS[0]}, {cuenta[1]} {ZONAS[1]}; {predios} predios")
    print("Árboles:", hacer_arboles())
    hacer_pintura()
    print("Red de calles: %d puntos, %d enlaces, %d uniones" % hacer_red_calles(mapa["red_calles"]))
    print("Red de banquetas: %d puntos, %d enlaces, %d uniones" % hacer_red_banquetas(mapa["red_banquetas"]))
    calles.hacer_fachadas(sys.modules[__name__], calles_sector.CALLES, calles_sector.BANQUETA, calles_sector.SENALES, calles_sector.POSTES, AQUI + "datos/")
    with open(AQUI + f"datos/{NOMBRE}.bin", "wb") as f:
        f.write(b"".join(_bin))
    json.dump(SALIDA, open(AQUI + f"datos/{NOMBRE}.json", "w"))
    print(f"datos/{NOMBRE}: {len(SALIDA['mallas'])} mallas, {_n} vértices")


if __name__ == "__main__":
    main()
