"""Kit modular de los Portales de la Plaza Principal de La Piedad.

Uso: /Applications/Blender.app/Contents/MacOS/Blender --background --python tools/build_portales_kit.py

Crea en assets/models/architecture/ el atlas PBR (1024 px) y cinco módulos .glb. Todo se
escribe en ejes de Godot (x = largo, y = arriba, -z = hacia la plaza) y se convierte al exportar.
Origen: centro de la planta, a nivel de banqueta. 1 unidad = 1 m.
"""
import math
import os

import bpy
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "assets", "models", "architecture")
MAX_TRIS = 2500

# ------------------------------------------------------------------ medidas (m)
LARGO = 3.0  # entre ejes de columnas
FONDO = 3.7  # frente del arco a muro de los locales; también el lado de la esquina
ANDEN = 0.18  # piso del portal sobre la banqueta
R = 1.25  # radio interior del arco
IMPOSTA = 2.25  # arranque; + R = 3.5 m de claro (docs/BLENDER_MAP_PIPELINE.md)
ANILLO = 1.55  # radio exterior de las dovelas con su filete
MURO = 0.5
PILASTRA = 0.95
CIELO = 3.85  # bajo del techo del corredor
TERRAZA = 4.15
PRETIL = 4.3
REMATE = 8.4
FR = -FONDO / 2
FA = FONDO / 2
SEG = 20  # segmentos por arco
LEJOS = False  # versión de pocos triángulos para verla a más de 45 m (visibility_range en el .import)
VUELO = 0.1  # vuelo del andén
RAMPA = 0.45  # igual que el bisel de las banquetas

BLANCO = (1, 1, 1)
CREMA = (0.93, 0.83, 0.64)
AMARILLO = (0.93, 0.78, 0.5)
ZOCALO = (0.78, 0.75, 0.72)  # canto del andén
TERRACOTA = (0.74, 0.33, 0.19)
GUARDAPOLVO = (0.42, 0.16, 0.11)
OCRE = (0.88, 0.62, 0.24)
VIGA = (0.62, 0.36, 0.3)

# Regiones del atlas: x, y (desde arriba), ancho, alto, en píxeles de 1024.
TAM = 1024
REG = {
    "estuco": (0, 0, 512, 512), "cantera": (0, 512, 512, 320), "dovela": (0, 832, 512, 96), "madera": (0, 928, 512, 96),
    "sillar": (512, 0, 256, 512), "piso": (768, 0, 256, 256), "puerta": (768, 256, 256, 384), "ventana": (512, 512, 256, 384),
    "cortina": (768, 640, 256, 256), "hierro": (512, 896, 128, 128), "barro": (640, 896, 384, 128),
}
# Metros que cubre cada región repetible.
METROS = {"cantera": (3.0, 1.875), "madera": (3.0, 0.56), "hierro": (4.0, 4.0), "barro": (3.0, 1.0), "sillar": (1.5, 3.0), "piso": (1.5, 1.5)}


# ==================================================================== atlas
rng = np.random.default_rng(1692)


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ruido(h, w, beta=1.8, estira=(1, 1), corte=0):
    """Ruido fractal que empalma por los cuatro lados, en -1..1."""
    fy, fx = np.fft.fftfreq(h) * h * estira[0], np.fft.rfftfreq(w) * w * estira[1]
    f = np.hypot(fy[:, None], fx[None])
    f[0, 0] = 1
    amp = f ** (-beta / 1.0)
    amp[f < corte] = 0
    amp[0, 0] = 0
    n = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(f.shape)), (h, w))
    return n / (np.abs(n).max() + 1e-9)


class Pieza:
    def __init__(self, nombre, color, rugoso):
        self.x, self.y, self.w, self.h = REG[nombre]
        s = (self.h, self.w)
        self.c = np.ones(s + (3,)) * np.array(color)
        self.a = np.zeros(s)  # relieve, en píxeles
        self.r = np.ones(s) * rugoso
        self.o = np.ones(s)  # oclusión
        self.m = np.zeros(s)
        self.v, self.u = np.mgrid[0:self.h, 0:self.w]

    def tono(self, k):
        self.c *= np.asarray(k)[..., None]

    def mezcla(self, color, k):
        k = np.clip(k, 0, 1)[..., None]
        self.c = self.c * (1 - k) + np.array(color) * k

    def rect(self, x0, y0, x1, y1, borde=2.0):
        """Máscara de rectángulo con canto suave."""
        return np.clip(np.minimum(np.minimum(self.u - x0, x1 - self.u), np.minimum(self.v - y0, y1 - self.v)) / borde + 0.5, 0, 1)


def piedra(p, fuerza=1.0):
    """Cantera rosa envejecida: manchas, veta, poros y pátina."""
    s = (p.h, p.w)
    manchas, grano = ruido(*s, 1.5), ruido(*s, 0.45)
    p.tono(1 + 0.22 * manchas + 0.2 * grano)
    p.mezcla((0.48, 0.43, 0.4), suave(0.15, 0.7, ruido(*s, 1.7)) * 0.55)
    p.mezcla((0.78, 0.6, 0.5), suave(0.2, 0.8, ruido(*s, 1.6)) * 0.45)
    poros = suave(0.42, 0.6, ruido(*s, 0.75, corte=14))
    p.tono(1 - 0.45 * poros)
    p.a += fuerza * (1.6 * ruido(*s, 1.2) + 0.9 * grano - 2.2 * poros)
    p.o *= 1 - 0.4 * poros
    p.r += 0.06 * manchas


def junta(p, d, ancho, hondo=2.2):
    """Junta de mortero según la distancia `d` (px) a su eje."""
    k = 1 - suave(ancho * 0.35, ancho, d)
    p.mezcla((0.42, 0.36, 0.32), k * 0.75)
    p.a -= hondo * k
    p.o *= 1 - 0.35 * k


