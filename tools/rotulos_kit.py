"""Rótulos de las calles: letras pintadas sobre el muro, anuncios con bastidor y placas de calle.

Lo usa calles_kit.py; los build_calle_<nombre>.py siguen llamando a letras(), cartel() y lamina().

Cómo funciona
  letras() no dibuja: apunta el texto. Al cerrar la malla, rotular() busca la superficie que hay debajo
  y proyecta el texto sobre ella con las mismas UV, así que hereda su relieve, grano y rugosidad. De paso:
    - si el texto se encima con otro, se sale de su superficie o queda tapado, lo mueve o lo encoge;
    - si no contrasta con el fondo, aclara u oscurece la tinta.
  "ROTULO ..." en la salida = texto que no cabe limpio en ningún sitio cercano: revisarlo a mano.

Datos por vértice que lee assets/materials/streets/calles_muros.gdshader (no cambiar uno sin el otro)
  COLOR.a  1 = muro y lo demás, 0.75 = cara de anuncio, 0.5 = texto de anuncio, 0.25 = pintado en el muro
  UV2      muro: ((altura sobre la banqueta + 2) / 18, distancia al remate / 18); anuncio: posición 0..1 en
           la cara; texto: color del fondo empaquetado (se ve donde la pintura está gastada)
"""
import math
import os
import re
import sys
import zlib

import bpy
import numpy as np

MURO_, PANEL, IMPRESO, PINTADO = 1.0, 0.75, 0.5, 0.25
CREMA_R, TINTA_R = (0.9, 0.86, 0.76), (0.035, 0.035, 0.04)
ESMALTE, COBALTO = (0.86, 0.85, 0.78), (0.03, 0.08, 0.3)
LAMINA_C, BASTIDOR = (0.5, 0.51, 0.52), (0.36, 0.37, 0.38)
# Pinturas de esmalte que usa un rotulista; los colores digitales se acercan a la más parecida.
PINTURAS = [(0.42, 0.045, 0.03), (0.04, 0.1, 0.32), (0.04, 0.2, 0.09), (0.04, 0.04, 0.045), (0.6, 0.36, 0.05), (0.22, 0.03, 0.05), (0.86, 0.82, 0.72), (0.03, 0.22, 0.27), (0.55, 0.2, 0.04)]
MANUALES = ["Arial Rounded Bold.ttf", "DIN Condensed Bold.ttf", "Impact.ttf", "Arial Narrow Bold.ttf", "Futura.ttc"]
IMPRESAS = ["Arial Narrow Bold.ttf", "DIN Alternate Bold.ttf", "Futura.ttc", "GillSans.ttc", "Arial Bold.ttf", "Arial Rounded Bold.ttf"]
CALLE_RE = re.compile(r"^(CALLE |AV\. |PRIV\. |PROL\. |ANDADOR )?(N\. BRAVO|A\. MELGAR|ABASOLO|BENITO JUÁREZ|HIDALGO|MELCHOR OCAMPO|CUAUHTÉMOC|EJE CAVADAS|ESCOBEDO|PADRE HIDALGO|PEDRO CHAVOLLA|MARIANO SILVA|R\. PALACIO|RIVA PALACIO|ZARAGOZA|MORELOS)$")
# Color medio de cada región del atlas: lo que multiplica a la tinta.
MEDIA = {"estuco": 0.86, "cortina": 0.7, "tablas": 0.72, "lona": 0.82, "liso": 0.85, "aluminio": 0.6}
COMO_ESTUCO = ("concreto", "aplanado", "cantera")

ACTUAL = ""  # edificio que se está dibujando: fija la tipografía de todos sus textos


def kit():
    return sys.modules["calles_kit"]


def azar(*claves):
    return zlib.crc32("|".join(map(str, claves)).encode())


