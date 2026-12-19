"""Genera datos/mapa.json + datos/mapa.bin, que lee tools/build_santa_monica.gd.

Uso: python3 preparar_mapa.py   (necesita numpy, scipy, pillow y shapely >= 2.1)
"""
import random
import sys
import shapely
from red import *
import shapely.ops
from malla import Malla, triangulos, HOJA, HOJA_OSCURA
import calles

random.seed(1692)
CELDA = 6.0
PISO = 4.0  # Casonas del centro: techos altos.
BLANCO = (1.0, 1.0, 1.0)
FACHADAS = [(0.87, 0.82, 0.73), (0.8, 0.68, 0.55), (0.84, 0.76, 0.62), (0.74, 0.71, 0.67), (0.78, 0.61, 0.51), (0.9, 0.87, 0.81), (0.86, 0.72, 0.5), (0.7, 0.52, 0.45)]
TECHOS = [(0.6, 0.36, 0.28), (0.66, 0.44, 0.35), (0.55, 0.5, 0.45), (0.72, 0.7, 0.67), (0.5, 0.34, 0.27)]
VIDRIO, PUERTA, CORTINA = (0.17, 0.2, 0.24), (0.33, 0.22, 0.15), (0.45, 0.46, 0.47)
CANTERA, CANTERA_OSC = (0.72, 0.62, 0.53), (0.55, 0.47, 0.41)
CESPED = (0.72, 0.95, 0.55)
ADOQUIN = (0.9, 0.84, 0.8)

# ------------------------------------------------------------------ zonas
_B = [(-254, 211), (-92, 122), (44, 71), (116, 107), (157, 113), (199, 99), (225, 65), (281, -67), (303, -129), (330, -300)]
Z3 = Polygon([(-450, 320)] + _B + [(600, -300), (600, 600), (-450, 600)])
Z1 = Polygon([(-450, 320), (-254, 211), (-92, 122), (44, 71), (-58, -9), (-10, -73), (14, -104), (83, -194), (160, -320), (-450, -400)])
ZONAS = ["Centro", "Cuestas", "Ribera"]


def zona(x, n):
    p = Point(x, n)
    return 2 if Z3.contains(p) else (0 if Z1.contains(p) else 1)


# ------------------------------------------------------------------ interiores
def _local(nombre, escena, cerca, ancho, fondo):
    p = Point(cerca)
    b = min(MANZANAS, key=lambda m: m.exterior.distance(p))
    s = b.exterior.project(p)
    a, c = b.exterior.interpolate(s - 4), b.exterior.interpolate(s + 4)
    o = b.exterior.interpolate(s)
    t = np.array([c.x - a.x, c.y - a.y])
    t /= np.hypot(*t)
    n = np.array([-t[1], t[0]])
    if b.contains(Point(o.x + n[0], o.y + n[1])):
        n = -n
    f = np.array([o.x, o.y]) - n * 0.02
    c = f - n * fondo / 2
    rect = Polygon([f - t * ancho / 2, f + t * ancho / 2, f + t * ancho / 2 - n * fondo, f - t * ancho / 2 - n * fondo])
    y = float(cota(*f)[0])
    return dict(nombre=nombre, escena=escena, rect=rect, centro=c, n=n, frente=f, y=y)


TIENDA = _local("TiendaAbarrotes", "tienda_abarrotes", (-150, -37), 12.0, 10.0)
CASA = _local("CasaSegura", "casa_segura", (48, -36), 10.0, 9.0)
TALLER = _local("TallerMecanico", "taller_mecanico", (262, 40), 14.0, 11.0)
LOCALES = [TIENDA, CASA, TALLER]


def base(x, n):
    """Cota de calle, con un rellano nivelado delante de cada interior."""
    x, n = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(n, float))
    h = cota(x, n)
    p = shapely.points(x, n)
    for l in LOCALES:
        w = np.clip(1 - (shapely.distance(p, l["rect"]) - 0.4) / 2.2, 0, 1)
        h = h + (l["y"] - h) * w
    return h


# ------------------------------------------------------------------ puentes
class Puente:
    def __init__(self, d, nombre, piedra):
        _, a, b, self.medio, self.acera = d
        self.nombre, self.piedra = nombre, piedra
        self.a, self.b = np.array(a), np.array(b)
        self.largo = float(np.hypot(*(self.b - self.a)))
        self.d = (self.b - self.a) / self.largo
        self.u = np.array([self.d[1], -self.d[0]])
        self.y0, self.y1 = float(base(*self.a)[0]), float(base(*self.b)[0])
        self.borde = self.medio + self.acera
        self.rect = tablero(d)
        self.lomo = 0.9 if piedra else 0.4

    def alto(self, s):
        t = np.clip(np.asarray(s, float) / self.largo, 0, 1)
        k = t * t * (3 - 2 * t)
        return self.y0 + (self.y1 - self.y0) * (0.5 * t + 0.5 * k) + self.lomo * 0.5 * (1 - np.cos(2 * np.pi * t))

    def s_de(self, x, n):
        return (np.asarray(x) - self.a[0]) * self.d[0] + (np.asarray(n) - self.a[1]) * self.d[1]

    def p(self, s, u, y):
        q = self.a + self.d * s + self.u * u
        return np.array([q[0], y, -q[1]])


P1 = Puente(CAV, "PuenteCabadas", True)
P2 = Puente(PADRE, "PuentePadreHidalgo", False)
PUENTES_ = [P1, P2]

# ------------------------------------------------------------------ suelo
BORDE = CALZADA.buffer(BISEL, quad_segs=3).difference(CALZADA).difference(TABLEROS).intersection(VISTA)
RALAS = [m.distance(RIBERA) < 1.5 for m in MANZANAS]
SUELO = VISTA.difference(CALZADA).difference(BORDE).difference(TABLEROS)
VERDE = unary_union([RIBERA] + [m for m, r in zip(MANZANAS, RALAS) if r] + [CAMELLON.buffer(-BISEL)]).buffer(0)
CONSTRUIDO = unary_union([CALZADA.buffer(BISEL), *MANZANAS, SUELO.difference(RIBERA)]).buffer(0.01)
for g in (CONSTRUIDO, RIO):
    shapely.prepare(g)


def terreno(x, n):
    """Suelo fuera de la calzada: banqueta, tierra y barranca del río."""
    h = base(x, n) + ALTO
    p = shapely.points(np.atleast_1d(x), np.atleast_1d(n))
    dr = shapely.distance(p, RIO)
    cerca = dr < 40
    if cerca.any():
        dc = np.where(cerca, shapely.distance(p, CONSTRUIDO), 0)
        t = np.where(dc <= 0.02, 1.0, np.maximum(dr / np.maximum(dr + dc, 1e-6), np.clip(dr / 30, 0, 1)))
        h = np.where(cerca, -0.35 + (h + 0.35) * t, h)
        dentro = shapely.intersects(p, RIO)
        fondo = shapely.distance(p, RIO.exterior)
        h = np.where(dentro, -0.35 - 0.85 * np.clip(fondo / 4, 0, 1), h)
    return h


def bajo_puente(x, n):
    h = terreno(x, n)
    for p in PUENTES_:
        s = p.s_de(x, n)
        en = shapely.distance(shapely.points(x, n), p.rect) < 0.05
        h = np.where(en, np.minimum(h, p.alto(s) - 1.1), h)
    return h


def bisel(x, n):
    d = np.clip(shapely.distance(shapely.points(x, n), CALZADA) / BISEL, 0, 1)
    return base(x, n) + ALTO * np.where(d > 0.8, 1, 0)