def hacer_piezas():
    t = []
    # Estuco casi blanco: lo tiñe el color por vértice. Cubre un muro completo de alto a bajo.
    p = Pieza("estuco", (0.95, 0.945, 0.93), 0.88)
    s = (p.h, p.w)
    p.tono(1 + 0.07 * ruido(*s, 1.7) + 0.035 * ruido(*s, 0.5))
    p.a += 2.6 * ruido(*s, 1.7) + 0.5 * ruido(*s, 0.6)
    deslave = suave(0.1, 0.7, ruido(*s, 1.3))
    p.mezcla((0.82, 0.76, 0.68), deslave * 0.35)
    alto = p.v / p.h
    chorro = suave(0.0, 0.5, ruido(*s, 1.1, (6, 1))) * (1 - suave(0.04, 0.42, alto))
    p.mezcla((0.46, 0.41, 0.36), chorro * 0.27)
    humedad = suave(0.82, 1.0, alto + 0.07 * ruido(*s, 1.4))
    p.mezcla((0.5, 0.43, 0.36), humedad * 0.45)
    caido = suave(0.58, 0.64, ruido(*s, 1.35))
    p.mezcla((0.66, 0.54, 0.44), caido * 0.7)
    p.a -= 2.0 * caido
    grieta = 1 - suave(0.0, 0.011, np.abs(ruido(*s, 1.55)))
    grieta *= suave(0.15, 0.4, ruido(*s, 1.8))
    p.tono(1 - 0.28 * grieta)
    p.a -= 1.2 * grieta
    t.append(p)

    rosa = (0.67, 0.505, 0.435)
    p = Pieza("cantera", rosa, 0.84)
    piedra(p)
    t.append(p)

    # Medio arco: 5 dovelas y media clave. Arriba (extradós), el filete de aplanado.
    p = Pieza("dovela", rosa, 0.82)
    piedra(p)
    paso = p.w / 5.5
    k = (p.u / paso).astype(int)
    p.tono(np.array([1.0, 0.88, 1.08, 0.94, 1.04, 1.14])[k])
    junta(p, np.abs((p.u + paso / 2) % paso - paso / 2) + 9 * (p.u < 4), 4.5, 3.0)
    filete = 1 - suave(13, 16, p.v)
    p.mezcla((0.9, 0.83, 0.7), filete)
    p.a += 2.5 * filete
    junta(p, np.abs(p.v - 16), 3, 2.5)
    t.append(p)

    p = Pieza("madera", (0.42, 0.27, 0.17), 0.74)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (1, 9))
    p.tono(1 + 0.4 * veta + 0.12 * ruido(*s, 0.5))
    p.a += 2.0 * veta
    junta(p, np.abs((p.v + 24) % 48 - 24), 3, 2.5)
    t.append(p)

    # Sillares a soga, hiladas de 0.5 m.
    p = Pieza("sillar", (0.63, 0.48, 0.42), 0.87)
    piedra(p, 1.5)
    hil = p.h / 6
    fila = (p.v / hil).astype(int)
    corr = (p.u + (fila % 2) * p.w / 4) % p.w
    bloque = (corr / (p.w / 2)).astype(int) + fila * 2
    p.tono(rng.uniform(0.86, 1.14, 12)[bloque])
    dh = np.abs((p.v + hil / 2) % hil - hil / 2)
    dv = np.abs((corr + p.w / 4) % (p.w / 2) - p.w / 4)
    junta(p, np.minimum(dh, dv), 4, 3.2)
    t.append(p)

    p = Pieza("piso", (0.5, 0.44, 0.4), 0.72)
    piedra(p, 0.5)
    q = p.w / 3
    losa = (p.u / q).astype(int) + 3 * (p.v / q).astype(int)
    p.tono(rng.uniform(0.9, 1.1, 9)[np.clip(losa, 0, 8)])
    junta(p, np.minimum(np.abs((p.u + q / 2) % q - q / 2), np.abs((p.v + q / 2) % q - q / 2)), 2.6, 1.4)
    t.append(p)

    # Portón de dos hojas con tableros, clavos y aldabas.
    p = Pieza("puerta", (0.31, 0.185, 0.11), 0.66)
    s = (p.h, p.w)
    veta = ruido(*s, 1.0, (1, 8)).T if p.h == p.w else ruido(*s, 1.0, (0.12, 1))
    p.tono(1 + 0.38 * veta)
    p.a += 1.2 * veta
    for hoja in (0, 1):
        x0 = 8 + hoja * 124
        for y0, y1 in ((16, 112), (128, 236), (252, 366)):
            marco, tabla = p.rect(x0 + 14, y0, x0 + 102, y1, 4), p.rect(x0 + 28, y0 + 14, x0 + 88, y1 - 14, 10)
            p.a += -5 * marco + 5.5 * tabla
            p.o *= 1 - 0.45 * (marco - p.rect(x0 + 20, y0 + 6, x0 + 96, y1 - 6, 5))
        for yc in (8, 120, 244, 374):
            for xc in np.arange(x0 + 12, x0 + 112, 18):
                clavo = np.clip(4.2 - np.hypot(p.u - xc, p.v - yc), 0, 1)
                p.mezcla((0.07, 0.065, 0.06), clavo)
                p.a += 2 * clavo
                p.m += 0.5 * clavo
        aldaba = np.clip(3 - np.abs(np.hypot(p.u - (116 if hoja == 0 else 140), p.v - 214) - 8), 0, 1)
        p.mezcla((0.1, 0.09, 0.07), aldaba)
        p.a += 2 * aldaba
    junta(p, np.abs(p.u - 128), 3.5, 5)
    p.mezcla((0.4, 0.33, 0.27), suave(0.9, 1.0, p.v / p.h + 0.04 * ruido(*s, 1.2)) * 0.5)
    t.append(p)

    # Puerta-ventana de madera con vidrios; tableros en la parte baja.
    p = Pieza("ventana", (0.23, 0.14, 0.09), 0.62)
    s = (p.h, p.w)
    p.tono(1 + 0.25 * ruido(*s, 1.0, (0.12, 1)))
    reflejo = suave(-0.5, 0.8, ruido(*s, 2.0) + 0.5 - p.v / p.h)
    for hoja in (0, 1):
        x0 = 8 + hoja * 124
        for y0, y1 in ((14, 88), (100, 174), (186, 260)):
            for xa in (x0 + 10, x0 + 62):
                v = p.rect(xa, y0, xa + 44, y1, 1.5)
                p.c = p.c * (1 - v[..., None]) + (np.array((0.045, 0.06, 0.07)) + reflejo[..., None] * np.array((0.09, 0.12, 0.14))) * v[..., None]
                p.r = p.r * (1 - v) + 0.16 * v
                p.a -= 4 * v
        marco, tabla = p.rect(x0 + 12, 276, x0 + 104, 368, 4), p.rect(x0 + 24, 288, x0 + 92, 356, 8)
        p.a += -4 * marco + 4.5 * tabla
    junta(p, np.abs(p.u - 128), 3.5, 4)
    t.append(p)

    # Cortina metálica enrollable.
    p = Pieza("cortina", (0.4, 0.385, 0.36), 0.56)
    s = (p.h, p.w)
    onda = np.cos(2 * np.pi * p.v / 10.667)
    p.a += 2.6 * onda
    p.tono(1 + 0.09 * onda + 0.07 * ruido(*s, 1.5))
    p.o *= 0.88 + 0.12 * onda
    p.m += 0.35
    oxido = suave(0.25, 0.7, ruido(*s, 1.3) + 0.5 * suave(0.75, 1, p.v / p.h))
    p.mezcla((0.33, 0.19, 0.11), oxido * 0.6)
    p.r += 0.22 * oxido
    p.m *= 1 - oxido
    riel = 1 - p.rect(7, -9, p.w - 7, p.h - 12, 2)
    p.mezcla((0.15, 0.14, 0.13), riel)
    p.a += 3 * riel
    t.append(p)

    p = Pieza("hierro", (0.05, 0.048, 0.047), 0.64)
    s = (p.h, p.w)
    p.tono(1 + 0.35 * ruido(*s, 0.8))
    p.a += 0.6 * ruido(*s, 0.8)
    p.m += 0.2
    t.append(p)

    # Canto de ladrillo de las cornisas.
    p = Pieza("barro", (0.43, 0.29, 0.23), 0.9)
    s = (p.h, p.w)
    piedra(p, 0.9)
    q = p.w / 12
    p.tono(rng.uniform(0.82, 1.16, 12)[np.clip((p.u / q).astype(int), 0, 11)])
    junta(p, np.abs((p.u + q / 2) % q - q / 2), 2.5, 2.5)
    t.append(p)
    return t