def luz(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contraste(a, b):
    a, b = sorted((luz(a), luz(b)))
    return (b + 0.05) / (a + 0.05)


def legible(tinta, fondo, minimo):
    """La misma tinta, más clara o más oscura hasta que se lee sobre el fondo."""
    tinta, fondo = np.clip(np.array(tinta, float), 0, 1), np.clip(np.array(fondo, float), 0, 1)
    if contraste(tinta, fondo) >= minimo:
        return tuple(tinta)
    destino = np.array(CREMA_R if luz(fondo) < 0.3 else TINTA_R)
    for k in np.linspace(0.1, 1, 10):
        c = tinta * (1 - k) + destino * k
        if contraste(c, fondo) >= minimo:
            break
    return tuple(c)


def esmalte(c):
    """Acerca un color a la pintura de rotulista más parecida."""
    c = np.array(c, float)
    p = min(PINTURAS, key=lambda q: float(((np.sqrt(np.array(q)) - np.sqrt(np.clip(c, 0, 1))) ** 2).sum()))
    return tuple(c * 0.4 + np.array(p) * 0.6)


# ------------------------------------------------------------------ tipografía
_glifos = {}


def ruta(fuente):
    return fuente if fuente.startswith("/") else kit().FUENTES + fuente


def falta(c, fuente):
    """¿La fuente no trae ese signo? Blender dibujaría un rectángulo (pasaba con "·")."""
    if ord(c) < 128 or c == "\ue000":
        return False
    v, nada = trazar(c, fuente)[0], trazar("\ue000", fuente)[0]
    return not len(v) or (v.shape == nada.shape and np.allclose(v, nada, atol=1e-3)) or (c == "·" and np.ptp(v, 0).max() > 0.3)


def texto_2d(texto, fuente, inclina=0.0, fino=True):
    """(vértices centrados, triángulos) del texto con tamaño de letra 1."""
    if any(not (c.isalnum() or c.isspace()) and falta(c, fuente) for c in set(texto)):
        texto = "".join("-" if not (c.isalnum() or c.isspace()) and falta(c, fuente) else c for c in texto)
    return trazar(texto, fuente, inclina, fino)


def trazar(texto, fuente, inclina=0.0, fino=True):
    clave = (texto, fuente, inclina, fino)
    if clave in _glifos:
        return _glifos[clave]
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.resolution_u = texto, "CENTER", "CENTER", 1.0, 3 if fino else 1
    cu.shear = inclina
    if os.path.exists(ruta(fuente)):
        cu.font = bpy.data.fonts.load(ruta(fuente), check_existing=True)
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.calc_loop_triangles()
    v = np.array([q.co[:2] for q in me.vertices], float).reshape(-1, 2)
    t = [tuple(q.vertices) for q in me.loop_triangles]
    if len(v):
        v -= (v.max(0) + v.min(0)) / 2
    bpy.data.objects.remove(ob, do_unlink=True)
    _glifos[clave] = v, t
    return v, t


def medida(texto, fuente, alto, ancho=None, inclina=0.0):
    """(sx, sy, ancho, alto) reales. `ancho` es el hueco disponible: la letra solo se estira de 0.86 a 1.12."""
    v, _ = texto_2d(texto, fuente, inclina, True)
    if not len(v):
        return 0, 0, 0, 0
    w, h = np.ptp(v, 0)
    s = alto * 1.35
    if h * s > alto * 1.45:  # tipografías altas (condensadas): mismo alto visual que las demás
        s = alto * 1.45 / h
    sx = s
    if ancho:
        k = ancho / (w * s)
        x = min(max(k, 0.86), 1.12)
        e = min(k / x, 1.18)
        sx, s = s * x * e, s * e
    return sx, s, w * sx, h * s


def elegir(fuente, pintado):
    """Cambia la Arial de siempre por la tipografía del rotulista o de la imprenta de cada negocio."""
    if fuente == "Brush Script.ttf":
        return "SignPainter.ttc" if pintado or azar(ACTUAL, "mano") % 2 else fuente
    if fuente not in ("Arial Bold.ttf", "Arial Black.ttf", "Arial.ttf"):
        return fuente
    lista = MANUALES if pintado else IMPRESAS
    return lista[azar(ACTUAL, fuente, pintado) % len(lista)]


def letras(m, f, texto, u, y, alto, d, color, fuente="Arial Bold.ttf", ancho=None, inclina=0.0, siempre=False):
    """Apunta un texto centrado en (u, y); se dibuja en rotular()."""
    C = kit()
    if not str(texto).strip() or not hasattr(m, "textos"):
        return
    if CALLE_RE.match(texto) and alto < 0.3:
        w = max(0.72, min(1.15, 0.34 + 0.075 * len(texto)))
        placa(m, f, u - w / 2, u + w / 2, y - 0.17, y + 0.17, texto, max(0.0, d - 0.005))
        return
    if C.lejos() and alto < 0.4 and not siempre:
        return
    m.textos.append(dict(f=f, t=texto, u=u, y=y, alto=alto, d=d, color=color, fuente=fuente, ancho=ancho, inclina=inclina))


# ------------------------------------------------------------------ anuncios y placas
def cara_panel(m, f, u0, u1, y0, y1, d, color, reg="liso"):
    """Cara de un anuncio: el shader ensucia los bordes y la decolora con su UV2."""
    antes = m.tipo, m.medida
    m.tipo = PANEL
    a, t = f(u0, 0, 0), np.array(f(u1, 0, 0)) - np.array(f(u0, 0, 0))
    m.medida = lambda p: (float((np.array(p) - a) @ t / (t @ t)), (p[1] - y0) / (y1 - y0))
    m.cara([f(u0, y0, d), f(u1, y0, d), f(u1, y1, d), f(u0, y1, d)], f.dir(0, 0, 1), reg, color, [(0, 0), (1, 0), (1, 1), (0, 1)] if (u1 - u0) < 3 * (y1 - y0) else [(0, 0.1), (1, 0.1), (1, 0.6), (0, 0.6)])
    m.tipo, m.medida = antes


def marco(m, f, u0, u1, y0, y1, d, g, sale, color, reg="aluminio"):
    """Bastidor biselado alrededor de una cara."""
    C = kit()
    b = min(g * 0.4, 0.015)
    for a0, a1, b0, b1, eje in ((u0, u1, y0, y0 + g, 0), (u0, u1, y1 - g, y1, 0), (u0, u0 + g, y0 + g, y1 - g, 1), (u1 - g, u1, y0 + g, y1 - g, 1)):
        C.caja(m, f, a0, a1, b0, b1, d - 0.01, d + sale, reg, color, "uUyYD")
    # Bisel: filo claro que separa el marco de la cara.
    claro = [1.35 * k for k in color]
    for p, q, r, s, h in (((u0 + g, y0 + g), (u1 - g, y0 + g), (u1 - g - b, y0 + g + b), (u0 + g + b, y0 + g + b), (0, 1)), ((u0 + g, y1 - g), (u1 - g, y1 - g), (u1 - g - b, y1 - g - b), (u0 + g + b, y1 - g - b), (0, -1)),
                          ((u0 + g, y0 + g), (u0 + g, y1 - g), (u0 + g + b, y1 - g - b), (u0 + g + b, y0 + g + b), (1, 0)), ((u1 - g, y0 + g), (u1 - g, y1 - g), (u1 - g - b, y1 - g - b), (u1 - g - b, y0 + g + b), (-1, 0))):
        m.cara([f(*p, d + sale), f(*q, d + sale), f(*r, d + 0.002), f(*s, d + 0.002)], f.dir(h[0], h[1], 1), reg, claro)


def tornillo(m, f, u, y, d, r=0.009, color=(0.75, 0.74, 0.7)):
    C = kit()
    n = 6
    c = [(u + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    m.cara([f(*q, d + 0.004) for q in c], f.dir(0, 0, 1), "aluminio", color)
    for a, b in zip(c, c[1:] + c[:1]):
        m.cara([f(*a, d), f(*b, d), f(*b, d + 0.004), f(*a, d + 0.004)], f.dir((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - y, 0), "hierro", C.BLANCO)


def placa(m, f, u0, u1, y0, y1, texto, d=0.0):
    """Nomenclatura de calle: lámina esmaltada con filete cobalto, esquinas de talavera y cuatro tornillos."""
    C = kit()
    d += 0.014
    C.caja(m, f, u0, u1, y0, y1, 0, d, "aluminio", LAMINA_C, "uUyY")
    cara_panel(m, f, u0, u1, y0, y1, d, ESMALTE)
    if C.lejos():
        return
    g, w = 0.022, 0.011
    a, b, c, e = u0 + g, u1 - g, y0 + g, y1 - g
    for q in ((a, b, c, c + w), (a, b, e - w, e), (a, a + w, c + w, e - w), (b - w, b, c + w, e - w)):
        C.caja(m, f, *q, d + 0.001, d + 0.0015, "liso", COBALTO, "D")
    for x, i in ((a, 1), (b, -1)):  # rombo de talavera en cada esquina
        for y, j in ((c, 1), (e, -1)):
            p, q, r = x + i * 0.034, y + j * 0.034, 0.014
            m.cara([f(p - r, q, d + 0.0015), f(p, q - r, d + 0.0015), f(p + r, q, d + 0.0015), f(p, q + r, d + 0.0015)], f.dir(0, 0, 1), "liso", (0.5, 0.2, 0.03))
            tornillo(m, f, x - i * 0.01, y - j * 0.01, d, 0.0075)
    h = y1 - y0
    anota = lambda t, y, alto, ancho, fuente, color: m.textos.append(dict(f=f, t=t, u=(u0 + u1) / 2, y=y, alto=alto, d=d + 0.002, color=color, fuente=fuente, ancho=ancho, inclina=0.0, fijo=True))
    anota(texto, y0 + h * 0.57, h * 0.27, (u1 - u0) * 0.76, "DIN Condensed Bold.ttf", COBALTO)
    anota("LA PIEDAD, MICH.", y0 + h * 0.25, h * 0.085, None, "Arial Narrow Bold.ttf", COBALTO)


def delante(m, f, u0, u1, y0, y1, d):
    """Separación con la que el anuncio libra las molduras que ya hay detrás (dinteles, guardapolvos)."""
    if not isinstance(f, kit().Frente) or not m.f:
        return d
    V = np.array(m.v, float)
    q = np.stack([-V[:, 0], V[:, 2]], -1) - f.a
    u, n, y = q @ f.t, q @ f.n, V[:, 1]
    # Los vértices de una moldura larga caen fuera del anuncio: se mira la caja de cada cara.
    ini = np.array([c[0] for c in m.f])
    caja = lambda w: (np.minimum.reduceat(w, ini), np.maximum.reduceat(w, ini))
    (a, b), (s, t), (k, e) = caja(u), caja(y), caja(n)
    toca = (b > u0 + 0.02) & (a < u1 - 0.02) & (t > y0 + 0.01) & (s < y1 - 0.01) & (e > d - 0.005) & (e < d + 0.25)
    return max(d, float(e[toca].max()) + 0.025) if toca.any() else d


def acomodar(textos, W, H, mx, my):
    """Encoge y separa los renglones de un anuncio hasta que caben con margen. textos: dicts con u, y, t, fuente, alto, ancho."""
    filas = []
    for q in textos:
        _, _, w, h = medida(q["t"], q["fuente"], q["alto"], q["ancho"])
        if w:
            filas.append([q, w, h])
    k = min([1.0] + [(W - 2 * mx) / w for _, w, _ in filas] + [(H - 2 * my) / h for _, _, h in filas])
    for _ in range(40):
        for q, w, h in filas:
            q["w"], q["h"] = w * min(k, (W - 2 * mx) / w), h * min(k, (W - 2 * mx) / w)
            q["e"] = q["w"] / w
            q["u"] = min(max(q["u"], mx + q["w"] / 2), W - mx - q["w"] / 2)
            q["y"] = min(max(q["y"], my + q["h"] / 2), H - my - q["h"] / 2)
        libre = True
        for i, (a, *_) in enumerate(filas):
            for b, *_ in filas[i + 1:]:
                aire = 0.22 * min(a["h"], b["h"])
                if abs(a["u"] - b["u"]) >= (a["w"] + b["w"]) / 2:
                    continue
                falta = (a["h"] + b["h"]) / 2 + aire - abs(a["y"] - b["y"])
                if falta > 1e-3:
                    s = 1 if a["y"] >= b["y"] else -1
                    a["y"] += s * falta / 2
                    b["y"] -= s * falta / 2
                    libre = False
        if libre:
            break
        k *= 0.97
    return [q for q, *_ in filas]


def cartel(m, f, u0, u1, y0, y1, color, textos=(), d=0.14, canto=None, reg="liso"):
    """Anuncio. textos: (texto, u, y, alto, color[, fuente[, ancho]]) con u, y en 0..1 del anuncio.

    Según su tamaño es lámina atornillada, caja de acrílico con bastidor o lona tensada con ojillos. Los que
    vuelan más de 25 cm cuelgan de dos ménsulas: ya no son un bloque macizo hasta el muro."""
    C = kit()
    W, H = u1 - u0, y1 - y0
    if len(textos) == 1 and CALLE_RE.match(str(textos[0][0])) and H < 0.75:
        c, w = (y0 + y1) / 2, min(W, 1.3)
        placa(m, f, (u0 + u1 - w) / 2, (u0 + u1 + w) / 2, c - min(H, 0.4) / 2, c + min(H, 0.4) / 2, textos[0][0], 0.0)
        return
    d = delante(m, f, u0, u1, y0, y1, d)
    fondo = d - 0.09 if d > 0.25 else 0
    sem = azar(ACTUAL, round(u0, 2), round(y0, 2))
    clase = "lamina" if H < 0.42 or d <= 0.05 else ("lona" if sem % 3 == 0 or H > 1.4 else "caja")
    if reg != "liso":
        clase = "propia"
    C.caja(m, f, u0, u1, y0, y1, fondo, d, "liso" if clase == "lona" else "aluminio", canto or ([0.6 * k for k in color] if clase == "lona" else LAMINA_C), "uUyYd" if fondo else "uUyY")
    cara_panel(m, f, u0, u1, y0, y1, d, color, "lona" if clase == "lona" else reg)
    g = 0.0
    if not C.lejos() and min(W, H) > 0.12:
        if clase == "caja":
            g = min(0.035, 0.08 * H)
            marco(m, f, u0, u1, y0, y1, d, g, 0.014, BASTIDOR)
        else:
            g = min(0.018, 0.06 * H)
            marco(m, f, u0, u1, y0, y1, d, g, 0.006, [0.8 * k for k in BASTIDOR] if clase == "lona" else LAMINA_C)
            n = max(1, round(W / 0.8)) if clase == "lona" else 1
            for k in range(n + 1):
                for y in (y0 + g + 0.022, y1 - g - 0.022):
                    tornillo(m, f, u0 + g + 0.022 + (W - 2 * g - 0.044) * k / n, y, d, 0.011 if clase == "lona" else 0.008)
        if fondo:
            for u in (u0 + W * 0.18, u1 - W * 0.18):
                for y in (y0 + H * 0.2, y1 - H * 0.2):
                    C.caja(m, f, u - 0.015, u + 0.015, y - 0.015, y + 0.015, 0, fondo, "hierro", (1.0, 1.0, 1.0), "uUyY")
    base = [MEDIA["liso"] * k for k in color]
    filas = [dict(t=str(t), u=u * W, y=y * H, alto=alto, color=legible(tinta, base, 3.0), fuente=elegir(r[0] if r else "Arial Bold.ttf", False), ancho=r[1] if len(r) > 1 else None) for t, u, y, alto, tinta, *r in textos]
    for q in acomodar(filas, W, H, g + max(0.05, 0.05 * W), g + max(0.03, 0.1 * H)):
        if C.lejos() and q["alto"] < 0.26:
            continue
        m.textos.append(dict(f=f, t=q["t"], u=u0 + q["u"], y=y0 + q["y"], alto=q["alto"], d=d + 0.004, color=q["color"], fuente=q["fuente"], ancho=q["ancho"], inclina=0.0, escala=q["e"], fijo=True))


# ------------------------------------------------------------------ proyección sobre la fachada
def planos(m, f):
    """Rectángulos de la malla paralelos al frente f: u0, u1, y0, y1, d y sus UV y colores en tres esquinas."""
    K = kit().K
    Q = np.array([c for c in m.f if len(c) == 4], int).reshape(-1, 4)
    if not len(Q):
        return None
    V = np.array(m.v, float)[Q]
    x, y = np.stack([-V[..., 0], V[..., 2]], -1) - f.a, V[..., 1]
    u, d = x @ f.t, x @ f.n
    lo, hi, bajo, alto = u.min(1), u.max(1), y.min(1), y.max(1)
    e = 1.5e-3
    recto = (np.ptp(d, 1) < 2e-3) & (np.minimum(np.abs(u - lo[:, None]), np.abs(u - hi[:, None])).max(1) < e) & (np.minimum(np.abs(y - bajo[:, None]), np.abs(y - alto[:, None])).max(1) < e) & (hi - lo > 0.02) & (alto - bajo > 0.02)
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
    recto &= (n @ np.array(f.dir(0, 0, 1), float)) > 0
    k = np.where(recto)[0]
    if not len(k):
        return None
    UV, CO = np.array(m.uv, float)[Q[k]], np.array(m.c, float)[Q[k]]
    u, y, lo, hi, bajo, alto = u[k], y[k], lo[k], hi[k], bajo[k], alto[k]

    def esquina(a, b):
        i = np.argmin(np.abs(u - a[:, None]) + np.abs(y - b[:, None]), 1)
        j = np.arange(len(k))
        return UV[j, i], CO[j, i]
    o, p, q = esquina(lo, bajo), esquina(hi, bajo), esquina(lo, alto)
    c = UV.mean(1) * K.TAM
    c[:, 1] = K.TAM - c[:, 1]
    reg = np.full(len(k), "", dtype="U16")
    for nombre, (rx, ry, rw, rh) in K.REG.items():
        reg[(c[:, 0] >= rx) & (c[:, 0] < rx + rw) & (c[:, 1] >= ry) & (c[:, 1] < ry + rh)] = nombre
    return dict(u0=lo, u1=hi, y0=bajo, y1=alto, d=d.mean(1)[k], o=o, p=p, q=q, reg=reg)


def juntar(a, b):
    if a is None or b is None:
        return a or b
    return {k: tuple(np.concatenate([x, y]) for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else np.concatenate([a[k], b[k]]) for k in a}


def coste(P, q, u, y, e, puestos, salto=0.012):
    """Puntos del texto que quedan sin muro debajo, en otro plano, tapados o encima de otro texto."""
    w, h = q["w"] * e / 2, q["h"] * e / 2
    for a in puestos:
        if abs(a["d_"] - q["d_"]) < 0.05 and abs(a["u"] - u) < (a["W"] + 2 * w) / 2 + min(0.35, 0.5 * min(a["H"], 2 * h)) and abs(a["y"] - y) < (a["H"] + 2 * h) / 2 + 0.015:
            return 99
    U, Y = np.meshgrid(np.linspace(u - w - 0.1, u + w + 0.1, 15), np.linspace(y - h - 0.01, y + h + 0.01, 6))
    U, Y = U.reshape(-1, 1), Y.reshape(-1, 1)
    dentro = (U >= P["u0"]) & (U <= P["u1"]) & (Y >= P["y0"]) & (Y <= P["y1"])
    bajo = P["d"] <= q["d"] + 0.02
    arriba = np.where(dentro & bajo, P["d"], -99).max(1)
    tapa = (dentro & ~bajo & (P["d"] < q["d"] + 1.3)).any(1)
    if salto > 0.02:  # admite largueros y fajas delgadas: la pintura sigue el relieve
        tapa = (dentro & (P["d"] > q["d_"] + salto) & (P["d"] < q["d"] + 1.3)).any(1)
        arriba = np.where(dentro & (P["d"] <= q["d_"] + salto), P["d"], -99).max(1)
    return int(((np.abs(arriba - q["d_"]) > salto) | tapa).sum())


PRUEBAS = sorted([(abs(i) * 0.1 + abs(j) * 0.13 + (1 - e) * 2.2, i * 0.1, j * 0.1, e) for i in range(-14, 15) for j in range(-7, 8) for e in (1.0, 0.88, 0.76, 0.64)])


def recorte(pol, eje, valor, mayor):
    """(dentro, fuera) de un polígono convexo 2D por una recta paralela a un eje."""
    s = [(p[eje] - valor) * (1 if mayor else -1) for p in pol]
    a, b = [], []
    for i in range(len(pol)):
        j = (i + 1) % len(pol)
        # Un vértice sobre la recta es de los dos lados: si no, la letra pierde el trozo que acaba en la junta.
        if s[i] >= -1e-6:
            a.append(pol[i])
        if s[i] <= 1e-6:
            b.append(pol[i])
        if min(s[i], s[j]) < -1e-6 and max(s[i], s[j]) > 1e-6:
            t = s[i] / (s[i] - s[j])
            x = tuple(pol[i][k] + (pol[j][k] - pol[i][k]) * t for k in (0, 1))
            a.append(x)
            b.append(x)
    return (a if len(a) > 2 else []), (b if len(b) > 2 else [])


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def empaquetar(c):
    r, g, b = (round(31 * min(max(k, 0), 1) ** 0.5) for k in c)
    return ((r * 32 + g + 0.5) / 1024, (b + 0.5) / 32)


def poner(m, f, pts, uv, color, tipo, fondo):
    b = len(m.v)
    p = [f(*q) for q in pts]
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
    orden = range(len(p)) if n @ np.array(f.dir(0, 0, 1)) > 0 else range(len(p) - 1, -1, -1)
    for i in orden:
        m.v.append(p[i])
        m.uv.append(uv[i])
        m.c.append(tuple(color))
        m.alfa.append(tipo)
        m.uv2.append(fondo)
    m.f.append(list(range(b, b + len(p))))


def tapado(m, f, q, d):
    """¿Hay entre el plano d y el texto otra cara de frente que no es un rectángulo (disco, flor, arco)?"""
    for c in m.f:
        if len(c) == 4:
            continue
        p = np.array([m.v[i] for i in c], float)
        x = np.stack([-p[:, 0], p[:, 2]], -1) - f.a
        n = x @ f.n
        if np.ptp(n) > 2e-3 or not d + 2e-3 < n[0] <= q["d"] + 0.02:
            continue
        u, y = x @ f.t, p[:, 1]
        if u.min() - 0.02 <= q["u"] <= u.max() + 0.02 and y.min() - 0.02 <= q["y"] <= y.max() + 0.02:
            return True
    return False


def estampar(m, q, P, color, tipo, du=0.0, dy=0.0, sube=0.004):
    """Proyecta el texto sobre los planos de debajo; lo que cae fuera se dibuja en su sitio, liso."""
    C = kit()
    K, f = C.K, q["f"]
    v, tri = texto_2d(q["t"], q["fuente"], q["inclina"], not C.lejos())
    if not len(v):
        return
    v = v * np.array([q["sx"], q["sy"]]) + np.array([q["u"] + du, q["y"] + dy])
    cerca = []
    if P is not None:
        a, b = v.min(0), v.max(0)
        k = np.where((P["u1"] > a[0]) & (P["u0"] < b[0]) & (P["y1"] > a[1]) & (P["y0"] < b[1]) & (P["d"] <= max(q["d"], q["d_"]) + 0.055) & (P["d"] >= q["d"] - 0.17))[0]
        cerca = sorted(k, key=lambda i: -P["d"][i])
    liso = (K.REG["liso"][0] + 40) / K.TAM, 1 - (K.REG["liso"][1] + 40) / K.TAM
    for t in tri:
        resto = [[tuple(v[i]) for i in t]]
        for i in cerca:
            if not resto:
                break
            quedan = []
            for pol in resto:
                for eje, valor, mayor in ((0, P["u0"][i], True), (0, P["u1"][i], False), (1, P["y0"][i], True), (1, P["y1"][i], False)):
                    if pol:
                        pol, fuera = recorte(pol, eje, valor, mayor)
                        if fuera:
                            quedan.append(fuera)
                if not pol or area(pol) < 1e-7:
                    continue
                reg = str(P["reg"][i])
                w, h = P["u1"][i] - P["u0"][i], P["y1"][i] - P["y0"][i]
                st = [((x - P["u0"][i]) / w, (y - P["y0"][i]) / h) for x, y in pol]
                cs, ct = np.mean(st, 0)
                fondo = P["o"][1][i] + (P["p"][1][i] - P["o"][1][i]) * cs + (P["q"][1][i] - P["o"][1][i]) * ct
                if reg in MEDIA and reg != "liso" and reg != "aluminio":
                    uv = [tuple(P["o"][0][i] + (P["p"][0][i] - P["o"][0][i]) * s + (P["q"][0][i] - P["o"][0][i]) * r) for s, r in st]
                elif reg in COMO_ESTUCO:  # pintura tapaporos sobre concreto o piedra: grano de estuco
                    x0, y0, rw, rh = K.REG["estuco"]
                    gx, gy = math.floor(np.mean([p[0] for p in pol]) / 4) * 4, math.floor(np.mean([p[1] for p in pol]) / 4) * 4
                    uv = [((x0 + 6 + min(max((x - gx) / 4, 0), 1) * (rw - 12)) / K.TAM, 1 - (y0 + rh - 6 - min(max((y - gy) / 4, 0), 1) * (rh - 12)) / K.TAM) for x, y in pol]
                else:
                    uv = [liso] * len(pol)
                g = max(MEDIA.get(reg if reg not in COMO_ESTUCO else "estuco", 0.85), 0.5)
                tinta = [min(1.0, c / g * 0.85) for c in color]
                poner(m, f, [(x, y, P["d"][i] + sube) for x, y in pol], uv, tinta, tipo, empaquetar(fondo))
            resto = quedan
        for pol in resto:
            if area(pol) > 1e-7:
                poner(m, f, [(x, y, q["d"] + sube - 0.004) for x, y in pol], [liso] * len(pol), color, IMPRESO, empaquetar(color))


def rotular(m):
    """Coloca y dibuja los textos apuntados en la malla. Llamar una vez, con la fachada terminada."""
    C = kit()
    textos = getattr(m, "textos", [])
    if not textos:
        return
    m.textos = []
    grupos = {}
    for q in textos:
        grupos.setdefault(id(q["f"]), []).append(q)
    for lista in grupos.values():
        f = lista[0]["f"]
        P = None
        if isinstance(f, C.Frente) and not m.giro and not any(m.pos) and m.esc == 1.0:
            P = planos(m, f)
            for otra in getattr(m, "apoyos", ()):
                P = juntar(P, planos(otra, f))
        puestos = []
        for q in sorted(lista, key=lambda q: (not q.get("fijo"), -q["alto"])):
            reg, fondo = "", None
            q["d_"] = q["d"]
            if P is not None:
                k = np.where((P["u0"] <= q["u"]) & (P["u1"] >= q["u"]) & (P["y0"] <= q["y"]) & (P["y1"] >= q["y"]) & (P["d"] <= q["d"] + 0.02) & (P["d"] >= q["d"] - 0.17))[0]
                # Un disco o un óvalo pintado entre el muro y el texto no es un plano recto: el texto va sobre él.
                if len(k) and not tapado(m, f, q, float(P["d"][k].max())):
                    # El plano que manda es el más extenso de los que se ven, no un larguero que pase por el centro.
                    ver = k[P["d"][k] > P["d"][k].max() - 0.06]
                    i = ver[np.argmax((P["u1"] - P["u0"])[ver] * (P["y1"] - P["y0"])[ver])]
                    reg, fondo, q["d_"] = str(P["reg"][i]), P["o"][1][i], float(P["d"][i])
            pintado = not q.get("fijo") and reg in ("estuco", "cortina", "tablas") + COMO_ESTUCO
            if not q.get("fijo"):
                q["fuente"] = elegir(q["fuente"], pintado)
            q["sx"], q["sy"], q["w"], q["h"] = medida(q["t"], q["fuente"], q["alto"], q["ancho"], q["inclina"])
            if not q["w"]:
                continue
            e = q.get("escala", 1.0)
            if P is not None and not q.get("fijo") and fondo is not None and coste(P, q, q["u"], q["y"], 1.0, puestos) and coste(P, q, q["u"], q["y"], 1.0, puestos, 0.055):
                mejor = (coste(P, q, q["u"], q["y"], 1.0, puestos), 0, 0.0, 0.0, 1.0)
                for dist, du, dy, s in PRUEBAS:
                    c = coste(P, q, q["u"] + du, q["y"] + dy, s, puestos)
                    if c < mejor[0]:
                        mejor = (c, dist, du, dy, s)
                        if c == 0:
                            break
                c, _, du, dy, e = mejor
                q["u"], q["y"] = q["u"] + du, q["y"] + dy
                if c > 6 and not C.lejos():
                    print("ROTULO", ACTUAL, repr(q["t"]), "sin sitio limpio:", c)
            q["sx"], q["sy"], q["W"], q["H"] = q["sx"] * e, q["sy"] * e, q["w"] * e, q["h"] * e
            puestos.append(q)
            base = [MEDIA.get(reg, 0.8) * k for k in fondo] if fondo is not None else None
            color = q["color"]
            if pintado:
                color = legible(esmalte(color), base, 2.6)
            elif base is not None:
                color = legible(color, base if reg != "vidrio" else (0.04, 0.05, 0.06), 3.0)
            tipo = PINTADO if pintado else IMPRESO
            # Sombra de rotulista: solo en rótulos grandes de muro, no en pintas.
            if pintado and reg == "estuco" and q["H"] > 0.2 and q["d"] > 0.003 and q["fuente"] != "SignPainter.ttc" and len(q["t"]) > 1 and azar(ACTUAL, "sombra") % 5 < 2:
                s = 0.06 * q["H"]
                # De otro color que la letra: del mismo parecería letra corpórea.
                otro = (0.62, 0.36, 0.08) if luz(color) < 0.12 and color[0] < 0.2 else (0.05, 0.05, 0.06)
                tono = [0.45 * b + 0.55 * c for b, c in zip(base, otro)]
                estampar(m, q, P, tono, tipo, s, -s, 0.0025)
            # Sin plano reconocido debajo no se proyecta: caería en el muro, detrás del adorno.
            estampar(m, q, P if fondo is not None else None, color, tipo)
