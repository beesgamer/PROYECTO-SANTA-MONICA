"""Trazado: calles reales (OpenStreetMap) con su ancho, zonas peatonales, puentes y manzanas."""
from terreno import *

# media calzada, banqueta (m). Medidos entre fachadas con las huellas de edificios.
ANCHOS = {"primary": (4.2, 2.4), "primary_link": (3.0, 1.5), "tertiary": (3.6, 1.7), "residential": (3.2, 1.5), "service": (2.8, 1.2)}
BISEL = 0.45
ALTO = 0.14

EXTRA = {  # tramos que OSM marca peatonales y aquí admiten coches
    460627732: (2.8, 1.6), 725688209: (2.8, 1.6), 460627735: (3.0, 1.6)}
CERRADAS = {557114143, 726572592}
PUENTES = {460627734, 201014235}


def extremos():
    """(nombre, inicio, fin, media calzada, banqueta) de cada puente."""
    a, b = np.array([38.0, 136.0]), np.array([53.4, 247.0])
    d = (b - a) / np.hypot(*(b - a))
    fin = b - d * 5.2
    cav = ("PuenteCavadas", fin - d * 65.0, fin, 2.8, 1.3)
    a, b = np.array([-28.0, 185.0]), np.array([31.0, 263.0])
    d = (b - a) / np.hypot(*(b - a))
    fin = a + d * 79.0
    return [cav, ("PuentePadreHidalgo", a, fin, 4.2, 1.3)]


CAV, PADRE = extremos()


def tablero(p):
    """Rectángulo del puente, con pretiles."""
    return LineString([p[1], p[2]]).buffer(p[3] + p[4] + 0.35, cap_style="flat")


TABLEROS = unary_union([tablero(CAV), tablero(PADRE)])

JUEGO = unary_union([
    POLIGONO.buffer(18, join_style="mitre"),
    Polygon([(-232, 262), (-210, 319), (-160, 299), (-98, 373), (-60, 373), (48, 322), (62, 345), (90, 330), (72, 296), (64, 256), (140, 251), (195, 243), (222, 236), (252, 223), (282, 205), (306, 189), (335, 156), (355, 122), (373, 72), (396, 23), (403, -30), (350, -60), (250, 120), (60, 190)]),
]).buffer(0)
JUEGO = Polygon(JUEGO.buffer(2, join_style="mitre").exterior).simplify(1.5)
VISTA = JUEGO.buffer(48, join_style="mitre")

VIAS, PEATONAL = [], []
for via in OSM:
    t = via["tags"]
    tipo = t.get("highway")
    if tipo is None or len(via["m"]) < 2:
        continue
    linea = LineString(via["m"])
    if via["id"] in CERRADAS or via["id"] in PUENTES or not linea.intersects(VISTA):
        continue
    if via["id"] in EXTRA:
        VIAS.append((linea, *EXTRA[via["id"]], False, via))
    elif tipo in ("pedestrian", "living_street"):
        PEATONAL.append((linea, 4.0 if tipo == "pedestrian" else 3.0, via))
    elif tipo in ANCHOS:
        dos = t.get("oneway") != "yes" and tipo != "service"
        VIAS.append((linea, *ANCHOS[tipo], dos, via))


def _tramo(puntos, medio, banqueta, ident, dos=False):
    VIAS.append((LineString(puntos), medio, banqueta, dos, {"id": ident, "tags": {"highway": "residential", "name": "enlace"}, "m": [tuple(p) for p in puntos]}))


_tramo([(38, 136), tuple(CAV[1])], 2.8, 1.6, -1)
_tramo([tuple(CAV[2]), (53.4, 247.0)], 2.8, 1.6, -2)
_tramo([(53, 247), (54, 256)], 3.0, 1.6, -5)
_tramo([tuple(PADRE[2]), (31, 263)], 4.2, 1.6, -3, True)
_tramo([(65, 311), (55, 309)], 4.0, 1.6, -4)

# Plaza principal y atrio: espacio abierto real entre el Santuario, la Presidencia y los portales.
ABIERTO = Polygon([(-287, 47), (-278.7, 51.2), (-222.7, 28.6), (-197.2, 52.9), (-190, 50), (-104, -48), (-106, -62), (-196, -16), (-203, -12), (-220.4, -7.3), (-239.2, 2.2), (-243, -2), (-262, 12), (-270, -20), (-288, -20)])


def poli(ident):
    return Polygon(POR_ID[ident]["m"]).buffer(0)