def guardar_imagen(nombre, datos, color):
    img = bpy.data.images.new(nombre, TAM, TAM, alpha=False, is_data=not color)
    px = np.ones((TAM, TAM, 4), np.float32)
    px[..., :3] = np.clip(datos[::-1], 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(SALIDA, nombre + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def hornear_atlas():
    """Albedo (sRGB), normal (OpenGL, +Y) y ORM (oclusión, rugosidad, metal)."""
    albedo, orm, normal = (np.zeros((TAM, TAM, 3)) for _ in range(3))
    for p in hacer_piezas():
        z = np.s_[p.y:p.y + p.h, p.x:p.x + p.w]
        # Derivada dentro de cada región: el borde del vecino no deja una arista falsa.
        gy, gx = np.gradient(p.a)
        n = np.stack([-gx * 0.55, gy * 0.55, np.ones_like(gx)], -1)
        normal[z] = n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5
        albedo[z] = p.c
        orm[z] = np.stack([p.o, np.clip(p.r, 0.08, 1), np.clip(p.m, 0, 1)], -1)
    return [guardar_imagen("portales_" + n, d, c) for n, d, c in (("albedo", albedo, True), ("normal", normal, False), ("orm", orm, False))]


# ==================================================================== malla
class Malla:
    """Caras con UV por proyección plana en el atlas y color por vértice."""

    def __init__(self):
        self.v, self.f, self.uv, self.c = [], [], [], []
        self.inverso = False  # estuco en espejo, para que dos tramos vecinos no repitan manchas

    def cara(self, pts, hacia, reg, color=BLANCO, uv=None, interior=False, eje=None):
        p = np.asarray(pts, float)
        n = np.zeros(3)
        for i in range(len(p)):
            n += np.cross(p[i], p[(i + 1) % len(p)])
        if np.linalg.norm(n) < 1e-7:
            return
        uv = self.proyectar(p, n, reg, eje) if uv is None else np.asarray(uv, float)
        if n @ np.asarray(hacia, float) < 0:
            p, uv = p[::-1], uv[::-1]
        x, y, w, h = REG[reg]
        m = 2.5  # margen en px contra el sangrado de los mipmaps
        uv = np.clip(uv, 0, 1)
        b = len(self.v)
        self.v += [tuple(q) for q in p]
        self.f.append(list(range(b, b + len(p))))
        self.uv += [((x + m + a * (w - 2 * m)) / TAM, 1 - (y + m + (1 - t) * (h - 2 * m)) / TAM) for a, t in uv]
        for q in p:
            k = sombra(q) if interior else 1.0
            self.c.append((color[0] * k, color[1] * k, color[2] * k))

    def proyectar(self, p, n, reg, eje):
        """Proyección por el eje dominante, en metros. `eje`: dirección de la veta o del largo."""
        k = int(np.argmax(np.abs(n)))
        a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[k]
        if eje is not None and eje == b:
            a, b = b, a
        q = p[:, [a, b]]
        lo, tam = q.min(0), np.ptp(q, 0)
        mu = np.array(METROS[reg])
        libre = np.maximum(1 - tam / mu, 0)
        # Cada cara cae en un sitio distinto de la región, siempre el mismo.
        semilla = np.abs(np.sin(lo @ np.array([12.9, 78.2]) + k * 3.7) * 43758.5) % 1
        return np.where(tam > mu, (q - lo) / np.maximum(tam, 1e-6), (q - lo) / mu + libre * np.array([semilla, (semilla * 7.3) % 1]))

    def caja(self, a, b, reg, color=BLANCO, caras="xXyYzZ", interior=False, eje=None):
        (x0, y0, z0), (x1, y1, z1) = a, b
        q = {"x": ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), "X": ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0)),
             "y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), "Y": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
             "z": ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), "Z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))}
        for k in caras:
            self.cara(*q[k], reg, color, interior=interior, eje=eje)

    def espejo(self):
        self.v = [(-x, y, z) for x, y, z in self.v]
        self.f = [c[::-1] for c in self.f]

    def objeto(self, nombre, material=None):
        me = bpy.data.meshes.new(nombre)
        # Ejes de Blender: x, -z, y. El exportador (+Y Up) lo devuelve a los de Godot.
        me.from_pydata([(x, -z, y + 0.0) for x, y, z in self.v], [], self.f)
        ob = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(ob)
        if material is not None:
            capa = me.uv_layers.new(name="UVMap")
            color = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            for i, l in enumerate(me.loops):
                capa.data[i].uv = self.uv[l.vertex_index]
                color.data[i].color = (*self.c[l.vertex_index], 1)
            me.materials.append(material)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(35))
        me.update()
        if material is not None:
            self.coser_columnas(me)
            # 1.5 mm de solape con el módulo vecino: sin él parpadean píxeles en la junta.
            for v in me.vertices:
                v.co.x *= 1.001
        return ob

    def coser_columnas(self, me):
        """La normal de una media columna en su corte no mira a los lados: así las dos mitades no marcan costura."""
        normales = [l.vector.copy() for l in me.corner_normals]
        eje = -(FR + MURO / 2)  # y de Blender
        for pol in me.polygons:
            for i in pol.loop_indices:
                q = me.vertices[me.loops[i].vertex_index].co
                if min(abs(abs(q.x) - LARGO / 2), abs(abs(q.x) - FONDO / 2)) < 0.001 and 0.13 < q.z - Y0 < 2.141 and 0.1 < abs(q.y - eje) < 0.252 and abs(pol.normal.x) < 0.95:
                    n = normales[i]
                    n.x = 0
                    if n.length > 0.2:
                        normales[i] = n.normalized()
        me.normals_split_custom_set(normales)