def cortar(g, altura, color):
    """Trocea un polígono en celdas y lo apoya en el relieve: {(zona, bloque): [(tri, color)]}."""
    sal = {}
    g = shapely.make_valid(shapely.set_precision(g, 0.001))
    x0, n0, x1, n1 = g.bounds
    for i in range(int(x0 // 120), int(x1 // 120) + 1):
        for j in range(int(n0 // 120), int(n1 // 120) + 1):
            grande = g.intersection(box(i * 120, j * 120, i * 120 + 120, j * 120 + 120))
            if grande.is_empty:
                continue
            for a in range(4):
                for b in range(4):
                    x, n = i * 120 + a * 30, j * 120 + b * 30
                    medio = grande.intersection(box(x, n, x + 30, n + 30))
                    if medio.is_empty:
                        continue
                    xs, ns = np.meshgrid(x + CELDA * np.arange(5), n + CELDA * np.arange(5))
                    celdas = shapely.intersection(medio, shapely.box(xs.ravel(), ns.ravel(), xs.ravel() + CELDA, ns.ravel() + CELDA))
                    ts = [triangulos(p) for c in celdas for p in polis(c) if p.area > 1e-4]
                    if not ts:
                        continue
                    ts = np.concatenate(ts)
                    k = ts.reshape(-1, 2)
                    h = altura(k[:, 0], k[:, 1]).reshape(-1, 3)
                    z = zona(x + 15, n + 15)
                    v = np.stack([ts[..., 0], h, -ts[..., 1]], 2)
                    cr = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
                    mal = cr[:, 1] > 0
                    v[mal] = v[mal][:, [0, 2, 1]]
                    v = v[np.linalg.norm(cr, axis=1) > 1e-6]
                    cv = np.broadcast_to(np.asarray(color), (len(v) * 3, 3))
                    sal.setdefault((z, i, j), []).append((v.reshape(-1, 3), cv))
    return sal


# ------------------------------------------------------------------ manzanas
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


ESPECIALES = unary_union([SANTUARIO, PRESIDENCIA, ESCUELA, TEATRO])
HUECOS = unary_union([l["rect"].buffer(0.05, join_style="mitre") for l in LOCALES])


def lotes(b, rala):
    """Predios de una manzana: huellas reales y, en el centro denso, relleno hasta la línea de calle."""
    util = b.difference(HUECOS).difference(ESPECIALES.buffer(0.05)).difference(ESCALINATA_IGLESIA.buffer(0.3)).buffer(0)
    reales = sorted([e for e in EDIFICIOS if e.intersects(b) and e.intersection(b).area > max(18, e.area * 0.4) and e.intersection(ESPECIALES).area < e.area * 0.4], key=lambda e: -e.area)
    sal, ocupado = [], Polygon()
    crudo = unary_union(reales) if reales else Polygon()
    for e in reales:
        g = e.simplify(0.8)
        if not rala:
            g = g.buffer(3.0, join_style="mitre").difference(crudo.difference(e.buffer(0.1))) if e.area > 60 else g.buffer(1.2, join_style="mitre")
        g = g.intersection(util).difference(ocupado).buffer(-0.6).buffer(0.6, join_style="mitre")
        for p in polis(g):
            if p.area > 16:
                sal += [(q, True) for q in (partir(p, 420) if p.area > 900 and not rala else [p])]
        ocupado = ocupado.union(g)
    if not rala:
        resto = util.difference(ocupado.buffer(0.02)).buffer(-1.1).buffer(1.1, join_style="mitre").intersection(util)
        sal += [(q, False) for p in polis(resto) for q in partir(p, 190) if q.area > 8]
    return [(p.simplify(0.12), r) for p, r in sal if p.geom_type == "Polygon"]


def hueco(m, a, b, t, ancho, y0, y1, color, arco=False, sep=0.05):
    """Puerta, ventana o arco pintado sobre el muro a→b (puntos en planta, t = metros desde a)."""
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([d[1], -d[0]])
    c = a + d * t + n * sep
    f = lambda u, y: (c[0] + d[0] * u, y, -(c[1] + d[1] * u))
    hacia = (n[0], 0, -n[1])
    w = ancho / 2
    if not arco:
        m.cuad(f(-w, y0), f(w, y0), f(w, y1), f(-w, y1), hacia, color)
        return
    y2 = y1 - w
    m.cuad(f(-w, y0), f(w, y0), f(w, y2), f(-w, y2), hacia, color)
    for k in range(6):
        p, q = np.pi * k / 6, np.pi * (k + 1) / 6
        m.tri(f(0, y2), f(w * np.cos(p), y2 + w * np.sin(p)), f(w * np.cos(q), y2 + w * np.sin(q)), hacia, color)


def edificio(muro, det, g, borde, pisos, color, techo, portal, detalles=True):
    g = shapely.geometry.polygon.orient(g)
    q = np.asarray(g.exterior.coords)
    h = base(q[:, 0], q[:, 1]) + ALTO
    if q[:, 0].size:
        h = np.minimum(h, terreno(q[:, 0], q[:, 1]) + 0.0)
    arriba = float(h.max()) + pisos * PISO + 0.5
    muro.prisma(g, float(h.min()) - 0.8, arriba, color, techo)
    if not detalles:
        return
    for a, b in zip(q[:-1], q[1:]):
        l = np.hypot(*(b - a))
        if l < 2.6:
            continue
        centro = Point((a + b) / 2)
        if borde.distance(centro) > 0.4:
            continue
        n = max(1, int(l // 3.4))
        es_portal = portal is not None and portal.distance(centro) < 24
        for k in range(n):
            t = l * (k + 0.5) / n
            p = a + (b - a) / l * t
            y = float(base(*p)[0]) + ALTO
            if es_portal:
                hueco(det, a, b, t, 3.0, y, y + 3.85, CANTERA, True, 0.04)
                hueco(det, a, b, t, 2.4, y, y + 3.5, VIDRIO, True, 0.07)
            elif k % 3 == 1 or n == 1:
                hueco(det, a, b, t, 1.3, y, y + 2.8, PUERTA)
            elif random.random() < 0.55:
                hueco(det, a, b, t, 2.5, y, y + 2.9, CORTINA)
            else:
                hueco(det, a, b, t, 1.3, y + 1.0, y + 2.8, VIDRIO)
            for s in range(1, pisos):
                yy = arriba - 0.5 - PISO * (pisos - s)
                if yy > y + 3.2:
                    hueco(det, a, b, t, 1.2, yy + 0.5, yy + 2.8, VIDRIO)


# ------------------------------------------------------------------ portales
# Los .glb salen de tools/build_portales_kit.py: mismas medidas en los dos archivos.
P_TRAMO, P_FONDO, P_ANDEN, P_REMATE = 3.0, 3.7, 0.18, 8.4
P_HOLGURA = 0.35  # entre el muro del módulo y el del predio: cabe el hueco de las puertas


class Portal:
    """Frente recto de la plaza: esquina + n tramos + esquina."""

    def __init__(self, nombre, a, b, n, ancla):
        a, b = np.array(a, float), np.array(b, float)
        self.nombre, self.n = nombre, n
        self.t = (b - a) / np.hypot(*(b - a))
        self.fuera = np.array([self.t[1], -self.t[0]])
        if any(m.contains(Point((a + b) / 2 + self.fuera * 3)) for m in MANZANAS):
            self.fuera = -self.fuera
        self.largo = 2 * P_FONDO + n * P_TRAMO
        # ancla: 0 = empieza en a, 1 = termina en b, 0.5 = centrado.
        self.a = a + self.t * (np.hypot(*(b - a)) - self.largo) * ancla
        s = np.linspace(0, self.largo, 60)
        q = self.a + self.t * s[:, None]
        self.k, self.y0 = np.polyfit(s, terreno(q[:, 0], q[:, 1]), 1)
        self.franja = self.planta(-12, self.largo + 12, -P_FONDO - P_HOLGURA, 8)
        self.tramo = self.planta(0, self.largo, -P_FONDO - P_HOLGURA, 0)

    def punto(self, s, w):
        return self.a + self.t * s + self.fuera * w

    def planta(self, s0, s1, w0, w1):
        return Polygon([self.punto(s0, w0), self.punto(s1, w0), self.punto(s1, w1), self.punto(s0, w1)])

    def alto(self, s):
        return self.y0 + self.k * s

    def piezas(self):
        """[escena, s, w, altura] del centro de la base de cada módulo, inclinados con la calle."""
        menos, mas = "portal_modulo_esquina_espejo", "portal_modulo_esquina"
        # +X del módulo, con su -Z hacia la plaza.
        eje_x = np.array([self.fuera[1], -self.fuera[0]])
        sentido = 1 if eje_x @ self.t > 0 else -1
        ini, fin = (menos, mas) if sentido > 0 else (mas, menos)
        lista = [(ini, P_FONDO / 2)]
        for k in range(self.n):
            es_tienda = self.nombre == "Sur" and k == TRAMO_TIENDA
            lista.append(("portal_modulo_tramo_tienda" if es_tienda else "portal_modulo_tramo_cortina" if k % 5 in (1, 3) else "portal_modulo_tramo", P_FONDO + (k + 0.5) * P_TRAMO))
        lista.append((fin, self.largo - P_FONDO / 2))
        x = np.array([eje_x[0], self.k * sentido, -eje_x[1]])
        sal = []
        for escena, s in lista:
            q = self.punto(s, -P_FONDO / 2)
            sal.append(dict(escena=escena, p=g3(*q, self.alto(s))))
        return dict(nombre=self.nombre, x=(x / np.linalg.norm(x)).round(6).tolist(), piezas=sal)


PORTALES = [
    Portal("Noreste", (-173.45, 39.65), (-105.69, -36.54), 32, 0.35),
    Portal("Sur", (-191.47, -18.32), (-113.48, -59.22), 27, 0.5),
]
# Interior Abierto 1: ocupa, detrás del portal, el hueco que deja TIENDA["rect"] entre los predios.
TRAMO_TIENDA = 13
LOCAL_ANCHO, LOCAL_FONDO, LOCAL_ALTO, LOCAL_MURO = 9.0, 5.3, 3.5, 0.4
PORTAL_TIENDA = PORTALES[1]
S_TIENDA = P_FONDO + (TRAMO_TIENDA + 0.5) * P_TRAMO
ALTO_TIENDA = float(PORTAL_TIENDA.alto(S_TIENDA)) + P_ANDEN


def piso_sobre_tienda(m):
    """Segundo piso encima del local: cierra el hueco sin tapar el interior."""
    g = TIENDA["rect"].buffer(0.3, join_style="mitre").difference(PORTAL_TIENDA.franja)
    m.prisma(max(polis(g), key=lambda q: q.area), ALTO_TIENDA + LOCAL_ALTO + 0.02, ALTO_TIENDA + P_REMATE - 0.06, FACHADAS[2], TECHOS[0], True)


def recortar_portal(g, portal):
    """Quita del predio el corredor y ochava la esquina que queda a su lado."""
    g = g.difference(portal.franja)
    lejos = P_FONDO + P_HOLGURA
    for s, d in ((0, -1), (portal.largo, 1)):
        g = g.difference(Polygon([portal.punto(s + d * u, w - lejos) for u, w in ((0.02, 1), (12, 1), (12, -12), (0.02, 0))]))
    return max(polis(g.buffer(-0.2).buffer(0.2, join_style="mitre")), key=lambda p: p.area, default=Polygon())


def edificio_portal(muro, det, g, borde, pisos, color, techo, portal):
    """Predio detrás del portal: al menos dos pisos, rasante con el remate de los módulos."""
    g = shapely.geometry.polygon.orient(recortar_portal(g, portal).simplify(0.05))
    if g.is_empty:
        return
    q = np.asarray(g.exterior.coords)
    s = np.clip((q - portal.a) @ portal.t, 0, portal.largo)
    suelo = terreno(q[:, 0], q[:, 1])
    frente = np.abs((q - portal.a) @ portal.fuera + P_FONDO + P_HOLGURA) < 0.1
    piso = float(portal.alto(s[frente]).min() if frente.any() else portal.alto(s).min()) + P_ANDEN
    arriba = piso + P_REMATE - 0.06 + PISO * (max(pisos, 2) - 2)
    muro.prisma(g, float(suelo.min()) - 0.8, arriba, color, techo)
    for a, b in zip(q[:-1], q[1:]):
        l = np.hypot(*(b - a))
        if l < 2.2:
            continue
        c = (a + b) / 2
        n = max(1, int(l // 3.4))
        al_frente = abs((c - portal.a) @ portal.fuera + P_FONDO + P_HOLGURA) < 0.1
        calle = borde.distance(Point(c)) < 0.4
        ochava = not al_frente and not calle and Point(c).distance(portal.tramo) < 6 and g.exterior.distance(Point(c)) < 0.01 and abs(((b - a) / l) @ portal.t) > 0.3 and abs(((b - a) / l) @ portal.t) < 0.95
        for k in range(n):
            t = l * (k + 0.5) / n
            p = a + (b - a) / l * t
            y = suelo_en(*p)
            if calle or ochava:
                hueco(det, a, b, t, 1.6, y, y + 2.95, CANTERA)
                hueco(det, a, b, t, 1.3, y, y + 2.8, PUERTA if k % 2 == 0 else CORTINA, False, 0.07)
            for nivel in range(2 if al_frente else 1, max(pisos, 2)):
                if al_frente or calle or ochava:
                    yy = arriba - 0.4 - PISO * (max(pisos, 2) - nivel)
                    hueco(det, a, b, t, 1.5, yy + 0.4, yy + 2.95, CANTERA)
                    hueco(det, a, b, t, 1.2, yy + 0.5, yy + 2.8, VIDRIO, False, 0.07)


def calles_de(g):
    ls = sorted([(l.distance(g), v["tags"].get("name", "")) for l, *_, v in VIAS + [(l, m, v) for l, m, v in PEATONAL]], key=lambda z: z[0])
    r = []
    for d, n in ls:
        n = n.replace("Calle ", "").replace("Avenida ", "Av. ").replace("Boulevard", "Blvd.").replace("Licenciado ", "")
        if d < 9 and n and n != "enlace" and n not in r:
            r.append(n)
    return r[:5]


SALIDA = {"mallas": [], "manzanas": [], "puentes": []}
_bin = []
_n = 0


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


def g3(x, n, y):
    return [round(float(x), 3), round(float(y), 3), round(float(-n), 3)]


def hacer_suelo():
    # El suelo de las calles vestidas lo pone su propio .glb (tools/build_calle_*.py).
    vestido = calles.CALLE.difference(SANTUARIO).difference(ATRIO).difference(ESCALINATA).difference(calles.PREDIOS).union(calles.explanada(sys.modules["__main__"]))
    capas = [("Asfalto", CALZADA, base, BLANCO), ("Banquetas", BORDE.difference(vestido), bisel, (1.06, 1.04, 1.0)),
             ("Banquetas", SUELO.difference(VERDE).difference(ABIERTO).difference(vestido), terreno, BLANCO),
             ("Banquetas", SUELO.difference(VERDE).intersection(ABIERTO).difference(vestido), terreno, ADOQUIN),
             ("Tierra", SUELO.intersection(VERDE), terreno, CESPED), ("Tierra", TABLEROS, bajo_puente, (0.8, 0.85, 0.65))]
    junto = {}
    for nombre, g, f, color in capas:
        for k, lista in cortar(g, f, color).items():
            junto.setdefault((nombre, k), []).extend(lista)
    for (nombre, (z, i, j)), lista in sorted(junto.items()):
        guardar((np.concatenate([v for v, _ in lista]), np.concatenate([c for _, c in lista])), tipo="suelo", capa=nombre, zona=z, trozo=f"{i + 4}{j + 4}")
    m = Malla()
    for p in polis(RIO.buffer(2.5).intersection(VISTA)):
        for t in triangulos(p):
            m.tri(*[(x, 0.0, -n) for x, n in t], (0, 1, 0), BLANCO)
    guardar(m, tipo="rio")


# Costado poniente del Santuario, frente a la escuela (refs/calles/07_25_de_julio/a01_der, a02_der).
COSTADO_SANTUARIO = Polygon([(-288.5, -41.0), (-283.0, -19.0), (-268.0, -19.0), (-268.0, -44.0)])


def hacer_manzanas():
    cuenta = [0, 0, 0]
    fondo = [Malla(), Malla(), Malla()]
    orden = sorted(range(len(MANZANAS)), key=lambda i: (zona(*MANZANAS[i].representative_point().coords[0]), -round(MANZANAS[i].centroid.y / 60), MANZANAS[i].centroid.x))
    for i in orden:
        b, rala = MANZANAS[i], RALAS[i]
        c = b.representative_point() if not b.contains(b.centroid) else b.centroid
        z = zona(c.x, c.y)
        ls = lotes(b, rala)
        lejos = b.intersection(JUEGO.buffer(-1)).area < 40
        muro, det = (fondo[z], Malla()) if lejos else (Malla(), Malla())
        borde = b.exterior
        ocup = unary_union([p for p, _ in ls]) if ls else Polygon()
        for p, real in ls:
            if not p.intersects(JUEGO.buffer(30)):
                continue
            # Ningún predio asoma sobre la banqueta.
            p = max(polis(p.intersection(b)), key=lambda g: g.area, default=p)
            pisos = random.choices([1, 2, 3], [3, 5, 1 if p.area > 60 else 0])[0]
            if p.area > 600 or p.area < 30:
                pisos = 1
            portal = PARQUE if z == 0 else None
            argumentos = (p, ocup.boundary if rala else borde, pisos, random.choice(FACHADAS), random.choice(TECHOS))
            tras = next((q for q in PORTALES if z == 0 and p.intersection(q.franja).area > 1.0 and q.franja.intersects(b.exterior)), None)
            con_portal = tras is not None and b.intersects(tras.tramo.buffer(-1))
            if p.intersects(TERRAZA.buffer(-0.5)) or p.intersection(COSTADO_SANTUARIO).area > 10.0:
                # El local genérico que ocupaba la terraza de la escuela, y el que tapaba el costado del
                # Santuario hacia la Plazuela Cabadas (ahí solo está el muro de cantera del templo):
                # gasta su azar y no se dibuja.
                edificio(Malla(), Malla(), *argumentos, portal, not lejos)
            elif p.intersects(calles.PREDIOS_TODOS.buffer(-0.2)):
                # Sitio de los negocios de una calle vestida: el predio genérico queda detrás.
                azar = random.getstate()
                queda = calles.recortar(recortar_portal(p, tras) if con_portal else p)
                if queda.area > 3 and con_portal and not p.intersects(calles.PREDIOS.buffer(-0.2)):
                    edificio_portal(muro, det, queda, *argumentos[1:], tras)  # sigue a ras del portal
                elif queda.area > 3:
                    edificio(muro, det, queda, *argumentos[1:], portal, not lejos)
                random.setstate(azar)
                edificio(Malla(), Malla(), *argumentos, portal, not lejos)
            elif not con_portal:
                edificio(muro, det, *argumentos, portal, not lejos)
            else:
                # Gasta los mismos números al azar que antes: el resto de la ciudad no cambia.
                edificio(Malla(), Malla(), *argumentos, portal, not lejos)
                edificio_portal(muro, det, *argumentos, tras)
        if lejos or not ls:
            continue
        if b.intersects(TIENDA["rect"]):
            piso_sobre_tienda(muro)
        cuenta[z] += 1
        nombre = f"Block_{ZONAS[z]}_{cuenta[z]:02d}"
        o = g3(c.x, c.y, float(terreno([c.x], [c.y])[0]))
        guardar(muro, tipo="manzana", nombre=nombre, capa="Blockout", zona=z, origen=o)
        guardar(det, tipo="manzana", nombre=nombre, capa="Detalles", zona=z, origen=o)
        x0, n0, x1, n1 = b.bounds
        SALIDA["manzanas"].append(dict(nombre=nombre, zona=z, origen=o, area=round(b.area), ancho=round(x1 - x0, 1), fondo=round(n1 - n0, 1), predios=len(ls), reales=sum(r for _, r in ls), calles=calles_de(b), contorno=[[round(x - c.x, 2), round(-(n - c.y), 2)] for x, n in b.exterior.coords]))
    for z in range(3):
        guardar(fondo[z], tipo="fondo", zona=z)


def especial(nombre, centro, dibujar, con_rampa=False):
    sol, det, ram = Malla(), Malla(), Malla()
    dibujar(sol, det, ram) if con_rampa else dibujar(sol, det)
    o = g3(*centro, float(terreno([centro[0]], [centro[1]])[0]))
    z = zona(*centro)
    guardar(sol, tipo="manzana", nombre=nombre, capa="Blockout", zona=z, origen=o, especial=True)
    guardar(det, tipo="manzana", nombre=nombre, capa="Detalles", zona=z, origen=o, especial=True)
    # Solo colisión: los escalones se ven, pero se sube por una rampa lisa.
    guardar(ram, tipo="rampa", nombre=nombre, zona=z, origen=o)


def suelo_en(x, n):
    return float(terreno([x], [n])[0])


# Atrio del Santuario: terraza arbolada con escalinata hacia la plaza (esquina redondeada).
# Trazado sobre Street View y la foto satelital; alturas estimadas (unos 7 escalones).
PELDANO, HUELLA, N_ATRIO, N_PELDANOS, Y_ATRIO = 0.16, 0.32, 11, 14, 15.2
AT_O, AT_E, AT_S = np.array([-239.2, 2.2]), np.array([-205.0, -15.1]), np.array([-214.3, -32.6])
AT_D = (AT_E - AT_O) / np.hypot(*(AT_E - AT_O))
AT_N = np.array([-AT_D[1], AT_D[0]])
AT_LADO = (AT_S - AT_E) / np.hypot(*(AT_S - AT_E))
AT_IGLESIA = unary_union([SANTUARIO, ESCUELA])
ATRIO_IGLESIA = Polygon([AT_O, AT_O + AT_N * 1.8, AT_E + AT_N * 1.8, AT_E, AT_S, (-223.7, -28.0), (-221.0, -22.8), (-226.7, -19.9), (-220.4, -7.3)]).buffer(0).difference(AT_IGLESIA)
# Al poniente el atrio sigue, cada vez más angosto, delante del muro de piedra de la escuela.
TERRAZA = Polygon([calles.F_ESCUELA.a, AT_O, AT_O + AT_N * 1.8, calles.F_ESCUELA.p(calles.F_ESCUELA.largo, -calles.TERRAZA_FONDO), calles.F_ESCUELA.b]).buffer(0.01).difference(AT_IGLESIA)
ATRIO = ATRIO_IGLESIA.union(TERRAZA).buffer(0.02, join_style="mitre").buffer(-0.02, join_style="mitre").difference(AT_IGLESIA)
# Por el costado la escalinata solo da la vuelta 5 m; después sigue un muro.
AT_C = AT_E + AT_LADO * 5
AT_VUELTA = Polygon([AT_C - AT_D * 80, AT_C + AT_D * 30, AT_C + AT_D * 30 - AT_LADO * 60, AT_C - AT_D * 80 - AT_LADO * 60])


def escalon_atrio(k):
    g = ATRIO_IGLESIA.union(ATRIO_IGLESIA.buffer(min(k, N_ATRIO) * HUELLA, quad_segs=6).intersection(AT_VUELTA)).difference(AT_IGLESIA)
    return max(polis(g), key=lambda q: q.area)


def escalon(k):
    """Huella de los k primeros peldaños: los del atrio y los de la terraza de la escuela, que son más porque ahí el piso baja."""
    g = escalon_atrio(k).union(ATRIO.union(TERRAZA.buffer(k * HUELLA, quad_segs=6)).difference(AT_IGLESIA))
    return max(polis(g.buffer(0.01).buffer(-0.01)), key=lambda q: q.area)


def peldano_libre(anillo, altura):
    """Parte del peldaño que queda por encima del piso de la plaza."""
    x0, n0, x1, n1 = anillo.bounds
    xs, ns = (q.ravel() for q in np.meshgrid(np.arange(x0 - 1, x1 + 1, 0.25), np.arange(n0 - 1, n1 + 1, 0.25)))
    bajo = terreno(xs + 0.125, ns + 0.125) < altura
    zona_ = unary_union(shapely.box(xs[bajo], ns[bajo], xs[bajo] + 0.25, ns[bajo] + 0.25))
    return anillo.intersection(zona_.buffer(0.6).buffer(-1.2).buffer(0.6).simplify(0.15))


ESCALINATA = escalon(N_PELDANOS)
ESCALINATA_IGLESIA = escalon_atrio(N_ATRIO)
# Teatro del Pueblo: foro abierto hacia la plaza con una escalera en cada costado.
TE_C = np.array(TEATRO.centroid.coords[0])
TE_U = np.array([4.5, 9.7]) / math.hypot(4.5, 9.7)
TE_W = np.array([TE_U[1], -TE_U[0]])


def foro(s0, s1, t0, t1):
    return Polygon([TE_C + TE_U * a + TE_W * b for a, b in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])


FORO = foro(-6.7, 6.7, -3.45, 3.45)


def baranda(m, a, b, alto=0.95, paso=0.35):
    """Barandal de herrería entre dos puntos 3D (a ras del piso), visible por ambos lados."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = np.array([0, alto, 0])
    lado = np.cross(b - a, (0, 1, 0))
    negro = (0.12, 0.12, 0.13)
    t = np.array([0, 0.06, 0])
    for h in (lado, -lado):
        for y in (v, v * 0.12):
            m.cuad(a + y - t, b + y - t, b + y, a + y, h, negro)
        n = max(1, int(np.hypot(*(b - a)[[0, 2]]) / paso))
        g = (b - a) / np.linalg.norm(b - a) * 0.015
        for k in range(n + 1):
            p = a + (b - a) * k / n
            m.cuad(p - g, p + g, p + g + v, p - g + v, h, negro)


def teatro(m, d, ram):
    q = np.asarray(FORO.exterior.coords)
    suelo = terreno(q[:, 0], q[:, 1])
    y0, y = float(suelo.min()) - 0.6, float(suelo.max()) + 2.1
    piedra, friso, piso = (0.8, 0.72, 0.62), (0.74, 0.65, 0.56), (0.66, 0.58, 0.5)
    S, T = 5.35, 3.4
    p3 = lambda s, t, h: np.array([*(TE_C + TE_U * s + TE_W * t), 0])[[0, 2, 1]] * (1, 1, -1) + (0, h, 0)
    m.prisma(foro(-S, S, -T, T), y0, y, piedra, piso)
    d.prisma(foro(-S - 0.08, S + 0.08, T - 0.02, T + 0.1), y - 0.22, y - 0.02, friso, friso, True)
    for s in (-1, 1):
        for t in (-1, 1):
            c = (s * (S - 0.35), t * (T - 0.35))
            m.prisma(foro(c[0] - 0.24, c[0] + 0.24, c[1] - 0.24, c[1] + 0.24), y, y + 3.9, piedra)
            for h, w in ((0, 0.33), (3.65, 0.33)):
                d.prisma(foro(c[0] - w, c[0] + w, c[1] - w, c[1] + w), y + h, y + h + 0.25, friso, friso, True)
    # Entablamento con friso de dentículos y cornisa.
    m.prisma(foro(-S - 0.15, S + 0.15, -T - 0.15, T + 0.15), y + 3.9, y + 4.75, piedra, None, True)
    d.prisma(foro(-S - 0.45, S + 0.45, -T - 0.45, T + 0.45), y + 4.75, y + 5.05, friso, TECHOS[0], True)
    e = [(-S - 0.15, -T - 0.15), (S + 0.15, -T - 0.15), (S + 0.15, T + 0.15), (-S - 0.15, T + 0.15)]
    for (s0, t0), (s1, t1) in zip(e, e[1:] + e[:1]):
        a, b = TE_C + TE_U * s0 + TE_W * t0, TE_C + TE_U * s1 + TE_W * t1
        if (np.array([(b - a)[1], -(b - a)[0]]) @ ((a + b) / 2 - TE_C)) < 0:
            a, b = b, a
        l = np.hypot(*(b - a))
        for k in range(int(l / 0.6)):
            hueco(d, a, b, (k + 0.5) * l / int(l / 0.6), 0.3, y + 4.4, y + 4.62, CANTERA_OSC, False, 0.03)
    # Concha: plafón inclinado que baja hacia el fondo.
    claro = (0.86, 0.8, 0.7)
    fr, at = T - 0.6, -T + 0.4
    a, b, c, e2 = p3(-S + 0.5, fr, y + 3.88), p3(S - 0.5, fr, y + 3.88), p3(S - 0.5, at, y + 2.7), p3(-S + 0.5, at, y + 2.7)
    d.cuad(a, b, c, e2, (0, -1, 0), claro)
    f1, f2 = p3(-S + 0.5, at, y + 3.9), p3(S - 0.5, at, y + 3.9)
    atras = p3(0, -1, 0) - p3(0, 0, 0)
    d.cuad(e2, c, f2, f1, atras, claro)
    for x, z, w, sg in ((a, e2, f1, -1), (b, c, f2, 1)):
        d.tri(x, z, w, (p3(sg, 0, 0) - p3(0, 0, 0)), claro)
    baranda(d, p3(-S + 0.6, -T + 0.12, y), p3(S - 0.6, -T + 0.12, y))
    for h in (atras, -atras):
        ram.cuad(p3(-S, -T + 0.12, y), p3(S, -T + 0.12, y), p3(S, -T + 0.12, y + 1), p3(-S, -T + 0.12, y + 1), h, piedra)
    # Escaleras: suben del frente al fondo, con una bodega bajo el descanso.
    n, ini, fin_ = 12, T - 0.3, -0.5
    pie = y - 2.1
    for sg in (-1, 1):
        s0, s1 = sorted((sg * S, sg * (S + 1.3)))
        fuera = p3(sg, 0, 0) - p3(0, 0, 0)
        m.prisma(foro(s0, s1, -T, fin_), y0, y, piedra, piso)
        # Los peldaños negativos quedan enterrados o cubren el desnivel de la plaza.
        for k in range(-4, n):
            t1, t0 = ini + (fin_ - ini) * k / n, ini + (fin_ - ini) * (k + 1) / n
            d.prisma(foro(s0, s1, t0, t1), y0, pie + 2.1 * (k + 1) / n, piedra, piso)
        o = sg * (S + 1.3)
        # La rampa va 2.1 m en 3.6 m; sigue 1.2 m más, 0.7 m por debajo del pie.
        ram.cuad(p3(s0, ini + 1.2, pie - 0.7), p3(s1, ini + 1.2, pie - 0.7), p3(s1, fin_, y), p3(s0, fin_, y), (0, 1, 0), piedra)
        ram.tri(p3(o, ini, y0), p3(o, fin_, y0), p3(o, fin_, y), fuera, piedra)
        ram.tri(p3(o, ini, y0), p3(o, ini, pie), p3(o, fin_, y), fuera, piedra)
        ex = sg * (S + 1.24)
        baranda(d, p3(ex, ini, pie + 0.1), p3(ex, fin_, y))
        baranda(d, p3(ex, fin_, y), p3(ex, -T + 0.06, y))
        baranda(d, p3(sg * S, -T + 0.06, y), p3(ex, -T + 0.06, y))
        a, b = TE_C + TE_U * o + TE_W * fin_, TE_C + TE_U * o - TE_W * T
        if (np.array([(b - a)[1], -(b - a)[0]]) @ (TE_U * sg)) < 0:
            a, b = b, a
        hueco(d, a, b, (T + fin_) / 2, 1.0, float(suelo.min()), y - 0.2, (0.2, 0.2, 0.2))


def atrio(m, d, ram):
    pisos_, canto = (0.78, 0.68, 0.6), (0.7, 0.55, 0.47)
    q = np.asarray(ESCALINATA.exterior.coords)
    y0 = float(terreno(q[:, 0], q[:, 1]).min()) - 0.4
    m.prisma(ATRIO, y0, Y_ATRIO, canto, pisos_)
    for k in range(1, N_PELDANOS + 1):
        for g in polis(escalon(k).difference(escalon(k - 1))):
            if g.area > 0.05:
                d.prisma(g, y0, Y_ATRIO - PELDANO * k, canto, pisos_)
                alto = lambda p: Y_ATRIO - PELDANO / HUELLA * min(ATRIO.distance(Point(p)), HUELLA * N_PELDANOS)
                for t in triangulos(g):
                    ram.tri(*[(x, alto((x, n)), -n) for x, n in t], (0, 1, 0), canto)
    # Laureles podados en jardineras y bancas de herrería, como en la foto.
    for k in range(4):
        x, n = AT_E - AT_D * (2.6 + 4.1 * k) - AT_N * 2.2
        m.cono(x, n, Y_ATRIO - 0.1, 0.95, 0.95, 0.5, 10, canto)
        m.cono(x, n, Y_ATRIO + 0.3, 0.24, 0.2, 2.3, 6, (0.8, 0.78, 0.74))
        d.cono(x, n, Y_ATRIO + 2.3, 1.3, 1.85, 0.7, 10, HOJA_OSCURA)
        d.cono(x, n, Y_ATRIO + 3.0, 1.85, 1.7, 1.0, 10, HOJA)
        d.cono(x, n, Y_ATRIO + 4.0, 1.7, 0.7, 0.7, 10, HOJA)
        if k < 3:
            bx, bn = np.array([x, n]) - AT_D * 2.05
            g = math.atan2(AT_D[1], AT_D[0])
            m.caja((bx, bn, Y_ATRIO + 0.36), (1.6, 0.08, 0.5), g, (0.14, 0.14, 0.15))
            m.caja((*(np.array([bx, bn]) - AT_N * 0.24), Y_ATRIO), (1.6, 0.9, 0.05), g, (0.14, 0.14, 0.15))


def hacer_centro():
    def santuario(m, d, ram):
        atrio(m, d, ram)
        y = float(min(base(*np.asarray(SANTUARIO.exterior.coords).T))) + ALTO
        yt = float(max(base(*np.asarray(SANTUARIO.exterior.coords).T))) + ALTO
        crema, rosa = (0.82, 0.66, 0.55), (0.66, 0.4, 0.33)
        cuerpo = SANTUARIO
        m.prisma(cuerpo, y - 1, yt + 11.5, crema, rosa)
        # Crucero, tambor y cúpula (Ø 23 m en la foto satelital).
        cx, cn, g = -238.0, -40.0, math.atan2(-30.9, 53.9)
        m.caja((cx, cn, yt + 11.4), (25, 4.6, 25), g, crema, rosa)
        m.cono(cx, cn, yt + 16, 11.4, 11.4, 4.5, 16, crema)
        r, h0 = 11.5, yt + 20.5
        for k in range(6):
            a, b = math.pi / 2 * k / 6, math.pi / 2 * (k + 1) / 6
            m.cono(cx, cn, h0 + 10.5 * math.sin(a), r * math.cos(a), max(r * math.cos(b), 1.6), 10.5 * (math.sin(b) - math.sin(a)), 16, (0.78, 0.68, 0.42) if k % 2 == 0 else (0.72, 0.62, 0.4))
        m.cono(cx, cn, h0 + 10.3, 1.7, 1.5, 4.0, 8, CANTERA)
        m.cono(cx, cn, h0 + 14.3, 1.9, 0.1, 2.4, 8, CANTERA_OSC)
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            p = np.array([cx + 11.45 * math.cos(a), cn + 11.45 * math.sin(a)])
            t = np.array([-math.sin(a), math.cos(a)])
            hueco(d, p - t, p + t, 1.0, 1.5, yt + 16.8, yt + 19.8, VIDRIO, True, 0.06)
        # Torre del reloj: base encalada y tres cuerpos de cantera.
        tx, tn = -238.6, -4.2
        m.caja((tx, tn, y - 1), (7.4, yt - y + 19, 7.4), g, (0.9, 0.89, 0.86), CANTERA)
        yy = yt + 18
        for w, h in ((6.6, 7.0), (5.6, 6.2), (4.6, 5.4)):
            m.caja((tx, tn, yy), (w + 1.0, 0.5, w + 1.0), g, CANTERA_OSC)
            m.caja((tx, tn, yy + 0.5), (w, h - 0.5, w), g, CANTERA)
            for k in range(4):
                a = g + k * math.pi / 2
                dd, nn = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
                p = np.array([tx, tn]) + nn * w / 2
                hueco(d, p - dd * 2, p + dd * 2, 2.0, w * 0.36, yy + 1.2, yy + h - 1.0, VIDRIO, True, 0.06)
            yy += h
        m.cono(tx, tn, yy, 2.3, 0.2, 3.4, 8, CANTERA_OSC)
        q = np.asarray(shapely.geometry.polygon.orient(SANTUARIO).exterior.coords)
        for a, b in zip(q[:-1], q[1:]):
            l = np.hypot(*(b - a))
            if l < 8:
                continue
            for k in range(int(l // 7)):
                t = l * (k + 0.5) / int(l // 7)
                hueco(d, a, b, t, 1.6, yt + 4.5, yt + 9.0, VIDRIO, True, 0.12)
        # Fachada encalada hacia la plaza, con su cornisa y el portón sobre el atrio.
        blanca = Polygon([(-241.9, -3.1), (-239.2, 2.2), (-220.4, -7.3), (-226.7, -19.9), (-246.0, -11.0)]).buffer(0.04, join_style="mitre").difference(ESCUELA)
        for g_ in polis(blanca):
            m.prisma(g_, y - 1, yt + 11.6, (0.92, 0.91, 0.88), rosa)
        y = Y_ATRIO
        a, b = np.array([-239.2, 2.2]), np.array([-220.4, -7.3])
        if shapely.LinearRing(q).is_ccw:
            a, b = b, a
        hueco(d, a, b, 10.6, 4.6, y, y + 7.2, CANTERA_OSC, True, 0.12)
        hueco(d, a, b, 10.6, 3.6, y, y + 6.4, PUERTA, True, 0.16)

    especial("Block_Centro_Santuario", (-252.0, -38.0), santuario, True)

    def civil(g, pisos, color, techo, portal):
        return lambda m, d: edificio(m, d, g, g.exterior, pisos, color, techo, portal)

    def presidencia(m, d):
        """Lo que queda detrás del palacio modelado. Gasta el mismo azar que el bloque entero: el resto del mapa no cambia."""
        civil(PRESIDENCIA, 2, (0.86, 0.7, 0.5), TECHOS[0], PRESIDENCIA)(Malla(), Malla())
        azar = random.getstate()
        for p in polis(PRESIDENCIA.difference(calles.PREDIOS_TODOS).buffer(-0.6).buffer(0.6, join_style="mitre")):
            if p.area > 8:
                edificio(m, d, p, p.exterior, 2, (0.86, 0.7, 0.5), TECHOS[0], None)
        random.setstate(azar)

    especial("Block_Centro_Presidencia", (-230.0, 40.0), presidencia)
    libre = ESCUELA.difference(SANTUARIO.buffer(0.1))
    especial("Block_Centro_Escuela", tuple(libre.centroid.coords[0]), lambda m, d: [edificio(m, d, p, p.exterior, 2, FACHADAS[5], TECHOS[0], None) for p in polis(libre)])
    especial("Block_Centro_Teatro", tuple(TEATRO.centroid.coords[0]), teatro, True)

    def plaza(m, d):
        # Laureles podados en bloque: el marco verde del jardín.
        seto = PARQUE.buffer(-1.2).difference(PARQUE.buffer(-6.6)).difference(Polygon([(-146, -50), (-100, -50), (-100, -18), (-131, -18)]))
        for p in polis(seto.simplify(0.2)):
            h = suelo_en(*p.representative_point().coords[0])
            for q in polis(p.intersection(shapely.union_all([box(x, -60, x + 12, 60) for x in range(-228, -96, 12)]))):
                for i in range(-228, -96, 12):
                    for r in polis(q.intersection(box(i, -60, i + 12, 60))):
                        y = suelo_en(*r.representative_point().coords[0])
                        d.prisma(r, y + 2.5, y + 5.0, HOJA_OSCURA, HOJA, True)
                break
        for anillo in [PARQUE.buffer(-3.9).exterior]:
            for s in np.arange(0, anillo.length, 6.5):
                p = anillo.interpolate(s)
                if seto.contains(p):
                    m.cono(p.x, p.y, suelo_en(p.x, p.y) - 0.2, 0.25, 0.2, 3.0, 5, (0.8, 0.78, 0.74))
        for ident in (557114136, 557114137, 557114131, 557114132):
            for g in polis(poli(ident).buffer(-0.4).difference(ESPECIALES.buffer(0.8)).difference(PARQUE.difference(PARQUE.buffer(-6.8)))):
                q = np.asarray(g.exterior.coords)
                y = terreno(q[:, 0], q[:, 1])
                m.prisma(g, float(y.min()) - 0.3, float(y.max()) + 0.45, CANTERA, (0.33, 0.47, 0.23))
                x0, n0, x1, n1 = g.bounds
                for _ in range(int(g.area / 45)):
                    p = Point(random.uniform(x0, x1), random.uniform(n0, n1))
                    if g.buffer(-1.4).contains(p):
                        d.arbol(p.x, p.y, float(y.max()) + 0.4, random.uniform(0.9, 1.5))
        # Quiosco
        x, n = -177.3, 2.1
        y = suelo_en(x, n)
        m.cono(x, n, y - 0.3, 6.6, 6.6, 1.2, 10, CANTERA)
        for k in range(10):
            a = 2 * math.pi * k / 10
            d.cono(x + 5.9 * math.cos(a), n + 5.9 * math.sin(a), y + 0.9, 0.16, 0.14, 3.4, 5, CANTERA_OSC)
        d.cono(x, n, y + 4.2, 7.0, 7.0, 0.3, 10, CANTERA_OSC)
        d.cono(x, n, y + 4.5, 6.9, 0.8, 2.4, 10, (0.62, 0.3, 0.22))
        # Fuentes reales: El Fénix, Bicentenario, la de Melchor Ocampo y la de la plazoleta Cavadas.
        for x, n, r in ((-219.0, 23.1, 5.0), (-118.8, -43.9, 5.0), (-227.6, -71.8, 2.5), (34.0, 97.3, 4.1)):
            y = suelo_en(x, n)
            m.cono(x, n, y - 0.3, r, r, 0.85, 14, CANTERA)
            d.cono(x, n, y + 0.5, r - 0.5, r - 0.5, 0.08, 14, (0.35, 0.55, 0.6))
            m.cono(x, n, y + 0.4, 0.5, 0.35, 1.7, 8, CANTERA_OSC)
            d.cono(x, n, y + 2.0, 0.4, 1.4, 0.4, 10, CANTERA)

    especial("Block_Centro_PlazaPrincipal", (-165.0, 2.0), plaza)


PUNTOS_ARBOLES = []
TRONCOS = []  # Los esquiva la red de banquetas.


def hacer_arboles():
    puntos = []

    def libre(x, n, sep):
        return all((x - a) ** 2 + (n - b) ** 2 > sep * sep for a, b, *_ in puntos)
    for g in polis(CAMELLON.intersection(VISTA)):
        nucleo = g.buffer(-0.9)
        if nucleo.is_empty:
            continue
        x0, n0, x1, n1 = g.bounds
        for x in np.arange(x0, x1, 1.5):
            for n in np.arange(n0, n1, 1.5):
                if nucleo.contains(Point(x, n)) and libre(x, n, 9):
                    puntos.append((x, n, random.uniform(1.2, 1.7), False))
    fachadas = unary_union(MANZANAS)
    for l, m, v in PEATONAL:
        if v["id"] not in (277211118, 725688210):
            continue
        for lado in (-2.1, 2.1):
            o = l.offset_curve(lado)
            for s in np.arange(7, o.length - 5, 6.5):
                p = o.interpolate(s)
                if not ABIERTO.buffer(2).contains(p) and CALZADA.distance(p) > 3 and libre(p.x, p.y, 4) and fachadas.distance(p) > 1.4:
                    puntos.append((p.x, p.y, 1.15, True))
    ribera = RIBERA.intersection(VISTA).difference(RIO.buffer(3.5)).difference(CALZADA.buffer(3.5)).difference(TABLEROS.buffer(5))
    for g in polis(ribera):
        x0, n0, x1, n1 = g.bounds
        for _ in range(int(g.area / 18)):
            x, n = random.uniform(x0, x1), random.uniform(n0, n1)
            if g.contains(Point(x, n)) and libre(x, n, 11):
                puntos.append((x, n, random.uniform(1.3, 2.4), False))
    trozos = {}
    for x, n, s, podado in puntos:
        k = (zona(x, n), int(x // 120), int(n // 120))
        a, t = trozos.setdefault(k, (Malla(), Malla()))
        y = suelo_en(x, n)
        a.arbol(x, n, y, s, podado)
        TRONCOS.append(Point(x, n).buffer(0.2 * s))
        t.cono(x, n, y - 0.3, 0.2 * s, 0.2 * s, 2.6 * s, 4, BLANCO)
    PUNTOS_ARBOLES.extend(puntos)
    for (z, i, j), (a, t) in sorted(trozos.items()):
        guardar(a, tipo="arboles", zona=z, trozo=f"{i + 4}{j + 4}")
        guardar(t, tipo="troncos", zona=z, trozo=f"{i + 4}{j + 4}")
    return len(puntos)


def hacer_puente(p):
    cal, lados, arcos = Malla(), Malla(), Malla()
    n = 26
    B, M = p.borde, p.medio
    F = B + 0.35
    piedra = CANTERA if p.piedra else (0.68, 0.68, 0.66)
    oscura = CANTERA_OSC if p.piedra else (0.55, 0.55, 0.54)
    U = np.array([0, 1, 0])
    L = np.array([p.u[0], 0, -p.u[1]])
    D = np.array([p.d[0], 0, -p.d[1]])
    canto = 0.8 if p.piedra else 1.3

    def fin(s, l):
        q = p.a + p.d * (s + (0.4 if s > 1 else -0.4)) + p.u * l * (B - 0.5)
        return float(np.clip(altura_punto(*q) - p.alto(s), 0, 0.4))

    for i in range(n):
        # 3 cm de solape en los extremos: sin rendija con la calle.
        s0, s1 = p.largo * i / n - (0.03 if i == 0 else 0), p.largo * (i + 1) / n + (0.03 if i == n - 1 else 0)
        a, b = float(p.alto(s0)), float(p.alto(s1))
        cal.cuad(p.p(s0, -M, a), p.p(s0, M, a), p.p(s1, M, b), p.p(s1, -M, b), U, (1.25, 1.2, 1.15) if p.piedra else BLANCO)
        for l in (-1, 1):
            us = [M, M + BISEL, B, B, F, F]
            # La acera termina a la altura de lo que haya al otro lado (banqueta o asfalto).
            za, zb = fin(s0, l) if i == 0 else ALTO, fin(s1, l) if i == n - 1 else ALTO
            ys, yt = [0, za, za, ALTO + 1.0, ALTO + 1.0, -canto], [0, zb, zb, ALTO + 1.0, ALTO + 1.0, -canto]
            hs = [U, U, -L * l, U, L * l]
            for k in range(5):
                lados.cuad(p.p(s0, l * us[k], a + ys[k]), p.p(s1, l * us[k], b + yt[k]), p.p(s1, l * us[k + 1], b + yt[k + 1]), p.p(s0, l * us[k + 1], a + ys[k + 1]), hs[k], oscura if k == 3 else piedra)
        if not p.piedra:
            arcos.cuad(p.p(s0, -F, a - canto), p.p(s0, F, a - canto), p.p(s1, F, b - canto), p.p(s1, -F, b - canto), -U, oscura)
    for s, h in ((0, -D), (p.largo, D)):
        y = float(p.alto(s))
        for l in (-1, 1):
            lados.cuad(p.p(s, l * B, y - 1), p.p(s, l * F, y - 1), p.p(s, l * F, y + ALTO + 1), p.p(s, l * B, y + ALTO + 1), h, piedra)
    info = dict(nombre=p.nombre, largo=round(p.largo, 1), calzada=2 * M, banqueta=p.acera, total=round(2 * F, 2), cotas=[round(p.y0, 2), round(float(p.alto(p.largo / 2)), 2), round(p.y1, 2)], arcos=[])

    def pila(s0, s1, tope, tajamar):
        y = -1.9
        for l in (-1, 1):
            arcos.cuad(p.p(s0, l * F, y), p.p(s1, l * F, y), p.p(s1, l * F, tope(s1)), p.p(s0, l * F, tope(s0)), L * l, piedra)
            if tajamar:
                punta, alto = (s0 + s1) / 2, 2.4
                arcos.cuad(p.p(s0, l * F, y), p.p(punta, l * (F + 1.8), y), p.p(punta, l * (F + 1.8), alto), p.p(s0, l * F, alto), L * l - D, oscura)
                arcos.cuad(p.p(s1, l * F, y), p.p(punta, l * (F + 1.8), y), p.p(punta, l * (F + 1.8), alto), p.p(s1, l * F, alto), L * l + D, oscura)
                arcos.tri(p.p(s0, l * F, alto), p.p(s1, l * F, alto), p.p(punta, l * (F + 1.8), alto), U, oscura)
        for s, h in ((s0, -D), (s1, D)):
            arcos.cuad(p.p(s, -F, y), p.p(s, F, y), p.p(s, F, tope(s)), p.p(s, -F, tope(s)), h, piedra)

    if p.piedra:
        claro, grueso, estribo = 10.0, 2.2, 3.1
        s = 0.0
        bajo = lambda q: float(p.alto(q)) - 0.02
        pila(0, estribo, bajo, False)
        s = estribo
        for k in range(5):
            clave = float(p.alto(s + claro / 2)) - canto
            arranque = clave - 3.6
            for i in range(14):
                u0, u1 = -math.cos(math.pi * i / 14), -math.cos(math.pi * (i + 1) / 14)
                sa, sb = s + claro / 2 * (1 + u0), s + claro / 2 * (1 + u1)
                va, vb = math.sqrt(max(1 - u0 * u0, 0)), math.sqrt(max(1 - u1 * u1, 0))
                ya, yb = arranque + 3.6 * va, arranque + 3.6 * vb
                for l in (-1, 1):
                    arcos.cuad(p.p(sa, l * F, ya), p.p(sb, l * F, yb), p.p(sb, l * F, bajo(sb)), p.p(sa, l * F, bajo(sa)), L * l, piedra)
                    o = l * (F + 0.05)
                    arcos.cuad(p.p(sa, o, ya), p.p(sb, o, yb), p.p(sb + u1 * 0.5, o, yb + vb * 0.5), p.p(sa + u0 * 0.5, o, ya + va * 0.5), L * l, oscura)
                arcos.cuad(p.p(sa, -F, ya), p.p(sa, F, ya), p.p(sb, F, yb), p.p(sb, -F, yb), -U - D * u0 * 0.5, oscura)
            info["arcos"].append(dict(centro=round(s + claro / 2, 2), clave=round(clave, 2), arranque=round(arranque, 2)))
            s += claro
            if k < 4:
                pila(s, s + grueso, bajo, True)
                s += grueso
        pila(s, p.largo, bajo, False)
    else:
        for s in (0.6, p.largo * 0.3, p.largo * 0.5, p.largo * 0.7, p.largo - 0.6):
            pila(s - 0.6, s + 0.6, lambda q: float(p.alto(q)) - canto + 0.02, False)
    c = (p.a + p.b) / 2
    o = g3(*c, p.y0)
    for capa, m in (("Calzada", cal), ("Pretiles", lados), ("Arcos" if p.piedra else "Pilas", arcos)):
        guardar(m, tipo="puente", nombre=p.nombre, capa=capa, zona=2, origen=o)
    # Eje de cada pretil, para una colisión maciza por tramos.
    info["pretiles"] = [[p.p(p.largo * i / 13, l * (B + 0.19), float(p.alto(p.largo * i / 13)) + ALTO).round(3).tolist() for i in range(14)] for l in (-1, 1)]
    SALIDA["puentes"].append(info)


# ------------------------------------------------------------------ pintura y límites
CRUCES = {}
for l, m, b, _, v in VIAS:
    for i, q in enumerate(v["m"]):
        k = (round(q[0], 1), round(q[1], 1))
        CRUCES.setdefault(k, []).extend([v["id"]] * (1 if i in (0, len(v["m"]) - 1) else 2))
CRUCES = [Point(k) for k, v in CRUCES.items() if len(v) >= 3]


def hacer_pintura():
    capas = [Malla(), Malla(), Malla()]
    amarillo, blanco = (0.85, 0.68, 0.2), (0.88, 0.88, 0.85)
    nodos = unary_union(CRUCES)

    def barra(p, d, largo, ancho, color):
        n = np.array([-d[1], d[0]])
        e = [p - d * largo / 2 - n * ancho / 2, p + d * largo / 2 - n * ancho / 2, p + d * largo / 2 + n * ancho / 2, p - d * largo / 2 + n * ancho / 2]
        if not CALZADA.contains(Polygon(e)) or not JUEGO.buffer(20).contains(Point(p)):
            return
        y = [float(base(*q)[0]) + 0.025 for q in e]
        capas[zona(*p)].cuad(*[(q[0], h, -q[1]) for q, h in zip(e, y)], (0, 1, 0), color)
    for l, m, b, dos, v in VIAS:
        if v["id"] < 0 or l.length < 25:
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
        # Cebras en las bocacalles.
        if m < 3.1 or (m > 4 and "Cárdenas" in v["tags"].get("name", "")):
            continue
        for c in CRUCES:
            if l.distance(c) > 0.2:
                continue
            s0 = l.project(c)
            for lado in (-1, 1):
                s = s0 + lado * (9.0 if any("Cárdenas" in w["tags"].get("name", "") and x.distance(c) < 0.2 for x, *_, w in VIAS) else 7.2)
                if not 2 < s < l.length - 2:
                    continue
                p, q = l.interpolate(s), l.interpolate(s + 0.3)
                d = np.array([q.x - p.x, q.y - p.y])
                d /= np.hypot(*d)
                for o in np.arange(-m + 0.7, m - 0.5, 1.0):
                    barra(np.array([p.x, p.y]) + np.array([-d[1], d[0]]) * o, d, 2.2, 0.5, blanco)
    for z, m in enumerate(capas):
        guardar(m, tipo="pintura", zona=z)


def hacer_limites():
    q = np.asarray(JUEGO.exterior.coords)
    SALIDA["limites"] = [[round(float(a[0]), 2), round(float(-a[1]), 2), round(float(b[0]), 2), round(float(-b[1]), 2)] for a, b in zip(q[:-1], q[1:])]
    m = Malla()
    abierto = unary_union([CALZADA] + [l.buffer(w) for l, w, _ in PEATONAL])
    interior = JUEGO.buffer(-0.8).exterior
    for t in polis_linea(interior.intersection(abierto)):
        n = max(1, int(t.length // 2.1))
        for k in range(n):
            s = t.length * (k + 0.5) / n
            p, a, b = t.interpolate(s), t.interpolate(max(s - 0.4, 0)), t.interpolate(min(s + 0.4, t.length))
            m.caja((p.x, p.y, float(base(p.x, p.y)[0]) - 0.3), (1.95, 1.25, 0.5), math.atan2(b.y - a.y, b.x - a.x), (0.85, 0.3, 0.15) if k % 2 else (0.9, 0.9, 0.88))
    guardar(m, tipo="barreras")


def polis_linea(g):
    if g.geom_type == "LineString":
        return [g] if g.length > 0.01 else []
    return [p for q in getattr(g, "geoms", []) for p in polis_linea(q)]


# ------------------------------------------------------------------ redes
def altura_punto(x, n):
    for p in PUENTES_:
        if p.rect.buffer(0.1).contains(Point(x, n)):
            s = float(p.s_de(x, n))
            u = abs((x - p.a[0]) * p.u[0] + (n - p.a[1]) * p.u[1])
            return float(p.alto(s)) + (ALTO if u > p.medio + 0.2 else 0)
    return float(base(x, n)[0]) if CALZADA.buffer(0.1).contains(Point(x, n)) else suelo_en(x, n)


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

    def principal(self):
        vec = {i: [] for i in range(len(self.p))}
        for a, b in self.e:
            vec[a].append(b); vec[b].append(a)
        mejor, vistos = [], set()
        for i in vec:
            if i in vistos:
                continue
            pila, comp = [i], []
            vistos.add(i)
            while pila:
                j = pila.pop(); comp.append(j)
                for k in vec[j]:
                    if k not in vistos:
                        vistos.add(k); pila.append(k)
            if len(comp) > len(mejor):
                mejor = comp
        idx = {v: i for i, v in enumerate(sorted(mejor))}
        tira = len(self.p) - len(idx)
        return dict(puntos=[g3(*self.p[v], altura_punto(*self.p[v])) for v in sorted(mejor)], enlaces=[idx[a] for e in sorted(self.e) if e[0] in idx for a in e], descartados=tira)


def hacer_red_calles():
    r = Red()
    util = JUEGO.buffer(-4)
    lineas = [l for l, *_ in VIAS] + [l for l, _, v in PEATONAL if v["id"] not in (277216960, 735373569, 557114141)] + [LineString([P2.a, P2.b])]  # el Cabadas es peatonal
    # unary_union parte las líneas donde se cruzan: todo cruce a nivel queda conectado.
    for l in polis_linea(unary_union([shapely.set_precision(l, 0.01) for l in lineas])):
        q = list(l.coords)
        for a, b in zip(q[:-1], q[1:]):
            n = max(1, math.ceil(math.dist(a, b) / 12))
            ant = None
            for i in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                if not util.contains(Point(x, y)):
                    ant = None
                    continue
                k = r.nodo(x, y)
                if ant is not None:
                    r.une(ant, k)
                ant = k
    # Andador entre las jardineras de la Plaza Principal: no cabe un coche.
    r.e = {(a, b) for a, b in r.e if math.dist([(r.p[a][k] + r.p[b][k]) / 2 for k in (0, 1)], (-215.1, 14.8)) > 1.5}
    SALIDA["red_calles"] = r.principal()
    SALIDA["pasos_peatonales"] = [g3(*P1.a, P1.y0), g3(*P1.b, P1.y1)]  # solo los dibuja el minimapa


def hacer_red_banquetas():
    r = Red()
    solido = unary_union([*MANZANAS, ESPECIALES, ESCALINATA, FORO, *calles.estorbos_teatro(), *TRONCOS, *[Point(x, n).buffer(q) for x, n, q in ((-219.0, 23.1, 5.3), (-118.8, -43.9, 5.3), (-227.6, -71.8, 2.9), (34, 97.3, 4.4))]])
    gordo = solido.buffer(0.5)
    util = JUEGO.buffer(-2.5)
    pisable = SUELO.difference(gordo).difference(RIBERA).difference(TABLEROS.buffer(1.3)).intersection(util)
    for g in (gordo, CALZADA, pisable):
        shapely.prepare(g)
    anillos = []
    fuentes = [m for m in MANZANAS if m.intersects(util)] + [PARQUE.buffer(0.6), unary_union([SANTUARIO, ESCUELA, ESCALINATA]).buffer(2).buffer(-1.5)]
    for m in fuentes:
        c = m.buffer(0.78, join_style="mitre").exterior.simplify(0.3)
        ks, n = [], max(4, int(c.length // 8))
        pts = []
        q = list(c.coords)
        for a, b in zip(q[:-1], q[1:]):
            k = max(1, math.ceil(math.dist(a, b) / 9))
            pts += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
        ids = [r.nodo(*p) if pisable.buffer(0.05).contains(Point(p)) else None for p in pts]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            if a is not None and b is not None:
                t = LineString([r.p[a], r.p[b]]) if a != b else None
                if t is not None and not gordo.intersects(t) and CALZADA.intersection(t).length < 0.1:
                    r.une(a, b)
        anillos.append([i for i in dict.fromkeys(ids) if i is not None])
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
                if any(math.dist(h, (c.x, c.y)) < 28 for h in hechos) or gordo.intersects(t) or RIBERA.intersects(t):
                    continue
                asfalto = CALZADA.intersection(t).length
                if asfalto > 0.5 and min(c.distance(k) for k in cruces) > 17:
                    continue
                if t.difference(CALZADA).difference(BORDE).difference(pisable.buffer(0.1)).length > 0.2:
                    continue
                r.une(a, b)
                hechos.append((c.x, c.y))
    base_n = len(r.p)
    for p in PUENTES_:
        for l in (-1, 1):
            o = l * (p.borde - 0.5)
            ks = [r.nodo(*(p.a + p.d * s + p.u * o)) for s in (-1.3, *np.linspace(1.5, p.largo - 1.5, 9), p.largo + 1.3)]
            for a, b in zip(ks[:-1], ks[1:]):
                r.une(a, b)
            for k in (ks[0], ks[-1]):
                cerca = sorted((math.dist(r.p[k], r.p[i]), i) for i in range(base_n))[:6]
                for d, i in cerca:
                    if d < 20 and not (gordo.intersects(LineString([r.p[k], r.p[i]])) or TABLEROS.buffer(0.3).intersects(LineString([r.p[k], r.p[i]]))):
                        r.une(k, i)
                        break
    SALIDA["red_banquetas"] = r.principal()


def hacer_circuito():
    """Vuelta completa respetando los sentidos reales. (punto, carril a la eje_x del eje)."""
    # El Puente Cabadas y sus accesos son peatonales (OSM): se cruza por Padre Hidalgo, de ida y vuelta, y
    # el retorno en Santa Ana es por Cuatro Milpas.
    ruta = [(296, -60, 0), (237, 77, 0), (229, 93, 0), (219, 105, 0), (209, 112, 0), (189, 121, 0), (178, 125, 0), (153, 130, 0), (139, 129, 0), (125, 125, 0), (108, 115, 0), (65, 87, 0), (57, 83.5, 0), (44.4, 83, 0),
            (36, 83.6, 0), (20, 85.5, 0), (7, 90, 0), (-63, 122, 0), (-67, 132, 0), (-67, 141, 0), (-64.5, 149.5, 1.2), (-53, 160, 1.9), (-28, 185, 1.9), (31, 263, 1.9), (51, 292, 1.9), (65, 311, 0.6), (74.5, 327.5, 0), (61, 333.5, 0), (54.5, 308, 0), (51, 292, 1.9),
            (31, 263, 1.9), (-28, 185, 1.9), (-53, 160, 1.9), (-66, 148, 1.9), (-83, 131, 1.4), (-92, 122, 0),
            (4, 80, 0), (18, 75, 0), (44, 71, 0), (-19, 21, 0), (-58, -9, 0), (-100, -45, 0), (-103, -56, 0), (-56, -112, 0), (23, -214, 0), (32, -231, 0), (83, -194, 1.6), (146, -156, 1.6), (198, -120, 1.6), (236, -95, 1.6), (281, -67, 1.6)]
    q = np.array(ruta, float)
    p = q[:, :2]
    n = len(p)
    fuera = []
    for i in range(n):
        a, b = p[i] - p[i - 1], p[(i + 1) % n] - p[i]
        a, b = a / np.hypot(*a), b / np.hypot(*b)
        m = a + b
        m /= np.hypot(*m)
        fuera.append(p[i] + np.array([m[1], -m[0]]) * q[i, 2] / max(m @ a, 0.5))
    p = np.array(fuera)
    largo = [np.hypot(*(p[(i + 1) % n] - p[i])) for i in range(n)]
    sal = []
    for i in range(n):
        a, b = (p[i - 1] - p[i]) / largo[i - 1], (p[(i + 1) % n] - p[i]) / largo[i]
        giro = math.acos(np.clip(a @ b, -1, 1))
        r = 7.0
        t = min(r / math.tan(giro / 2), largo[i - 1] * 0.48, largo[i] * 0.48) if giro < 3.1 else 0
        if t < 0.2:
            sal.append(p[i]); continue
        r = t * math.tan(giro / 2)
        m = (a + b) / np.hypot(*(a + b))
        o = p[i] + m * r / math.sin(giro / 2)
        i0, i1 = p[i] + a * t - o, p[i] + b * t - o
        arco = math.pi - giro
        k = max(2, int(arco * r / 1.2))
        s = 1 if i0[0] * i1[1] - i0[1] * i1[0] > 0 else -1
        for j in range(k + 1):
            w = s * arco * j / k
            sal.append(o + np.array([i0[0] * math.cos(w) - i0[1] * math.sin(w), i0[0] * math.sin(w) + i0[1] * math.cos(w)]))
    lin = LineString([*sal, sal[0]])
    ok = unary_union([CALZADA.buffer(-1.0), TABLEROS, TABLEROS.buffer(3).intersection(CALZADA)])
    malos = [(round(x.x), round(x.y)) for x in (lin.interpolate(s) for s in np.arange(0, lin.length, 2)) if not ok.contains(x)]
    k = int(lin.length // 3)
    pts = [lin.interpolate(lin.length * i / k) for i in range(k)]
    # Altura: filtra los puntos del puente y la calle por igual para no marcar las uniones.
    SALIDA["circuito"] = [g3(x.x, x.y, altura_punto(x.x, x.y)) for x in pts]
    print("circuito", round(lin.length), "m; fuera de calzada:", malos, "; se cruza:", not lin.is_simple)


def hacer_puntos():
    e = lambda x, n, yaw=0.0, dy=0.0: dict(p=g3(x, n, altura_punto(x, n) + dy), yaw=round(yaw, 4))
    rumbo = lambda dx, dn: math.atan2(-dx, dn)  # giro en Y para que -Z mire a (dx, dn)
    SALIDA["puntos"] = dict(
        jugador=e(-108.5, -50.5, rumbo(-1, 0.5), 0.1), sedan=e(-91.7, -34.3, rumbo(-42, -36), 0.05),
        inicio=e(-141.0, -40.3), recogida=e(-233.0, 14.5), entrega=e(112.0, 243.0),
        policia1=e(-69, -93.5, rumbo(47, -56)), policia2=e(237, 77, rumbo(-8, 16)),
        salud=e(-165, -27.5, 0, 1.0), municion1=e(-95, 110, 0), dinero=e(-210, 35, 0), municion2=e(62, 262, 0))
    SALIDA["locales"] = [dict(nombre=l["nombre"], escena=l["escena"], p=g3(*l["centro"], l["y"] + ALTO), yaw=round(rumbo(*l["n"]), 5), frente=g3(*l["frente"], l["y"] + ALTO), zona=zona(*l["centro"])) for l in LOCALES]
    q = PORTAL_TIENDA
    frente = q.punto(S_TIENDA, -P_FONDO - LOCAL_MURO)
    SALIDA["locales"][0].update(p=g3(*(frente - q.fuera * LOCAL_FONDO / 2), ALTO_TIENDA), yaw=round(rumbo(*q.fuera), 5), frente=g3(*frente, ALTO_TIENDA))


# ------------------------------------------------------------------ plaza y santuario (para Blender)
def hacer_plaza():
    """datos/plaza.json: plantas de atrio, jardines y seto, y sitio del mobiliario. Lo lee tools/build_plaza_santuario_kit.py."""
    az = random.Random(1742)
    oc = np.array([-165.0, 2.0])
    yc = suelo_en(*oc)

    def anillo(g, paso=None):
        g = shapely.geometry.polygon.orient(g)
        if paso:
            g = g.segmentize(paso)
        return [[round(x - oc[0], 3), round(suelo_en(x, n) - yc, 3), round(-(n - oc[1]), 3)] for x, n in list(g.exterior.coords)[:-1]]
    sal = dict(origen=g3(*oc, yc))
    # El seto se abre en la punta oriente y frente a la escalinata del quiosco.
    punta = Polygon([(-146, -50), (-100, -50), (-100, -18), (-131, -18)])
    paso_ = LineString([(-214, 22), (-186, 4)]).buffer(2.6, cap_style="flat")
    cinta = PARQUE.buffer(-1.4).difference(PARQUE.buffer(-5.6)).difference(punta).difference(paso_)
    sal["seto"] = []
    for p in polis(cinta):
        if p.area > 8 and not p.interiors:
            sal["seto"].append(anillo(p.buffer(-0.5).buffer(0.5), 1.3))
    troncos = []
    eje = PARQUE.buffer(-3.5).exterior
    for s in np.arange(1.5, eje.length, 5.6):
        p = eje.interpolate(s)
        if cinta.buffer(-0.8).contains(p):
            troncos.append(p)
    sal["troncos"] = [[round(p.x - oc[0], 3), round(suelo_en(p.x, p.y) - yc, 3), round(-(p.y - oc[1]), 3)] for p in troncos]
    quiosco = Point(-177.3, 2.1)
    jardines = []
    for ident in (557114136, 557114137, 557114131, 557114132):
        g = poli(ident).buffer(-0.4).difference(ESPECIALES.buffer(0.8)).difference(PARQUE.difference(PARQUE.buffer(-7.4))).difference(paso_.buffer(0.6))
        jardines += [p for p in polis(g.buffer(-0.6).buffer(0.6, quad_segs=4).simplify(0.05)) if p.area > 12]
    sal["jardines"] = [anillo(p, 2.5) for p in jardines]

    # ---- mobiliario: [x, y, z, giro] globales
    camino = shapely.MultiLineString([[(p[0], -p[2]) for p in (SALIDA["red_banquetas"]["puntos"][a], SALIDA["red_banquetas"]["puntos"][b])] for a, b in zip(SALIDA["red_banquetas"]["enlaces"][::2], SALIDA["red_banquetas"]["enlaces"][1::2])])
    marcas = [Point(v["p"][0], -v["p"][2]) for v in SALIDA["puntos"].values()]
    ocupado = []
    muebles = {k: [] for k in ("banca", "farola", "palmera", "laurel", "arbol", "jardinera", "rosal")}

    def pon(tipo, x, n, mira=(0, 1), radio=0.5, y=None, libre=True):
        p = Point(x, n)
        if libre and (camino.distance(p) < radio + 0.45 or CALZADA.distance(p) < radio + 0.3 or any(p.distance(q) < radio + 1.4 for q in marcas) or any(p.distance(q) < radio + r for q, r in ocupado)):
            return False
        ocupado.append((p, radio))
        muebles[tipo].append([*g3(x, n, suelo_en(x, n) if y is None else y), round(math.atan2(-mira[0], mira[1]), 4)])
        return True
    ocupado += [(p, 0.25) for p in troncos]
    verde = unary_union(jardines)
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        d = np.array([math.cos(a), math.sin(a)])
        x, n = np.array([quiosco.x, quiosco.y]) + d * 13.4
        if verde.distance(Point(x, n)) < 2.6:
            pon("farola" if k % 6 == 2 else "banca", x, n, -d, 0.4 if k % 6 == 2 else 0.85)
    borde = PARQUE.buffer(-0.75).exterior
    for k, s in enumerate(np.arange(4, borde.length, 4.6)):
        p, q = borde.interpolate(s), borde.interpolate((s + 0.2) % borde.length)
        t = np.array([q.x - p.x, q.y - p.y]) / max(p.distance(q), 1e-6)
        f = np.array([t[1], -t[0]])
        if PARQUE.contains(Point(p.x + f[0] * 2, p.y + f[1] * 2)):
            f = -f
        if cinta.distance(p) > 1.2:
            continue
        if k % 4 == 1:
            pon("farola", p.x, p.y, f, 0.3)
        elif k % 2 == 0:
            pon("banca", p.x, p.y, f, 0.85)
    # Atrio: laureles en jardinera, bancas entre ellos y farolas junto a la escalinata.
    for k in range(4):
        x, n = AT_E - AT_D * (2.6 + 4.1 * k) - AT_N * 2.2
        pon("jardinera", x, n, AT_N, 1.0, Y_ATRIO, False)
        muebles["laurel"].append([*g3(x, n, Y_ATRIO + 0.5), round(az.uniform(0, 6.28), 3), 1.0])
        if k < 3:
            bx, bn = np.array([x, n]) - AT_D * 2.05
            pon("banca", bx, bn, AT_N, 0.8, Y_ATRIO, False)
    for u in (4.83, 25.0, 33.0):  # entre barandal y barandal de la escalinata
        x, n = AT_O + AT_D * u + AT_N * 1.2
        pon("farola", x, n, AT_N, 0.3, Y_ATRIO, False)
    # Jardineras sueltas alrededor de las fuentes.
    for cx, cn, r in ((-219.0, 23.1, 8.2), (-118.8, -43.9, 7.4)):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            x, n = cx + r * math.cos(a), cn + r * math.sin(a)
            if k % 2 == 0 and pon("jardinera", x, n, (math.cos(a), math.sin(a)), 1.1):
                muebles["laurel"].append([*g3(x, n, suelo_en(x, n) + 0.5), round(az.uniform(0, 6.28), 3), 0.85])
    for g in jardines:
        dentro = g.buffer(-2.0)
        puestos = []
        for tipo, cuantos, sep in (("palmera", 2, 9.0), ("arbol", 2, 5.5), ("rosal", int(g.area / 16), 1.7)):
            x0, n0, x1, n1 = g.bounds
            for _ in range(cuantos * 40):
                if cuantos <= 0:
                    break
                p = Point(az.uniform(x0, x1), az.uniform(n0, n1))
                if (dentro if tipo != "rosal" else g.buffer(-0.9)).contains(p) and all(p.distance(q) > max(sep, o) * (1 if t == tipo else 0.45) for q, o, t in puestos):
                    puestos.append((p, sep, tipo))
                    muebles[tipo].append([*g3(p.x, p.y, suelo_en(p.x, p.y) + 0.3), round(az.uniform(0, 6.28), 3), round(az.uniform(0.85, 1.15), 2)])
                    cuantos -= 1
    # Farolas de la terraza de la escuela; y el claro del monumento y de los laureles en cubo.
    for x, n in calles.FAROLAS_TEATRO:
        pon("farola", x, n, AT_N, 0.3, Y_ATRIO, False)
    for tipo in ("palmera", "arbol", "rosal"):
        muebles[tipo] = [q for q in muebles[tipo] if not any(g.distance(Point(q[0], -q[2])) < (0.5 if tipo == "rosal" else 1.4) for g in calles.claros_jardin())]
    sal["muebles"] = muebles
    d = np.array([-214 + 186, 22 - 4], float)
    sal["quiosco"] = [*g3(quiosco.x, quiosco.y, suelo_en(quiosco.x, quiosco.y)), round(math.atan2(-d[0], d[1]), 4)]
    sal["fuentes"] = [["fuente_garza", *g3(x, n, suelo_en(x, n)), e] for x, n, e in ((-219.0, 23.1, 1.0), (-227.6, -71.8, 0.5), (34.0, 97.3, 0.82))]
    sal["fuentes"].append(["fuente_bicentenario", *g3(-118.8, -43.9, suelo_en(-118.8, -43.9)), 1.0])

    # ---- santuario: x = hacia la izquierda de quien lo mira de frente, z = hacia dentro, y = 0 en el atrio
    of = (np.array([-239.2, 2.2]) + np.array([-220.4, -7.3])) / 2
    loc = lambda p: [round(float((np.array(p) - of) @ AT_D), 3), round(float(-(np.array(p) - of) @ AT_N), 3)]
    plano = lambda g: [loc(p) for p in list(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]]
    medio = LineString([of - AT_D * 10.45 - AT_N * -50, of - AT_D * 10.45 - AT_N * 150])
    partes = sorted([p for p in polis(shapely.ops.split(SANTUARIO, medio)) if p.area > 5], key=lambda g: -g.area)
    escalones = []
    g = Polygon()
    for k in range(N_PELDANOS + 1):
        previo, g = g, escalon(k)
        if k:
            # La plaza sube a lo largo de la escalinata: el peldaño termina donde ya apenas asoma del piso.
            asoma = peldano_libre(g.difference(escalon(k - 1)), Y_ATRIO - PELDANO * k - 0.07)
            g = max(polis(previo.union(asoma.buffer(0.004, join_style="mitre")).buffer(0.004, join_style="mitre").buffer(-0.004, join_style="mitre").simplify(0.006)), key=lambda q: q.area)
        nuevo = g if k == 0 else g.difference(previo)
        tris = [[loc(p) for p in t] for q in polis(nuevo) if q.area > 0.02 for t in triangulos(q)]
        escalones.append(dict(y=round(-PELDANO * k, 3), anillo=plano(g), tris=tris))
    alto = lambda p: -PELDANO / HUELLA * min(ATRIO.distance(Point(p)), HUELLA * N_PELDANOS)
    rampa = []
    for k in range(1, N_PELDANOS + 1):
        for q in polis(escalon(k).difference(escalon(k - 1))):
            if q.area > 0.05:
                rampa += [[[loc(p)[0], round(alto(p), 3), loc(p)[1]] for p in t] for t in triangulos(q)]
    pasamanos = []
    for x in (-7.5, -3.9, 1.5, 12.0, 20.5):
        piso = lambda z: suelo_en(*(of + AT_D * x - AT_N * z)) - Y_ATRIO
        pisada = lambda z: max(piso(z), -PELDANO * math.ceil(min(max(-z - 1.8, 0), HUELLA * N_PELDANOS) / HUELLA - 1e-6))
        fin = next((z for z in np.arange(-1.9, -6, -0.02) if pisada(z) <= piso(z) + 0.005), -5.5) - 0.12
        medio_ = -1.8 - HUELLA * (round((-fin - 1.8) / HUELLA / 2) + 0.5)
        pasamanos.append(dict(x=x, postes=[[-1.55, 0.0], [round(medio_, 3), round(pisada(medio_), 3)], [round(float(fin), 3), round(piso(fin), 3)]]))
    sal["santuario"] = dict(borde=plano(escalon(N_PELDANOS)), pasamanos=pasamanos, p=g3(*of, Y_ATRIO), yaw=round(math.atan2(-AT_N[0], AT_N[1]), 5), partes=[plano(p) for p in partes], escalones=escalones, rampa=rampa,
                            domo=loc((-238.0, -40.0)), suelo=[round(float(terreno(*np.asarray(SANTUARIO.exterior.coords).T).min()) - Y_ATRIO, 2), round(float(terreno(*np.asarray(SANTUARIO.exterior.coords).T).max()) - Y_ATRIO, 2)])
    # ---- arbolado de las calles del Centro: mismas posiciones y tamaños
    sal["arbolado"] = [[*g3(x, n, suelo_en(x, n)), round(az.uniform(0, 6.28), 3), round(s, 3), int(podado)] for x, n, s, podado in PUNTOS_ARBOLES if zona(x, n) == 0]
    json.dump(sal, open(AQUI + "plaza.json", "w"))
    print("plaza:", {k: len(v) for k, v in muebles.items()}, "setos", [len(a) for a in sal["seto"]], "jardines", len(jardines), "partes", [len(p) for p in sal["santuario"]["partes"]], "árboles", len(sal["arbolado"]))


if __name__ == "__main__":
    hacer_suelo()
    hacer_manzanas()
    hacer_centro()
    print("árboles", hacer_arboles())
    for p in PUENTES_:
        hacer_puente(p)
    hacer_pintura()
    hacer_limites()
    hacer_red_calles()
    hacer_red_banquetas()
    hacer_circuito()
    hacer_puntos()
    hacer_plaza()
    calles.hacer_calles(sys.modules["__main__"])
    calles.hacer_explanada(sys.modules["__main__"])
    calles.hacer_teatro(sys.modules["__main__"])
    calles.hacer_fachadas(sys.modules["__main__"])
    SALIDA["portales"] = [p.piezas() for p in PORTALES]
    SALIDA["poligono"] = [[round(x, 1), round(-n, 1)] for x, n in POLIGONO.exterior.coords]
    open(AQUI + "mapa.bin", "wb").write(b"".join(_bin))
    json.dump(SALIDA, open(AQUI + "mapa.json", "w"))
    t = {}
    for m in SALIDA["mallas"]:
        t[m["tipo"], m.get("capa")] = t.get((m["tipo"], m.get("capa")), 0) + m["vertices"] // 3
    print("triángulos", t, "total", _n // 3)
    print("manzanas", len(SALIDA["manzanas"]), "predios", sum(m["predios"] for m in SALIDA["manzanas"]), "con huella real", sum(m["reales"] for m in SALIDA["manzanas"]))
    for k in ("red_calles", "red_banquetas"):
        print(k, len(SALIDA[k]["puntos"]), "descartados", SALIDA[k]["descartados"])
    print(SALIDA["puentes"], SALIDA["locales"], sep="\n")