SANTUARIO, PRESIDENCIA, TEATRO, ESCUELA = poli(277215024), poli(557114128), poli(557114122), poli(557114119)
PARQUE, PLAZOLETA = poli(1275079543), poli(460627733)


def redondo(g, r):
    return g.buffer(r, quad_segs=4).buffer(-r, quad_segs=4)


def polis(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [p for p in getattr(g, "geoms", []) for p in polis(p)]


_cruda = unary_union([l.buffer(m, quad_segs=5) for l, m, _, _, _ in VIAS])
_blvd = [(l, m) for l, m, _, _, v in VIAS if "Cárdenas" in v["tags"].get("name", "")]
CAMELLON = unary_union([l for l, _ in _blvd]).buffer(12, quad_segs=3).buffer(-12, quad_segs=3).difference(_cruda.buffer(0.2)).buffer(-0.7).buffer(0.7, quad_segs=3)
CAMELLON = unary_union([p for p in polis(CAMELLON) if p.area > 14])
CALZADA = redondo(_cruda, 3.0).difference(CAMELLON).difference(PLAZOLETA.buffer(-5.2)).difference(TABLEROS)
CAMELLON = CAMELLON.intersection(VISTA)
CALZADA = unary_union([p for p in polis(CALZADA.buffer(-0.3).buffer(0.3, quad_segs=3)) if p.area > 40]).intersection(VISTA).simplify(0.05).difference(TABLEROS)

_fachada = unary_union([l.buffer(m + b, quad_segs=3, join_style="mitre", mitre_limit=2) for l, m, b, _, _ in VIAS] + [l.buffer(m, cap_style="square", join_style="mitre", mitre_limit=2) for l, m, _ in PEATONAL] + [ABIERTO, PLAZOLETA, CALZADA.buffer(1.2), TABLEROS.buffer(1.0)])
_fachada = unary_union([_fachada, _fachada.buffer(5).buffer(-5)])  # rellena rendijas
RIBERA = RIO.buffer(16)
_resto = VISTA.difference(_fachada).difference(RIBERA).buffer(-1.0).buffer(1.0, join_style="mitre", mitre_limit=2)
MANZANAS = [p.simplify(0.25) for p in polis(_resto) if p.area > 70]

if __name__ == "__main__":
    print("juego", round(JUEGO.area), "vista", round(VISTA.area), "calzada", round(CALZADA.area), "manzanas", len(MANZANAS), "camellón", len(polis(CAMELLON)))
    for p in (CAV, PADRE):
        print(p[0], p[1].round(1), p[2].round(1), "largo", round(float(np.hypot(*(p[2] - p[1]))), 1), "cotas", cota(*p[1]).round(1), cota(*p[2]).round(1))
    from PIL import ImageDraw
    e = 2.6
    im = Image.new("RGB", (int(820 * e), int(800 * e)), "white")
    d = ImageDraw.Draw(im)
    f = lambda q: ((q[0] + 360) * e, (430 - q[1]) * e)

    def pinta(g, c, borde=None):
        for p in polis(g):
            d.polygon([f(q) for q in p.exterior.coords], fill=c, outline=borde)
            for h in p.interiors:
                d.polygon([f(q) for q in h.coords], fill="white")
    pinta(VISTA, "#ece7db"); pinta(RIBERA, "#cfe0b0"); pinta(RIO, "#8cc6e0")
    im2 = im
    for p in polis(CALZADA):
        d.polygon([f(q) for q in p.exterior.coords], fill="#777")
        for h in p.interiors:
            d.polygon([f(q) for q in h.coords], fill="#ece7db")
    pinta(ABIERTO, "#f3d9a8"); pinta(PARQUE, "#9c6"); pinta(CAMELLON, "#6b4"); pinta(TABLEROS, "#b86")
    for i, m in enumerate(MANZANAS):
        pinta(m, "#d8a98c", "black"); d.text(f(m.representative_point().coords[0]), str(i), fill="black")
    for b in EDIFICIOS:
        if b.intersects(VISTA): d.line([f(q) for q in b.exterior.coords], fill="#844")
    pinta(SANTUARIO, "#c55"); pinta(PRESIDENCIA, "#c85"); pinta(ESCUELA, "#aa5"); d.line([f(q) for q in JUEGO.exterior.coords], fill="red", width=3); d.line([f(q) for q in POLIGONO.exterior.coords], fill="orange", width=3)
    im.save(os.environ.get("SALIDA", "/tmp") + "/red.png")