def sombra(p):
    """Oclusión del corredor por vértice: no hay GI ni SSAO en el renderizador Mobile."""
    x, y, z = p
    hondo = np.clip((z - FR) / FONDO, 0, 1)
    alto = np.clip((y - ANDEN) / 3.8, 0, 1)
    return float(1 - 0.22 * hondo - 0.34 * alto ** 2)


Y0 = ANDEN  # las alturas del portal se miden desde su piso


class Marco:
    """Plano de fachada: u = a lo largo, y = sobre el piso del portal, d = hacia dentro."""

    def __init__(self, centro, lado=False):
        self.c, self.lado = centro, lado

    def __call__(self, u, y, d):
        return (-FR - d, y + Y0, self.c + u) if self.lado else (self.c + u, y + Y0, FR + d)

    def dir(self, u, y, d):
        return (-d, y, u) if self.lado else (u, y, d)


def plano_estuco(m, f, pts, d, hacia, color, y0, y1, u0, u1, interior=False):
    """Aplanado con la región completa repartida sobre el muro y0..y1, u0..u1."""
    uv = [((u - u0) / (u1 - u0), (y - y0) / (y1 - y0)) for u, y in pts]
    m.cara([f(u, y, d) for u, y in pts], hacia, "estuco", color, [(1 - a, b) for a, b in uv] if m.inverso else uv, interior)


def media_columna(m, f, u0, s):
    """Media columna toscana pegada al borde u0 del módulo; `s` apunta hacia el arco."""
    eje = MURO / 2
    prisma = lambda a, y0, y1, caras: [m.cara(q, h, "cantera") for q, h in caras(a, y0, y1)]

    def losa(a, y0, y1):
        x, d0, d1 = u0 + s * a, eje - a - 0.01, eje + a + 0.01
        q = [([f(x, y0, d0), f(x, y0, d1), f(x, y1, d1), f(x, y1, d0)], f.dir(s, 0, 0))]
        for d, h in ((d0, -1), (d1, 1)):
            q.append(([f(u0, y0, d), f(x, y0, d), f(x, y1, d), f(u0, y1, d)], f.dir(0, 0, h)))
        for y, h in ((y0, -1), (y1, 1)):
            if y > 0:
                q.append(([f(u0, y, d0), f(x, y, d0), f(x, y, d1), f(u0, y, d1)], f.dir(0, h, 0)))
        return q
    prisma(0.26, 0, 0.14, losa)
    prisma(0.26, 2.14, IMPOSTA, losa)
    cerca = [(0.235, 0.14), (0.25, 0.175), (0.235, 0.21), (0.205, 0.23), (0.205, 0.27), (0.195, 0.3), (0.195, 1.05), (0.168, 1.96), (0.195, 1.98), (0.195, 2.01), (0.172, 2.03), (0.172, 2.06), (0.225, 2.14)]
    perfil = [(0.235, 0.14), (0.195, 0.3), (0.168, 2.0), (0.225, 2.14)] if LEJOS else cerca
    n = 3 if LEJOS else 8
    for i in range(n):
        a, b = (math.pi * (k / n - 0.5) for k in (i, i + 1))
        for (r0, y0), (r1, y1) in zip(perfil, perfil[1:]):
            q = [f(u0 + s * r * math.cos(t), y, eje + r * math.sin(t)) for r, y, t in ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a))]
            t = (a + b) / 2
            uv = [(0.5 + s * (i + k) / n * 0.5, y / 2.2) for k, y in ((0, y0), (1, y0), (1, y1), (0, y1))]
            m.cara(q, f.dir(s * math.cos(t), 0, math.sin(t)), "cantera", uv=uv)


def arco(m, f, u0, u1, columnas=(True, True)):
    """Arco de medio punto con dovelas, clave, cornisa, canal de madera y herrería, entre u0 y u1."""
    W = LARGO / 2
    SEG = 10 if LEJOS else globals()["SEG"]
    th = [math.pi * i / SEG for i in range(SEG + 1)]
    den = [(R * math.cos(t), IMPOSTA + R * math.sin(t)) for t in th]
    fue = []
    for t in th:
        r = min(ANILLO, W / max(abs(math.cos(t)), 1e-6))
        fue.append((r * math.cos(t), IMPOSTA + r * math.sin(t)))
    sal = -0.04
    cu = lambda t: 1 - abs(1 - t / (math.pi / 2))  # 0 en el arranque, 1 en la clave; medio arco por región
    for i in range(SEG):
        a, b, A, B = den[i], den[i + 1], fue[i], fue[i + 1]
        ua, ub = cu(th[i]), cu(th[i + 1])
        t = (th[i] + th[i + 1]) / 2
        rad = (math.cos(t), math.sin(t))
        va, vb = ((math.hypot(q[0], q[1] - IMPOSTA) - R) / (ANILLO - R) for q in (A, B))
        m.cara([f(*a, sal), f(*b, sal), f(*B, sal), f(*A, sal)], f.dir(0, 0, -1), "dovela", uv=[(ua, 0), (ub, 0), (ub, vb), (ua, va)])
        if max(va, vb) > 0.999:
            m.cara([f(*A, sal), f(*B, sal), f(*B, 0), f(*A, 0)], f.dir(*rad, 0), "dovela", uv=[(ua, 1), (ub, 1), (ub, 0.9), (ua, 0.9)])
        m.cara([f(*a, sal), f(*b, sal), f(*b, MURO), f(*a, MURO)], f.dir(-rad[0], -rad[1], 0), "dovela", uv=[(ua, 0.02), (ub, 0.02), (ub, 0.8), (ua, 0.8)])
        plano_estuco(m, f, [A, B, (B[0], PRETIL), (A[0], PRETIL)], 0, f.dir(0, 0, -1), CREMA, 0, PRETIL, -W, W)
        plano_estuco(m, f, [a, b, (b[0], CIELO), (a[0], CIELO)], MURO, f.dir(0, 0, 1), CREMA, 0, PRETIL, -W, W, True)
    for s in (-1, 1):
        x0, x1 = sorted((s * R, s * W))
        plano_estuco(m, f, [(x0, IMPOSTA), (x1, IMPOSTA), (x1, CIELO), (x0, CIELO)], MURO, f.dir(0, 0, 1), CREMA, 0, PRETIL, -W, W, True)
    # Clave: cuña que sobresale del anillo.
    g = math.radians(8.2)
    c = [(r * math.sin(k), IMPOSTA + r * math.cos(k)) for r, k in ((R, -g), (R, g), (1.63, g), (1.63, -g))]
    kd, uvk = -0.1, [(0.2, 0.1), (0.3, 0.1), (0.32, 0.34), (0.18, 0.34)]
    m.cara([f(*q, kd) for q in c], f.dir(0, 0, -1), "cantera", (1.12, 1.08, 1.05), uvk)
    for i, h in ((0, (0, -1, 0)), (1, (1, 0, 0)), (2, (0, 1, 0)), (3, (-1, 0, 0))):
        p, q = c[i], c[(i + 1) % 4]
        m.cara([f(*p, kd), f(*q, kd), f(*q, 0.0), f(*p, 0.0)], f.dir(*h), "cantera")
    for s, si in ((-1, columnas[0]), (1, columnas[1])):
        if si:
            media_columna(m, f, s * W, -s)
    # Cornisa: moldura de cantera, canto de ladrillo y pretil hacia la terraza.
    per = [(PRETIL, 0), (PRETIL + 0.05, -0.07), (PRETIL + 0.09, -0.07), (PRETIL + 0.12, -0.15), (PRETIL + 0.2, -0.15), (PRETIL + 0.22, MURO), (TERRAZA, MURO)]
    for k, ((y0, d0), (y1, d1)) in enumerate(zip(per, per[1:])):
        h = f.dir(0, -(d0 - d1) if y1 - y0 < 0.1 and k < 4 else (1 if k == 4 else 0), 1 if k == 5 else (-1 if k != 4 else 0))
        pts = [f(u0, y0, d0), f(u1, y0, d0), f(u1, y1, d1), f(u0, y1, d1)]
        m.cara(pts, h, "barro" if k in (3, 4) else "cantera", eje=2 if f.lado else 0)
    # Canal de madera que desagua la terraza.
    x, y = 0.0, TERRAZA - 0.02
    e = 0.065
    p0, p1 = -0.62, 0.0
    cq = [(x - e, y - e), (x + e, y - e), (x + e, y + e), (x - e, y + e)]
    m.cara([f(*q, p0) for q in cq], f.dir(0, 0, -1), "madera", (0.6, 0.6, 0.6))
    for i, h in ((0, (0, -1, 0)), (1, (1, 0, 0)), (2, (0, 1, 0)), (3, (-1, 0, 0))):
        a, b = cq[i], cq[(i + 1) % 4]
        m.cara([f(*a, p0), f(*b, p0), f(*b, p1), f(*a, p1)], f.dir(*h), "madera", VIGA, [(0, 0.1), (0, 0.4), (0.25, 0.4), (0.25, 0.1)])
    herreria(m, f, u0, u1)


def barra(m, f, u0, u1, y0, y1, d, g):
    """Solera horizontal de hierro, cuatro caras."""
    for (a, b), h in ((((y0, d - g), (y1, d - g)), (0, 0, -1)), (((y0, d + g), (y1, d + g)), (0, 0, 1)), (((y1, d - g), (y1, d + g)), (0, 1, 0)), (((y0, d - g), (y0, d + g)), (0, -1, 0))):
        m.cara([f(u0, *a), f(u1, *a), f(u1, *b), f(u0, *b)], f.dir(*h), "hierro")


def herreria(m, f, u0, u1):
    d, y0 = 0.12, PRETIL + 0.2
    y1 = y0 + 0.82
    barra(m, f, u0, u1, y1 - 0.02, y1 + 0.025, d, 0.028)
    if LEJOS:
        n = round((u1 - u0) / 0.3)
        for k in range(n):
            u = u0 + (u1 - u0) * (k + 0.5) / n
            for h in (-1, 1):
                m.cara([f(u - 0.018, y0, d), f(u + 0.018, y0, d), f(u + 0.018, y1, d), f(u - 0.018, y1, d)], f.dir(0, 0, h), "hierro")
        return
    barra(m, f, u0, u1, y0 + 0.07, y0 + 0.095, d, 0.013)
    barra(m, f, u0, u1, y1 - 0.15, y1 - 0.13, d, 0.011)
    n = round((u1 - u0) / 0.15)
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        g = 0.02 if k % 10 == 0 else 0.0105
        q = [(u - g, d), (u, d - g), (u + g, d), (u, d + g)]  # sección en rombo
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            c = ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - d)
            m.cara([f(a[0], y0, a[1]), f(b[0], y0, b[1]), f(b[0], y1, b[1]), f(a[0], y1, a[1])], f.dir(c[0], 0, c[1]), "hierro")


def vano(m, x, y0, ancho, alto, reg, interior):
    """Puerta o ventana hundida con marco de cantera y guardapolvo sobre el dintel."""
    w, g, s, h = ancho / 2, 0.18, 0.05, 0.22
    y1 = y0 + alto
    z = FA
    P = lambda a, b, c: (a, b + Y0, c)
    if reg is None:
        # Local abierto: las jambas cruzan el muro y la cortina queda enrollada bajo el dintel.
        h = 0.4
        m.caja(P(x - w, y1 - 0.32, z + 0.06), P(x + w, y1, z + 0.36), "hierro", caras="yzZ", interior=True)
        m.cara([P(x - w, y1 - 0.4, z + 0.2), P(x + w, y1 - 0.4, z + 0.2), P(x + w, y1 - 0.32, z + 0.2), P(x - w, y1 - 0.32, z + 0.2)], (0, 0, -1), "cortina", uv=[(0, 0.5), (1, 0.5), (1, 0.55), (0, 0.55)], interior=True)
    else:
        m.cara([P(x - w, y0, z + h), P(x + w, y0, z + h), P(x + w, y1, z + h), P(x - w, y1, z + h)], (0, 0, -1), reg, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], interior=interior)
    for sx in (-1, 1):
        a, b = x + sx * w, x + sx * (w + g)
        m.cara([P(a, y0, z - s), P(a, y0, z + h), P(a, y1, z + h), P(a, y1, z - s)], (-sx, 0, 0), "cantera", interior=interior)
        m.cara([P(a, y0, z - s), P(b, y0, z - s), P(b, y1 + g, z - s), P(a, y1, z - s)], (0, 0, -1), "cantera", interior=interior)
        m.cara([P(b, y0, z - s), P(b, y0, z), P(b, y1 + g, z), P(b, y1 + g, z - s)], (sx, 0, 0), "cantera", interior=interior)
    m.cara([P(x - w, y1, z - s), P(x + w, y1, z - s), P(x + w, y1, z + h), P(x - w, y1, z + h)], (0, -1, 0), "cantera", interior=interior)
    m.cara([P(x - w, y1, z - s), P(x + w, y1, z - s), P(x + w + g, y1 + g, z - s), P(x - w - g, y1 + g, z - s)], (0, 0, -1), "cantera", interior=interior)
    c = w + g + 0.07
    m.caja(P(x - c, y1 + g, z - 0.16), P(x + c, y1 + g + 0.09, z), "cantera", caras="xXyYz", interior=interior)
    # Umbral, para que el hueco no quede abierto por abajo.
    m.cara([P(x - w, y0 + 0.01, z - s), P(x + w, y0 + 0.01, z - s), P(x + w, y0 + 0.01, z + h), P(x - w, y0 + 0.01, z + h)], (0, 1, 0), "cantera", interior=interior)


def muro_locales(m, x0, x1, puerta, ancho):
    """Muro del fondo: local en planta baja y, sobre la terraza, puerta-ventana y remate."""
    c = (x0 + x1) / 2
    f = Marco(0.0)
    d = FONDO

    def pano(y0, y1, w, alto, color, zocalo, lo, hi, interior):
        """Muro y0..y1 con un hueco centrado que arranca en y0."""
        tramos = [(x0, c - w), (c + w, x1)]
        for a, b in tramos:
            cortes = [(y0, y0 + zocalo, GUARDAPOLVO), (y0 + zocalo, y0 + alto, color)] if zocalo else [(y0, y0 + alto, color)]
            for p, q, col in cortes:
                plano_estuco(m, f, [(a, p), (b, p), (b, q), (a, q)], d, (0, 0, -1), col, lo, hi, x0, x1, interior)
        plano_estuco(m, f, [(x0, y0 + alto), (x1, y0 + alto), (x1, y1), (x0, y1)], d, (0, 0, -1), color, lo, hi, x0, x1, interior)
    alto = 2.8
    pano(0, CIELO, ancho / 2 + 0.18, alto + 0.18, TERRACOTA, 0.95, 0, CIELO, True)
    vano(m, c, 0, ancho, alto, puerta, True)
    pano(TERRAZA, REMATE - 0.35, 0.55 + 0.18, 2.6 + 0.18, AMARILLO, 0, TERRAZA, REMATE, False)
    vano(m, c, TERRAZA, 1.1, 2.6, "ventana", False)
    # Cornisa alta y pretil, que tapa la junta con el predio de atrás.
    per = [(REMATE - 0.35, 0), (REMATE - 0.28, -0.09), (REMATE - 0.2, -0.09), (REMATE - 0.14, -0.18), (REMATE - 0.04, -0.18), (REMATE, 0.4), (REMATE - 0.5, 0.4)]
    dirs = [(0, -1, -1), (0, 0, -1), (0, -1, -1), (0, 0, -1), (0, 1, 0), (0, 0, 1)]
    for k, ((p, a), (q, b)) in enumerate(zip(per, per[1:])):
        m.cara([f(x0, p, d + a), f(x1, p, d + a), f(x1, q, d + b), f(x0, q, d + b)], dirs[k], "barro" if k in (3, 4) else "cantera", eje=0)


def corredor(m, x0, x1, vigas, hasta_x=None):
    """Piso, canto del andén, techo con vigas y terraza."""
    z0 = FR - VUELO
    q = lambda y, a, b, c, d: [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
    xf = x1 + VUELO if hasta_x else x1
    # Losas de cantera en el borde y piso de 0.5 m adentro.
    m.cara(q(ANDEN, x0, xf, z0, FR + MURO), (0, 1, 0), "cantera")
    xi = x1 - MURO if hasta_x else x1
    if hasta_x:
        m.cara(q(ANDEN, xi, xf, FR + MURO, FA), (0, 1, 0), "cantera")
    nx, nz = 2, 2
    for i in range(nx):
        for j in range(nz):
            xs = [x0 + (xi - x0) * k / nx for k in (i, i + 1)]
            zs = [FR + MURO + (FA - FR - MURO) * k / nz for k in (j, j + 1)]
            m.cara(q(ANDEN, *xs, *zs), (0, 1, 0), "piso", interior=True, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for y0, y1, reg, col in ((ANDEN - 0.07, ANDEN, "cantera", BLANCO), (-0.35, ANDEN - 0.07, "cantera", ZOCALO)):
        caras = [([(x0, y0, z0), (xf, y0, z0), (xf, y1, z0), (x0, y1, z0)], (0, 0, -1))]
        if hasta_x:
            caras.append(([(xf, y0, z0), (xf, y0, FA), (xf, y1, FA), (xf, y1, z0)], (1, 0, 0)))
        for c, h in caras:
            m.cara(c, h, reg, col, uv=[(0, 0.3), (1, 0.3), (1, 0.38), (0, 0.38)] if reg == "estuco" else None)
    y = CIELO + Y0
    zi = FR + MURO
    m.cara(q(y, x0, xi, zi, FA), (0, -1, 0), "madera", VIGA, interior=True, uv=[(0, 0.02), (1, 0.02), (1, 0.98), (0, 0.98)])
    for k in range(0 if LEJOS else vigas):
        c, e = x0 + (xi - x0) * (k + 0.5) / vigas, 0.06
        for pts, h in (([(c - e, y - 0.17, zi), (c + e, y - 0.17, zi), (c + e, y - 0.17, FA), (c - e, y - 0.17, FA)], (0, -1, 0)),
                       ([(c - e, y - 0.17, zi), (c - e, y, zi), (c - e, y, FA), (c - e, y - 0.17, FA)], (-1, 0, 0)),
                       ([(c + e, y - 0.17, zi), (c + e, y, zi), (c + e, y, FA), (c + e, y - 0.17, FA)], (1, 0, 0))):
            m.cara(pts, h, "madera", tuple(0.8 * t for t in VIGA), [(0, 0.08), (0, 0.4), (1, 0.4), (1, 0.08)], True)
    m.cara(q(TERRAZA + Y0, x0, xi, zi, FA), (0, 1, 0), "barro", uv=[(0, 0.05), (1, 0.05), (1, 0.95), (0, 0.95)])


def hacer_tramo(puerta, ancho):
    m = Malla()
    m.inverso = puerta != "puerta"
    W = LARGO / 2
    arco(m, Marco(0.0), -W, W)
    muro_locales(m, -W, W, puerta, ancho)
    corredor(m, -W, W, 5)
    return m


def farol(m, x, z, y):
    """Farol de herrería colgado de una ménsula, como los de las pilastras."""
    d = 0.5
    m.caja((x - 0.015, y + 0.42, z - d - 0.02), (x + 0.015, y + 0.45, z), "hierro", caras="xXyYz")
    m.cara([(x, y + 0.42, z), (x, y + 0.05, z), (x, y + 0.42, z - 0.34)], (1, 0, 0), "hierro")
    m.cara([(x, y + 0.42, z), (x, y + 0.05, z), (x, y + 0.42, z - 0.34)], (-1, 0, 0), "hierro")
    niveles = [(0.04, -0.2, "hierro"), (0.09, -0.16, "estuco"), (0.15, 0.16, "hierro"), (0.19, 0.18, "hierro"), (0.03, 0.34, "hierro"), (0.02, 0.43, None)]
    zc = z - d
    for (r0, h0, reg), (r1, h1, _) in zip(niveles, niveles[1:]):
        for i in range(6):
            a, b = math.pi * i / 3, math.pi * (i + 1) / 3
            t = (a + b) / 2
            pts = [(x + r * math.cos(k), y + h, zc + r * math.sin(k)) for r, h, k in ((r0, h0, a), (r0, h0, b), (r1, h1, b), (r1, h1, a))]
            uv = [(0.4, 0.5), (0.5, 0.5), (0.5, 0.6), (0.4, 0.6)] if reg == "estuco" else None
            m.cara(pts, (math.cos(t), -0.2 if h1 - h0 < 0.05 else 0.1, math.sin(t)), reg, (1.0, 0.86, 0.58) if reg == "estuco" else BLANCO, uv)


def hacer_esquina():
    """Esquina con un arco hacia la plaza (-Z), otro al costado (+X) y pilastra de sillar entre los dos."""
    m = Malla()
    W = LARGO / 2
    E = FONDO / 2
    c = -E + W  # centro del arco frontal; el lateral es su simétrico respecto a la diagonal
    corte = E - PILASTRA
    arco(m, Marco(c), -W, corte - c, (True, False))
    arco(m, Marco(-c, True), -(corte - c), W, (False, True))
    muro_locales(m, -E, E, "puerta", 1.4)
    corredor(m, -E, E, 5, True)
    # Pilastra de sillar con basa, remate y pirámide.
    s = 0.07
    a, b = E - PILASTRA, E + s
    Y = lambda v: v + Y0
    uvs = [(0, 0), (0.68, 0), (0.68, 1), (0, 1)]
    for y0, y1 in ((0, PRETIL),):
        for pts, h in (([(a, Y(y0), -b), (b, Y(y0), -b), (b, Y(y1), -b), (a, Y(y1), -b)], (0, 0, -1)), ([(b, Y(y0), -a), (b, Y(y0), -b), (b, Y(y1), -b), (b, Y(y1), -a)], (1, 0, 0)),
                       ([(a, Y(y0), -a), (a, Y(y0), -b), (a, Y(y1), -b), (a, Y(y1), -a)], (-1, 0, 0)), ([(a, Y(y0), -a), (b, Y(y0), -a), (b, Y(y1), -a), (a, Y(y1), -a)], (0, 0, 1))):
            m.cara(pts, h, "sillar", uv=uvs)
    m.caja((a - 0.02, Y(0), -b - 0.03), (b + 0.03, Y(0.55), -a + 0.02), "sillar", caras="xXYzZ")
    v = 0.16
    m.caja((a - 0.05, Y(PRETIL), -b - v), (b + v, Y(PRETIL + 0.3), -a + 0.05), "cantera")
    m.caja((a, Y(PRETIL + 0.3), -b), (b, Y(PRETIL + 1.0), -a), "sillar", caras="xXzZ")
    cx, y0, y1 = (a + b) / 2, Y(PRETIL + 1.0), Y(PRETIL + 1.35)
    g = 0.06
    q = [(a - g, y0, -b - g), (b + g, y0, -b - g), (b + g, y0, -a + g), (a - g, y0, -a + g)]
    m.cara(q, (0, -1, 0), "cantera")
    for i, h in enumerate(((0, 0.5, -1), (1, 0.5, 0), (0, 0.5, 1), (-1, 0.5, 0))):
        m.cara([q[i], q[(i + 1) % 4], (cx, y1, -cx)], h, "cantera")
    farol(m, cx, -b, Y(3.2))
    # Canto del muro de los locales: cierra la junta con el predio hasta el remate.
    alto, tramos = Y(REMATE - 0.04) + 0.35, 3
    for k in range(tramos):  # en paños, para no estirar la textura a todo lo alto
        ya, yb = (-0.35 + alto * t / tramos for t in (k, k + 1))
        m.cara([(E, ya, FA), (E, ya, FA + 0.4), (E, yb, FA + 0.4), (E, yb, FA)], (1, 0, 0), "cantera")
    m.cara([(E, Y(REMATE - 0.35), FA), (E, Y(REMATE - 0.14), FA - 0.18), (E, Y(REMATE - 0.04), FA - 0.18), (E, Y(REMATE - 0.04), FA)], (1, 0, 0), "cantera")
    return m


# ==================================================================== colisión
def solido(m, planta, y0, y1, tapas=True):
    """Prisma convexo de planta (x, z)."""
    cx, cz = np.mean(planta, 0)
    for (ax, az), (bx, bz) in zip(planta, planta[1:] + planta[:1]):
        m.cara([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], ((ax + bx) / 2 - cx, 0, (az + bz) / 2 - cz), "hierro")
    if tapas:
        m.cara([(x, y1, z) for x, z in planta], (0, 1, 0), "hierro")
        m.cara([(x, y0, z) for x, z in planta], (0, -1, 0), "hierro")


def col_columna(m, f, u0, s):
    """Media columna ochavada: la cápsula resbala por el chaflán en vez de engancharse."""
    r, k, e = 0.26, 0.11, MURO / 2
    q = [(0, e - r), (k, e - r), (r, e - k), (r, e + k), (k, e + r), (0, e + r)]
    solido(m, [(f(u0 + s * u, 0, d)[0], f(u0 + s * u, 0, d)[2]) for u, d in q], -0.3, IMPOSTA + Y0, False)


def col_comun(m, x0, x1, esquina, puerta=0.0):
    E, Y = FONDO / 2, lambda v: v + Y0
    z0 = FR - VUELO
    xf = x1 + VUELO if esquina else x1
    dx = RAMPA + 0.2 if esquina else 0
    baja = -0.2 / RAMPA * ANDEN  # la rampa sigue bajo la banqueta: sin canto al subir
    m.cara([(x0, ANDEN, z0), (xf, ANDEN, z0), (xf, ANDEN, FA), (x0, ANDEN, FA)], (0, 1, 0), "hierro")
    zr = z0 - RAMPA - 0.2
    m.cara([(x0, ANDEN, z0), (xf, ANDEN, z0), (xf + dx, baja, zr), (x0, baja, zr)], (0, 1, 0), "hierro")
    if esquina:
        m.cara([(xf, ANDEN, z0), (xf, ANDEN, FA), (xf + dx, baja, FA), (xf + dx, baja, zr)], (0, 1, 0), "hierro")
    # Techo y terraza, muro de los locales liso (sin huecos donde atorarse) y pretil.
    solido(m, [(x0, FR), (x1, FR), (x1, FA), (x0, FA)], Y(CIELO), Y(TERRAZA))
    muro = lambda a, b, y0, y1: solido(m, [(a, FA), (b, FA), (b, FA + 0.4), (a, FA + 0.4)], y0, y1)
    if puerta:
        muro(x0, -puerta / 2, -0.3, Y(REMATE))
        muro(puerta / 2, x1, -0.3, Y(REMATE))
        muro(-puerta / 2, puerta / 2, Y(2.8), Y(REMATE))
        m.cara([(-puerta / 2, ANDEN, FA), (puerta / 2, ANDEN, FA), (puerta / 2, ANDEN, FA + 0.4), (-puerta / 2, ANDEN, FA + 0.4)], (0, 1, 0), "hierro")
    else:
        muro(x0, x1, -0.3, Y(REMATE))
    solido(m, [(x0, FR), (x1, FR), (x1, FR + MURO), (x0, FR + MURO)], Y(IMPOSTA + R), Y(PRETIL + 0.2))


def colision_tramo(puerta=0.0):
    m = Malla()
    W = LARGO / 2
    col_comun(m, -W, W, False, puerta)
    for s in (-1, 1):
        col_columna(m, Marco(0.0), s * W, -s)
    return m


def colision_esquina():
    m = Malla()
    E, W = FONDO / 2, LARGO / 2
    col_comun(m, -E, E, True)
    solido(m, [(E - MURO, -E), (E, -E), (E, E), (E - MURO, E)], IMPOSTA + R + Y0, PRETIL + 0.2 + Y0)
    col_columna(m, Marco(-E + W), -W, 1)
    col_columna(m, Marco(E - W, True), W, -1)
    a, b, k = E - PILASTRA - 0.02, E + 0.1, 0.1
    solido(m, [(a, -b + k), (a + k, -b), (b - k, -b), (b, -b + k), (b, -a - k), (b - k, -a), (a + k, -a), (a, -a - k)], -0.3, PRETIL + 1.2 + Y0)
    return m


# ==================================================================== exportación
def crear_material(imagenes):
    mat = bpy.data.materials.new("PortalesAtlas")
    if hasattr(mat, "use_nodes") and not mat.node_tree:
        mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(k for k in n if k.type == "BSDF_PRINCIPLED")
    tex = []
    for img in imagenes:
        t = n.new("ShaderNodeTexImage")
        t.image = img
        tex.append(t)
    vc = n.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    mul = n.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    l.new(tex[0].outputs[0], mul.inputs[6])
    l.new(vc.outputs[0], mul.inputs[7])
    l.new(mul.outputs[2], bsdf.inputs["Base Color"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex[1].outputs[0], nm.inputs["Color"])
    l.new(nm.outputs[0], bsdf.inputs["Normal"])
    sep = n.new("ShaderNodeSeparateColor")
    l.new(tex[2].outputs[0], sep.inputs[0])
    l.new(sep.outputs[1], bsdf.inputs["Roughness"])
    l.new(sep.outputs[2], bsdf.inputs["Metallic"])
    return mat


def exportar(archivo, nombre, crear, colision, material, espejo=False):
    global LEJOS
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    mallas = []
    for LEJOS in (False, True):
        mallas.append(crear())
    LEJOS = False
    if espejo:
        for m in (*mallas, colision):
            m.espejo()
    ob = mallas[0].objeto(nombre, material)
    lejos = mallas[1].objeto(nombre + "Lejos", material)
    col = colision.objeto(nombre + "Colision-colonly")
    tris, tcol = len(ob.data.polygons), len(col.data.polygons)
    assert tris < MAX_TRIS, f"{archivo}: {tris} triángulos"
    bpy.ops.export_scene.gltf(filepath=os.path.join(SALIDA, archivo + ".glb"), export_format="GLB", export_yup=True, export_apply=True,
                              export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_image_format="JPEG", export_jpeg_quality=85)
    q = np.array([v.co for v in ob.data.vertices])
    print(f"KIT {archivo}: {tris} triángulos, {len(lejos.data.polygons)} de lejos, {tcol} de colisión, caja (Blender) {q.min(0).round(2)} a {q.max(0).round(2)}")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(SALIDA, exist_ok=True)
    material = crear_material(hornear_atlas())
    exportar("portal_modulo_tramo", "PortalTramo", lambda: hacer_tramo("puerta", 1.4), colision_tramo(), material)
    exportar("portal_modulo_tramo_cortina", "PortalTramoCortina", lambda: hacer_tramo("cortina", 2.2), colision_tramo(), material)
    exportar("portal_modulo_tramo_tienda", "PortalTramoTienda", lambda: hacer_tramo(None, 2.2), colision_tramo(2.2), material)
    exportar("portal_modulo_esquina", "PortalEsquina", hacer_esquina, colision_esquina(), material)
    exportar("portal_modulo_esquina_espejo", "PortalEsquinaEspejo", hacer_esquina, colision_esquina(), material, True)


if __name__ == "__main__":
    main()
