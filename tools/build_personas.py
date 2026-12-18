"""Personas del juego: cuerpo realista con esqueleto y ropa en prendas separadas.

    Blender -b tools/personas/cuerpos_base.blend --python tools/build_personas.py -- male|female [hornear]

Parte de los cuerpos CC0 de Blender Studio (Dan Ulrich). Escribe assets/models/people/persona_<sexo>.glb
y, con "hornear", persona_<sexo>_normal.png (detalle del esculpido, multires nivel 3).
Prendas (cada una es una malla con el mismo esqueleto; las combina HumanoidBody):
  Piel, Ojos, Playera, Camisa (manga larga), Pantalon, Zapatos, Pelo, Gorra.
Colores de vértice: Piel R = labios, G = ceja y barba, B = cavidad. Prendas R = pliegues (oclusión),
G = costura o suela. Pelo A = capa (0 raíz, 1 punta).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
SEXO = ARGS[0]
HOMBRE = SEXO == "male"
OUT = os.path.abspath("assets/models/people")
os.makedirs(OUT, exist_ok=True)

base = bpy.data.objects.get(f"GEO-body_{SEXO}_realistic")
ojos = [o for o in bpy.data.objects if o.name.startswith(f"GEO-body_{SEXO}_realistic.eye")]
esc = bpy.context.scene or bpy.data.scenes[0]
for o in [base] + ojos:
    if o.name not in esc.collection.all_objects:
        esc.collection.objects.link(o)


def activo(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


# ---------------------------------------------------------------- normales del esculpido
if "hornear" in ARGS:
    esc.render.engine = "CYCLES"
    esc.cycles.samples = 1
    img = bpy.data.images.new("n", 2048, 2048)
    img.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("bake")
    mat.use_nodes = True
    nodo = mat.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.image = img
    mat.node_tree.nodes.active = nodo
    base.data.materials.clear()
    base.data.materials.append(mat)
    md = base.modifiers[0]
    md.levels = 0
    md.render_levels = 3
    activo(base)
    b = esc.render.bake
    b.use_multires = True
    b.type = "NORMALS"
    b.margin = 8
    bpy.ops.object.bake_image()
    img.filepath_raw = os.path.join(OUT, f"persona_{SEXO}_normal.png")
    img.file_format = "PNG"
    img.save()
    base.data.materials.clear()
    print("HORNEADO", img.filepath_raw)

# ---------------------------------------------------------------- al origen, frente hacia +Y (Godot -Z)
base.modifiers.clear()
bpy.context.view_layer.update()  # si no, los ojos (hijos) conservan una matriz sin calcular
origen = base.matrix_world.translation.copy()
GIRO = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-origen)
for o in ojos + [base]:
    m = GIRO @ o.matrix_world
    o.parent = None
    o.data.transform(m)
    o.matrix_world = Matrix.Identity(4)
ALTO = max(v.co.z for v in base.data.vertices)
P = np.array([v.co[:] for v in base.data.vertices])


# ---------------------------------------------------------------- articulaciones por secciones
def cortes(z, lado, brazo):
    """Centro de la sección de pierna o brazo a la altura z (lado = signo de x)."""
    q = P[(np.abs(P[:, 2] - z) < 0.02) & (P[:, 0] * lado > 0)]
    x = np.sort(np.abs(q[:, 0]))
    huecos = np.diff(x)
    k = int(np.argmax(huecos))
    corte = (x[k] + x[k + 1]) / 2 if huecos[k] > 0.015 else (1e9 if not brazo else 0)
    s = q[np.abs(q[:, 0]) > corte] if brazo else q[np.abs(q[:, 0]) < corte]
    return Vector(((s[:, 0].min() + s[:, 0].max()) / 2, (s[:, 1].min() + s[:, 1].max()) / 2, z))


k = ALTO / 1.69
Z = dict(cadera=0.885, rodilla=0.475, tobillo=0.085, hombro=1.375, codo=1.075, muneca=0.845, nudillo=0.765) if HOMBRE else \
    dict(cadera=0.865, rodilla=0.465, tobillo=0.08, hombro=1.335, codo=1.04, muneca=0.80, nudillo=0.725)
J = {}
for s, l in ((1, "R"), (-1, "L")):
    J["cadera" + l] = Vector((0.092 * s if HOMBRE else 0.09 * s, 0.0, Z["cadera"]))
    J["rodilla" + l] = cortes(Z["rodilla"], s, False)
    J["tobillo" + l] = cortes(0.11, s, False)
    J["tobillo" + l].z = Z["tobillo"]
    J["codo" + l] = cortes(Z["codo"], s, True)
    J["muneca" + l] = cortes(Z["muneca"], s, True)
    J["nudillo" + l] = cortes(Z["nudillo"], s, True)
    punta = max((p for p in P if p[0] * s > 0.3), key=lambda p: -p[2])
    J["dedos" + l] = Vector(punta)
    J["hombro" + l] = Vector((0.172 * s if HOMBRE else 0.15 * s, -0.03, Z["hombro"]))
    pie = P[(P[:, 2] < 0.05) & (P[:, 0] * s > 0)]
    i, j = np.argmin(pie[:, 1]), np.argmax(pie[:, 1])
    J["talon" + l], J["puntera" + l] = Vector(pie[i]), Vector(pie[j])
J["pelvis"] = Vector((0, 0.01, Z["cadera"] + 0.05))
J["cintura"] = Vector((0, 0.01, 1.08 * k))
J["pecho"] = Vector((0, -0.01, 1.22 * k))
J["cuello"] = Vector((0, -0.02, (1.435 if HOMBRE else 1.385)))
J["cabeza"] = Vector((0, 0.02, (1.505 if HOMBRE else 1.455)))
print("JUNTAS", {a: [round(c, 3) for c in b] for a, b in J.items() if not a.endswith("L")})

arm = bpy.data.armatures.new("Esqueleto")
esq = bpy.data.objects.new("Esqueleto", arm)
esc.collection.objects.link(esq)
activo(esq)
bpy.ops.object.mode_set(mode="EDIT")


def hueso(n, a, b, padre=None):
    e = arm.edit_bones.new(n)
    e.head, e.tail = a, b
    e.parent = arm.edit_bones.get(padre) if padre else None


hueso("Hips", J["pelvis"], J["cintura"])
hueso("Spine", J["cintura"], J["pecho"], "Hips")
hueso("Chest", J["pecho"], J["cuello"], "Spine")
hueso("Neck", J["cuello"], J["cabeza"], "Chest")
hueso("Head", J["cabeza"], Vector((0, 0.02, ALTO)), "Neck")
for l in "RL":
    hueso("UpperArm" + l, J["hombro" + l], J["codo" + l], "Chest")
    hueso("LowerArm" + l, J["codo" + l], J["muneca" + l], "UpperArm" + l)
    hueso("Hand" + l, J["muneca" + l], J["nudillo" + l], "LowerArm" + l)
    hueso("Fingers" + l, J["nudillo" + l], J["dedos" + l], "Hand" + l)
    hueso("UpperLeg" + l, J["cadera" + l], J["rodilla" + l], "Hips")
    hueso("LowerLeg" + l, J["rodilla" + l], J["tobillo" + l], "UpperLeg" + l)
    p = J["puntera" + l].copy()
    p.z = 0.03
    hueso("Foot" + l, J["tobillo" + l], p, "LowerLeg" + l)
bpy.ops.object.mode_set(mode="OBJECT")

activo(base)
esq.select_set(True)
bpy.context.view_layer.objects.active = esq
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
HUESOS = [b.name for b in arm.bones]
GI = {g.index: g.name for g in base.vertex_groups}
W = np.zeros((len(P), len(HUESOS)))
for v in base.data.vertices:
    for g in v.groups:
        W[v.index, HUESOS.index(GI[g.group])] = g.weight
sin = int((W.sum(1) < 1e-4).sum())
W /= np.maximum(W.sum(1), 1e-6)[:, None]
print("PESOS sin asignar:", sin)
H = {n: i for i, n in enumerate(HUESOS)}


def peso(*ns):
    return sum(W[:, H[n]] for n in ns)


ARBOL = BVHTree.FromObject(base, bpy.context.evaluated_depsgraph_get())
CARAS = [tuple(p.vertices) for p in base.data.polygons]
UVB = base.data.uv_layers[0].data
UVC = [[UVB[i].uv.copy() for i in p.loop_indices] for p in base.data.polygons]
NB = np.array([v.normal[:] for v in base.data.vertices])


# ---------------------------------------------------------------- utilidades de malla
class Pieza:
    """Malla con pesos propios (no hay que repetir el cálculo de calor)."""

    def __init__(self, v, caras, w, uv=None, col=None):
        self.v, self.c, self.w = np.array(v, float), [tuple(c) for c in caras], np.array(w, float)
        self.uv = uv
        self.col = np.ones((len(self.v), 4)) if col is None else np.array(col, float)

    def vecinos(self):
        ar = {tuple(sorted((c[i], c[(i + 1) % len(c)]))) for c in self.c for i in range(len(c))}
        return np.array(sorted(ar))

    def borde(self):
        n = {}
        for c in self.c:
            for i in range(len(c)):
                a = (c[i], c[(i + 1) % len(c)])
                n.setdefault(tuple(sorted(a)), []).append(a)
        return [v[0] for v in n.values() if len(v) == 1]

    def normales(self):
        N = np.zeros_like(self.v)
        for c in self.c:
            p = self.v[list(c)]
            m = np.cross(p[1] - p[0], p[2] - p[0]) if len(c) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
            for i in c:
                N[i] += m
        return N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]

    def suavizar(self, veces, f=0.5, fijo=None):
        e = self.vecinos()
        for _ in range(veces):
            s = np.zeros_like(self.v)
            n = np.zeros(len(self.v))
            for a, b in ((0, 1), (1, 0)):
                np.add.at(s, e[:, a], self.v[e[:, b]])
                np.add.at(n, e[:, a], 1)
            m = s / np.maximum(n, 1)[:, None] - self.v
            if fijo is not None:
                m *= (1 - fijo)[:, None]
            self.v += m * f

    def alisar_borde(self, veces=40):
        """Suaviza cada borde como una curva y relaja la tela de alrededor (sin dientes de sierra)."""
        bor = self.borde()
        sig, ant = {a: b for a, b in bor}, {b: a for a, b in bor}
        idx = np.array([i for i in sig if i in ant])
        s, a = np.array([sig[i] for i in idx]), np.array([ant[i] for i in idx])
        for _ in range(veces):
            self.v[idx] += ((self.v[s] + self.v[a]) / 2 - self.v[idx]) * 0.5
        fijo = np.zeros(len(self.v))
        fijo[idx] = 1
        self.suavizar(4, 0.4, fijo)

    def subdividir(self):
        """Un nivel Catmull-Clark (bmesh no interpola pesos: se hace aquí, lineal + suavizado)."""
        medio, v, w, col = {}, list(self.v), list(self.w), list(self.col)

        def m(a, b):
            q = (min(a, b), max(a, b))
            if q not in medio:
                medio[q] = len(v)
                v.append((self.v[a] + self.v[b]) / 2)
                w.append((self.w[a] + self.w[b]) / 2)
                col.append((self.col[a] + self.col[b]) / 2)
            return medio[q]
        caras = []
        for c in self.c:
            k0 = len(v)
            i = list(c)
            v.append(self.v[i].mean(0))
            w.append(self.w[i].mean(0))
            col.append(self.col[i].mean(0))
            for j in range(len(c)):
                caras.append((c[j], m(c[j], c[(j + 1) % len(c)]), k0, m(c[j - 1], c[j])))
        self.v, self.w, self.col, self.c, self.uv = np.array(v), np.array(w), np.array(col), caras, None
        b = np.zeros(len(self.v))
        for a in self.borde():
            b[list(a)] = 1
        self.suavizar(1, 0.5, b)

    def dobladillo(self, grueso=0.006, hondo=0.016):
        """Vuelve el borde hacia dentro: la prenda tiene grosor y no se ve papel."""
        N = self.normales()
        bor = self.borde()
        idx = sorted({i for a in bor for i in a})
        mapa1 = {i: len(self.v) + j for j, i in enumerate(idx)}
        mapa2 = {i: len(self.v) + len(idx) + j for j, i in enumerate(idx)}
        cen = self.v.mean(0)
        dentro = {i: np.zeros(3) for i in idx}
        e = self.vecinos()
        sb = set(idx)
        for a, b in e:  # dirección hacia el interior de la prenda
            if a in sb and b not in sb:
                dentro[a] += self.v[b] - self.v[a]
            if b in sb and a not in sb:
                dentro[b] += self.v[a] - self.v[b]
        v1, v2 = [], []
        for i in idx:
            d = dentro[i] / max(np.linalg.norm(dentro[i]), 1e-9)
            v1.append(self.v[i] - N[i] * grueso)
            v2.append(self.v[i] - N[i] * grueso * 1.2 + d * hondo)
        self.v = np.vstack([self.v, v1, v2])
        self.w = np.vstack([self.w, self.w[idx], self.w[idx]])
        osc = self.col[idx].copy()
        osc[:, 0] *= 0.35
        self.col = np.vstack([self.col, self.col[idx] * [0.7, 1, 1, 1], osc])
        for a, b in bor:
            self.c.append((b, a, mapa1[a], mapa1[b]))
            self.c.append((mapa1[b], mapa1[a], mapa2[a], mapa2[b]))

    def objeto(self, nombre, uv_fn=None):
        me = bpy.data.meshes.new(nombre)
        me.from_pydata([tuple(p) for p in self.v], [], self.c)
        me.update()
        capa = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            uvs = self.uv[p.index] if self.uv is not None else uv_fn(p)
            for li, u in zip(p.loop_indices, uvs):
                capa.data[li].uv = u
            p.use_smooth = True
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", self.col.astype(np.float32).ravel())
        o = bpy.data.objects.new(nombre, me)
        esc.collection.objects.link(o)
        for n in HUESOS:
            o.vertex_groups.new(name=n)
        for i, f in enumerate(self.w):
            orden = np.argsort(-f)[:4]
            t = f[orden].sum()
            for j in orden:
                if f[j] > 0.004:
                    o.vertex_groups[int(j)].add([i], float(f[j] / t), "REPLACE")
        o.parent = esq
        md = o.modifiers.new("a", "ARMATURE")
        md.object = esq
        mat = bpy.data.materials.new(nombre)
        me.materials.append(mat)
        print("PIEZA", nombre, len(self.v), "vértices")
        return o


def recortar(mascara):
    """Trozo del cuerpo: caras con todos los vértices dentro de la máscara."""
    c = [i for i, f in enumerate(CARAS) if all(mascara[j] for j in f)]
    us = sorted({j for i in c for j in CARAS[i]})
    m = {j: n for n, j in enumerate(us)}
    q = Pieza(P[us], [[m[j] for j in CARAS[i]] for i in c], W[us], [UVC[i] for i in c])
    q.us = us
    return q


def caida(q, sel, eje, z0, z1, pierde, sectores=48, tensa=1):
    """Tela que cuelga: cada sección mide al menos lo que la de encima menos `pierde` por metro."""
    paso = 0.012
    zs = np.arange(z1, z0, -paso)
    act = np.zeros(sectores)
    prev = None
    v = q.v
    ids = np.where(sel)[0]
    ax = np.array([eje(z) for z in v[ids, 2]])
    d = v[ids, :2] - ax
    r = np.hypot(d[:, 0], d[:, 1])
    th = np.arctan2(d[:, 1], d[:, 0])
    s = ((th / (2 * np.pi) + 0.5) * sectores)
    si = np.floor(s).astype(int) % sectores
    nuevo = r.copy()
    for z in zs:
        m = (v[ids, 2] <= z) & (v[ids, 2] > z - paso)
        cap = np.zeros(sectores)
        np.maximum.at(cap, si[m], r[m])
        act = np.maximum(cap, act - pierde * paso)
        act = np.maximum(act, (np.roll(act, 1) + np.roll(act, -1)) / 2 * 0.985)
        # Tela tensa: salva los huecos en línea recta (no se mete entre los glúteos ni en la espalda).
        for k1 in range(2, tensa + 1):
            act = np.maximum(act, (np.roll(act, k1) + np.roll(act, -k1)) / 2 * math.cos(2 * math.pi * k1 / sectores))
        f = s[m] - 0.5
        i0 = np.floor(f).astype(int)
        t = f - i0
        obj = act[i0 % sectores] * (1 - t) + act[(i0 + 1) % sectores] * t
        nuevo[m] = np.maximum(r[m], obj)
    q.v[ids, :2] = ax + d * (nuevo / np.maximum(r, 1e-6))[:, None]


def pliegues(q, focos, amp=0.005, escala=(18, 18, 46), general=0.0018):
    """Arrugas: ruido estirado, más fuerte cerca de los focos (codos, cintura, rodillas)."""
    N = q.normales()
    for i, p in enumerate(q.v):
        n = noise.noise(Vector((p[0] * escala[0], p[1] * escala[1], p[2] * escala[2] + p[0] * 30)))
        n2 = noise.noise(Vector((p[0] * 9 + 5, p[1] * 9, p[2] * 14 + p[0] * 12)))
        a = general * 2
        for c, rad in focos:
            a += amp * math.exp(-((np.linalg.norm(p - np.array(c))) / rad) ** 2)
        h = n * 0.7 + n2 * 0.6
        q.v[i] = p + N[i] * h * a
        q.col[i, 0] = np.clip(0.86 + h * 0.55 * min(1.0, a / 0.005), 0.35, 1.0)


def separar(q, minimo):
    """Empuja fuera lo que quede a menos de `minimo` de la piel."""
    for i, p in enumerate(q.v):
        co, no, _, dist = ARBOL.find_nearest(Vector(p))
        if co is None:
            continue
        d = (Vector(p) - co).dot(no)
        if d < minimo:
            q.v[i] = np.array(Vector(p) + no * (minimo - d))


def cenir(q, maximo, sel):
    """Pega a la piel lo que pase de `maximo` (la pretina va por dentro de la playera)."""
    for i in np.where(sel)[0]:
        p = Vector(q.v[i])
        co, no, _, _ = ARBOL.find_nearest(p)
        d = (p - co).dot(no)
        if d > maximo:
            q.v[i] = np.array(p - no * (d - maximo))


def uv_cilindro(metros=1.0):
    """UV en metros alrededor del hueso dominante de cada cara (sin salto en la costura)."""
    def fn(poly):
        me = poly.id_data
        pts = [me.vertices[i].co for i in poly.vertices]
        c = sum(pts, Vector()) / len(pts)
        brazo = abs(c.x) > (0.215 if HOMBRE else 0.185) and c.z > 0.7
        if brazo:
            l = "R" if c.x > 0 else "L"
            a, b = J["hombro" + l], J["muneca" + l]
            r = 0.055
        elif c.z < Z["cadera"] - 0.04:
            l = "R" if c.x > 0 else "L"
            a, b = J["cadera" + l], J["tobillo" + l]
            r = 0.08
        else:
            a, b, r = Vector((0, 0, 1.5)), Vector((0, 0, 0)), 0.16
        d = (b - a).normalized()
        x = d.cross(Vector((0, 1, 0))).normalized()
        y = x.cross(d)
        uv = []
        for p in pts:
            q = p - a
            uv.append([math.atan2(q.dot(y), q.dot(x)), q.dot(d)])
        for u in uv[1:]:
            while u[0] - uv[0][0] > math.pi:
                u[0] -= 2 * math.pi
            while u[0] - uv[0][0] < -math.pi:
                u[0] += 2 * math.pi
        return [(u[0] * r / metros, u[1] / metros) for u in uv]
    return fn


# ---------------------------------------------------------------- prendas
z = P[:, 2]
brazo_sup = peso("UpperArmR", "UpperArmL")
antebrazo = peso("LowerArmR", "LowerArmL")
mano = peso("HandR", "HandL", "FingersR", "FingersL")
cabeza = peso("Head") + peso("Neck")


def largo_brazo():
    """0 en el hombro, 1 en el codo, 2 en la muñeca."""
    t = np.zeros(len(P))
    for l in "RL":
        a, b, c = (np.array(J[n + l]) for n in ("hombro", "codo", "muneca"))
        m = (P[:, 0] > 0) == (l == "R")
        u = ((P - a) @ (b - a)) / ((b - a) @ (b - a))
        w2 = 1 + ((P - b) @ (c - b)) / ((c - b) @ (c - b))
        t = np.where(m, np.where(u < 1, u, np.maximum(w2, 1)), t)
    return t


LB = largo_brazo()
es_brazo = (brazo_sup + antebrazo + mano) > 0.5
cuello_z = J["cuello"].z
# Cuello redondo: más bajo por delante que por la nuca.
escote = z < cuello_z - 0.012 - 0.030 * np.clip(P[:, 1] / 0.08, -0.4, 1.0) + 0.10 * np.clip((np.abs(P[:, 0]) - 0.05), 0, 0.1) * 0
bajo = Z["cadera"] - (0.035 if HOMBRE else -0.035)


def torso(manga, holgura, bajo_z, entalle):
    m = escote & (z > bajo_z) & ~(es_brazo & (LB > manga)) & (mano < 0.3) & (cabeza < 0.72)
    q = recortar(m)
    b = np.zeros(len(q.v))
    for a in q.borde():
        b[list(a)] = 0.75
    q.suavizar(10 if HOMBRE else 7, 0.5, b)
    q.v += q.normales() * holgura
    br = np.array([es_brazo[i] for i in q.us])
    lejos = np.abs(q.v[:, 0]) < (0.205 if HOMBRE else 0.18)
    caida(q, ~br & lejos & (q.v[:, 2] < Z["hombro"] - 0.09), lambda h: np.array([0, 0.005]), bajo_z - 0.03, Z["hombro"] - 0.08, entalle, tensa=9)
    q.suavizar(4, 0.5, b * 0.6)
    # Costura recta: el bajo y las mangas no siguen los dientes de la malla del cuerpo.
    bor = {i for a in q.borde() for i in a}
    for i in bor:
        if q.v[i, 2] < bajo_z + 0.06 and abs(q.v[i, 0]) < 0.24:
            q.v[i, 2] = bajo_z
    q.alisar_borde()
    q.subdividir()
    focos = [(J["cintura"], 0.16), (J["hombroR"], 0.09), (J["hombroL"], 0.09)]
    if manga > 1:
        focos += [(J["codoR"], 0.09), (J["codoL"], 0.09), (J["munecaR"], 0.06), (J["munecaL"], 0.06)]
    pliegues(q, focos)
    separar(q, 0.011)
    q.suavizar(1, 0.4, np.isin(np.arange(len(q.v)), list({i for a in q.borde() for i in a})).astype(float))
    q.subdividir() if manga < 1 and False else None
    # separar() marca de nuevo el cuerpo: se vuelve a tensar la tela del tronco.
    br = q.w[:, [H[n] for n in ("UpperArmR", "UpperArmL", "LowerArmR", "LowerArmL")]].sum(1) > 0.45
    caida(q, ~br & (np.abs(q.v[:, 0]) < (0.205 if HOMBRE else 0.18)) & (q.v[:, 2] < Z["hombro"] - 0.09), lambda h: np.array([0, 0.005]),
          bajo_z - 0.03, Z["hombro"] - 0.08, entalle, tensa=9)
    for i in {i for a in q.borde() for i in a}:
        if q.v[i, 2] < bajo_z + 0.05 and abs(q.v[i, 0]) < 0.24 and not br[i]:
            q.v[i, 2] = bajo_z
    # Puños, bajo y cuello marcados con costura.
    bor = list({i for a in q.borde() for i in a})
    B = q.v[bor]
    for i, p in enumerate(q.v):
        q.col[i, 1] = 1.0 if np.min(np.linalg.norm(B - p, axis=1)) < 0.017 else 0.0
    q.dobladillo()
    return q


playera = torso(0.62, 0.013 if HOMBRE else 0.009, bajo, 0.10 if HOMBRE else 0.42)
playera.objeto("Playera", uv_cilindro())
camisa = torso(1.93, 0.014 if HOMBRE else 0.010, bajo - 0.01, 0.16 if HOMBRE else 0.42)
camisa.objeto("Camisa", uv_cilindro())


def pantalon():
    arriba = Z["cadera"] + 0.10
    m = (z < arriba) & (z > 0.045) & ((brazo_sup + antebrazo + mano) < 0.2) & (peso("FootR", "FootL") < 0.75)
    q = recortar(m)
    b = np.zeros(len(q.v))
    for a in q.borde():
        b[list(a)] = 0.6
    q.suavizar(8, 0.5, b)
    q.v += q.normales() * np.where(q.v[:, 2] > bajo - 0.01, 0.003, 0.0075)[:, None]
    for s, l in ((1, "R"), (-1, "L")):
        ca, ro, to = J["cadera" + l], J["rodilla" + l], J["tobillo" + l]

        def eje(h, ca=ca, ro=ro, to=to):
            a, c = (ca, ro) if h > ro.z else (ro, to)
            t = np.clip((a.z - h) / (a.z - c.z), 0, 1.1)
            return np.array([a.x + (c.x - a.x) * t, a.y + (c.y - a.y) * t])
        caida(q, (q.v[:, 0] * s > 0.004) & (q.v[:, 2] < Z["cadera"] - 0.12), eje, 0.0, Z["cadera"] - 0.11, 0.085 if HOMBRE else 0.10)
    q.suavizar(3, 0.5, b)
    for i in {i for a in q.borde() for i in a}:
        q.v[i, 2] = 0.052 if q.v[i, 2] < 0.3 else arriba
    q.alisar_borde(12)
    q.subdividir()
    pliegues(q, [(J["rodillaR"], 0.10), (J["rodillaL"], 0.10), (J["tobilloR"] + Vector((0, 0, .06)), 0.11), (J["tobilloL"] + Vector((0, 0, .06)), 0.11),
                 (Vector((0, 0.08, Z["cadera"] - 0.07)), 0.10)], 0.006)
    separar(q, 0.003)
    cenir(q, 0.0035, q.v[:, 2] > bajo - 0.02)
    for i, p in enumerate(q.v):
        g = 0.0
        if p[2] > arriba - 0.035 or p[2] < 0.052 + 0.018:
            g = 1.0
        q.col[i, 1] = g
    q.dobladillo()
    return q


pantalon().objeto("Pantalon", uv_cilindro())


def zapato(l):
    """Tenis por secciones: suela recta de goma y empeine que sube hacia el tobillo."""
    a, b = J["talon" + l].copy(), J["puntera" + l].copy()
    a.z = b.z = 0
    d = (b - a).normalized()
    largo = (b - a).length + 0.022
    a -= d * 0.010
    x = Vector((d.y, -d.x, 0))
    to = J["tobillo" + l]
    NS, NR = 22, 20
    v, col = [], []
    for i in range(NS):
        t = i / (NS - 1)
        punta = math.sqrt(max(0.0, 1 - max(0, (t - 0.80) / 0.20) ** 2.4))
        tac = math.sqrt(max(0.0, 1 - max(0, (0.12 - t) / 0.12) ** 2.4))
        an = (0.037 + 0.011 * math.sin(min(1, t / 0.75) * math.pi * 0.5 + 0.0) * (1 if t > .3 else t / .3)) * max(punta * tac, 0.03)
        alto = np.interp(t, [0, 0.08, 0.30, 0.42, 0.62, 0.85, 1], [0.080, 0.092, 0.094, 0.082, 0.062, 0.050, 0.028])
        c = a + d * (largo * t)
        c += x * ((to - a).dot(x) * max(0, 1 - abs(t - 0.28) / 0.5) * 0.55)
        sube = 0.010 * max(0, (t - 0.78) / 0.22) ** 2
        for j in range(NR):
            f = 2 * math.pi * j / NR
            cx, cz = math.cos(f), math.sin(f)
            if cz <= 0.05:   # suela: canto vertical y base plana
                px = an * 1.07 * (math.copysign(min(1, abs(cx) * 1.35), cx))
                pz = 0.0 if cz < -0.35 else 0.024
                v.append(c + x * px + Vector((0, 0, pz + sube)))
                col.append((0.9, 1, 0, 1))
            else:
                px = an * math.copysign(abs(cx) ** 0.75, cx) * (1 - 0.18 * cz)
                pz = 0.026 + (alto - 0.026) * cz ** 0.8
                v.append(c + x * px + Vector((0, 0, pz + sube)))
                col.append((0.75 + 0.25 * cz, 0, 0, 1))
    caras = [(i * NR + j, i * NR + (j + 1) % NR, (i + 1) * NR + (j + 1) % NR, (i + 1) * NR + j) for i in range(NS - 1) for j in range(NR)]
    caras += [tuple(range(NR))[::-1], tuple((NS - 1) * NR + j for j in range(NR))]
    w = np.zeros((len(v), len(HUESOS)))
    w[:, H["Foot" + l]] = 1
    return v, caras, w, col


v, c, w, col = zapato("R")
v2, c2, w2, col2 = zapato("L")
n = len(v)
zap = Pieza(v + v2, list(c) + [[i + n for i in f] for f in c2], np.vstack([w, w2]), None, np.vstack([col, col2]))
bm = bmesh.new()
oz = zap.objeto("Zapatos", uv_cilindro())
bm.from_mesh(oz.data)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(oz.data)
bm.free()

# ---------------------------------------------------------------- cabeza: ojos de referencia, pelo y gorra
OJO = sum((Vector(v.co) for o in ojos for v in o.data.vertices), Vector()) / sum(len(o.data.vertices) for o in ojos)
OJO_X = abs(sum(v.co.x for v in ojos[0].data.vertices) / len(ojos[0].data.vertices))
CR = Vector((0, 0.0, OJO.z + 0.035))
cab = P[(peso("Head") > 0.6) & (z > OJO.z + 0.03)]
CR.y = (cab[:, 1].min() + cab[:, 1].max()) / 2
print("CABEZA ojo", OJO[:], OJO_X, "centro", CR[:], "alto", ALTO)


def linea_pelo(p):
    """Distancia (m) por encima del nacimiento del pelo; < 0 = piel."""
    adelante = (p[1] - CR.y) / 0.095
    lado = abs(p[0]) / 0.075
    if adelante > 0.15:
        f = OJO.z + (0.066 if HOMBRE else 0.076) - 0.012 * lado ** 2
        pat = OJO.z - 0.005
        t = np.clip((adelante - 0.15) / 0.28, 0, 1)
        h = pat + (f - pat) * t
    else:
        t = np.clip((0.15 - adelante) / 0.9, 0, 1)
        h = OJO.z - 0.005 - t * 0.072
    return p[2] - h


LP = np.array([linea_pelo(p) if peso_c > 0.3 else -1 for p, peso_c in zip(P, peso("Head") + peso("Neck"))])
# Sin orejas: sobresalen del cráneo por debajo de la sien.
craneo = P[(peso("Head") > 0.5) & (np.abs(P[:, 1] - CR.y) < 0.06)]
sien = np.abs(craneo[np.argsort(np.abs(craneo[:, 2] - OJO.z - 0.045))[:24], 0]).max()
print("SIEN", sien)
oreja = (np.abs(P[:, 0]) > sien * 0.985) & (z < OJO.z + 0.024) & (np.abs(P[:, 1] - CR.y) < 0.045)


def pelo():
    m = (LP > -0.012) & ~oreja & (z > OJO.z - 0.09)
    q = recortar(m)
    q.suavizar(3, 0.5)
    q.subdividir()
    separar(q, 0.0015)
    raiz = q.v.copy()
    N = q.normales()
    lp = np.array([linea_pelo(p) for p in raiz])
    alto = np.clip((lp + 0.008) / 0.035, 0.05, 1)
    piezas = []
    if HOMBRE:
        capas, largo = 9, lambda p, a: (0.005 + 0.011 * np.clip((p[2] - OJO.z - 0.035) / 0.05, 0, 1)) * a
    else:
        capas, largo = 7, lambda p, a: 0.012 * a
    for k0 in range(capas):
        f = k0 / (capas - 1)
        vv = raiz.copy()
        for i, p in enumerate(raiz):
            mech = 0.75 + 0.5 * noise.noise(Vector(p) * 55)
            # Peinado: las puntas caen hacia delante y a un lado.
            pein = np.array([0.35, 0.45, -0.25]) * 0.006 * f * f
            vv[i] = p + N[i] * (0.0012 + largo(p, alto[i]) * mech * f) + pein * alto[i]
        col = np.ones((len(vv), 4))
        col[:, 0] = np.clip((lp + 0.010) / 0.020, 0, 1)  # densidad: se aclara en el borde
        col[:, 3] = f
        piezas.append((vv, q.c, q.w, col))
    v = np.vstack([x[0] for x in piezas])
    n = len(raiz)
    c = [tuple(i + n * k0 for i in f) for k0, x in enumerate(piezas) for f in x[1]]
    r = Pieza(v, c, np.vstack([x[2] for x in piezas]), None, np.vstack([x[3] for x in piezas]))
    r.n_raiz = n
    return r


def melena():
    """Melena a los hombros: cortina en varias capas que sale de la coronilla y deja la cara libre."""
    vs, cs, ws, cols = [], [], [], []
    for capa in range(5):
        f = capa / 4
        NA, NZ = 40, 18
        ini = len(vs)
        for i in range(NA + 1):
            # Ángulo desde la nuca hasta la sien de cada lado (0 = nuca).
            th = (i / NA * 2 - 1) * math.radians(112 - 7 * f)
            dx, dy = math.sin(th), -math.cos(th)
            for j in range(NZ):
                t = j / (NZ - 1)
                if t < 0.4:    # sobre el cráneo
                    fi = t / 0.4 * math.pi * 0.5
                    r, h = math.sin(fi), math.cos(fi)
                    p = Vector((dx * r * 0.084, CR.y + dy * r * 0.104, OJO.z + 0.035 + h * (ALTO - OJO.z - 0.035 + 0.006)))
                else:
                    u = (t - 0.4) / 0.6
                    abre = 1 + 0.10 * math.sin(u * math.pi) - 0.10 * u
                    p = Vector((dx * 0.084 * abre, CR.y + dy * 0.104 * abre - 0.010 * u, OJO.z + 0.035 - u * (0.20 + 0.02 * math.cos(th))))
                on = noise.noise(Vector((th * 5, capa * 3.1, t * 2.5)))
                p += Vector((dx, dy, 0)) * (0.006 + 0.010 * f + 0.007 * on * min(1, t * 2))
                co, no, _, _ = ARBOL.find_nearest(p)
                g = (p - co).dot(no)
                if g < 0.006 + 0.004 * f:
                    p = co + no * (0.006 + 0.004 * f)
                vs.append(p)
                w = np.zeros(len(HUESOS))
                ch = max(0.0, (t - 0.62) / 0.38) * 0.55
                w[H["Head"]], w[H["Neck"]], w[H["Chest"]] = 1 - ch, ch * 0.5, ch * 0.5
                ws.append(w)
                borde = min(1.0, (1 - abs(i / NA * 2 - 1)) * 9)
                cols.append((min(1, (1 - t) * 4) * (0.35 + 0.65 * borde), 0, 0, 0.25 + 0.6 * f))
        for i in range(NA):
            for j in range(NZ - 1):
                a = ini + i * NZ + j
                cs.append((a, a + 1, a + NZ + 1, a + NZ))
    return Pieza(vs, cs, np.array(ws), None, cols)


def uv_pelo(poly):
    """u alrededor de la cabeza, v a lo largo del mechón (metros)."""
    me = poly.id_data
    r = []
    for i in poly.vertices:
        p = me.vertices[i].co
        r.append([math.atan2(p.x, -(p.y - CR.y)), p.z - CR.z - abs(p.y - CR.y) * 0.4])
    for u in r[1:]:
        while u[0] - r[0][0] > math.pi:
            u[0] -= 2 * math.pi
        while u[0] - r[0][0] < -math.pi:
            u[0] += 2 * math.pi
    return [(u[0] * 0.085, u[1]) for u in r]


ph = pelo()
if not HOMBRE:
    me_ = melena()
    n = len(ph.v)
    ph = Pieza(np.vstack([ph.v, me_.v]), ph.c + [tuple(i + n for i in f) for f in me_.c], np.vstack([ph.w, me_.w]), None, np.vstack([ph.col, me_.col]))
ph.col[:, 2] = np.clip((ph.v[:, 2] - OJO.z - 0.030 - 0.10 * np.clip(np.abs(ph.v[:, 1] - CR.y) - 0.1, 0, 1)) / 0.012, 0, 1)  # B = queda bajo la gorra
ph.objeto("Pelo", uv_pelo)


def gorra():
    """Gorra de seis gajos con visera curva."""
    NA, NZ = 36, 10
    vs, cs, cols = [], [], []
    zb = OJO.z + 0.040
    rx, ry, rz = 0.089, 0.110, ALTO - zb + 0.020
    if not HOMBRE:
        rx, ry = 0.087, 0.107
    for i in range(NA):
        th = 2 * math.pi * i / NA
        for j in range(NZ + 1):
            t = j / NZ
            fi = t * math.pi * 0.5
            r = math.cos(fi) ** 0.72 if j < NZ else 0.0
            gajo = abs(math.sin(th * 3))
            q = 1 - 0.018 * (1 - gajo) ** 6 * math.sin(fi * 2)
            baja = 0.012 * (math.cos(th) < 0) * -math.cos(th)
            vs.append(Vector((math.sin(th) * rx * r * q, CR.y + math.cos(th) * ry * r * q, zb - baja * (1 - t) + math.sin(fi) * rz)))
            cols.append((0.75 + 0.25 * min(1, gajo * 4), 1.0 if j == 0 else 0.0, 0, 1))
    for i in range(NA):
        for j in range(NZ):
            a, b = i * (NZ + 1) + j, ((i + 1) % NA) * (NZ + 1) + j
            cs.append((a, b, b + 1, a + 1))
    n0 = len(vs)
    NV, NP = 18, 6
    for cara in (0, 1):
        for i in range(NV + 1):
            s = i / NV * 2 - 1
            th = s * math.radians(62)
            for j in range(NP + 1):
                t = j / NP
                largo = 0.070 * math.sqrt(max(0, 1 - (abs(s) ** 2.6)))
                x0, y0 = math.sin(th) * rx * 1.0, math.cos(th) * ry * 1.0
                x1 = x0 * (1 + 0.04 * t)
                y1 = y0 + largo * t
                cae = 0.016 * (x1 / rx) ** 2 * (0.4 + t) + 0.014 * t
                vs.append(Vector((x1, CR.y + y1, zb + 0.004 - cae - 0.003 * cara)))
                cols.append((0.95 if cara == 0 else 0.45, 1.0 if t > 0.93 else 0.0, 0, 1))
        for i in range(NV):
            for j in range(NP):
                a = n0 + cara * (NV + 1) * (NP + 1) + i * (NP + 1) + j
                f = (a, a + 1, a + NP + 2, a + NP + 1)
                cs.append(f if cara == 0 else f[::-1])
    w = np.zeros((len(vs), len(HUESOS)))
    w[:, H["Head"]] = 1
    g = Pieza(vs, cs, w, None, cols)
    o = g.objeto("Gorra", uv_pelo)
    b = bmesh.new()
    b.from_mesh(o.data)
    cu = [f for f in b.faces if f.index < NA * NZ]
    for f in cu:
        if f.normal.dot(f.calc_center_median() - Vector((0, CR.y, zb))) < 0:
            f.normal_flip()
    for f in b.faces:
        if f.index >= NA * NZ:
            arriba = f.index < NA * NZ + NV * NP
            if (f.normal.z > 0) != arriba:
                f.normal_flip()
    b.to_mesh(o.data)
    b.free()


gorra()

# ---------------------------------------------------------------- piel (sin lo que tapa la ropa) y ojos
tapado = (escote & (z > bajo + 0.03) & (~es_brazo | (LB < 0.42)) & (cabeza < 0.45) & (z < cuello_z - 0.06)) | ((z < Z["cadera"] + 0.08) & (mano < 0.2) & (antebrazo < 0.2) & (z < 0.9))
piel = recortar(~tapado)
f3 = np.array([P[i] for i in piel.us])
boca = None
cara = f3[(np.abs(f3[:, 0]) < 0.004) & (f3[:, 2] < OJO.z) & (f3[:, 2] > OJO.z - 0.14) & (f3[:, 1] > CR.y)]
nariz = cara[np.argmax(cara[:, 1])]
bz = OJO.z - (0.070 if HOMBRE else 0.066)
print("ROSTRO nariz", nariz.round(3), "boca z", round(bz, 3))
# Cavidad: curvatura media del cuerpo entero (en un recorte, los bordes darían manchas).
AR = np.array(sorted({tuple(sorted((c[i], c[(i + 1) % len(c)]))) for c in CARAS for i in range(len(c))}))


def media(q):
    s = np.zeros_like(q)
    n = np.zeros(len(q))
    for a, b in ((0, 1), (1, 0)):
        np.add.at(s, AR[:, a], q[AR[:, b]])
        np.add.at(n, AR[:, a], 1)
    return s / (n[:, None] if q.ndim == 2 else n)


lado_medio = np.zeros(len(P))
for a, b in ((0, 1), (1, 0)):
    np.maximum.at(lado_medio, AR[:, a], np.linalg.norm(P[AR[:, 0]] - P[AR[:, 1]], axis=1))
lap = ((media(P) - P) * NB).sum(1) / np.maximum(lado_medio, 1e-4)
for _ in range(2):
    lap = 0.5 * lap + 0.5 * media(lap)
lap = np.clip(lap, -0.15, 0.15)[piel.us] * 5
for i, p in enumerate(f3):
    x, y, h = abs(p[0]), p[1], p[2]
    frente = y > CR.y + 0.045
    labio = 0.0
    if frente:
        labio = math.exp(-((x / 0.023) ** 4)) * math.exp(-(((h - bz) / 0.0085) ** 4))
    ceja = 0.0
    if frente:
        arco = OJO.z + 0.0225 + 0.004 * math.sin(min(1, max(0, (x - 0.012) / 0.04)) * math.pi) - 0.10 * max(0, x - 0.045)
        ceja = math.exp(-(((h - arco) / (0.0046 if HOMBRE else 0.0032)) ** 2)) * (1 if 0.011 < x < 0.053 else 0)
    barba = 0.0
    if HOMBRE and y > CR.y - 0.01:
        barba = 0.30 * np.clip((OJO.z - 0.038 - h) / 0.02, 0, 1) * np.clip((h - (OJO.z - 0.135)) / 0.02, 0, 1) * (1 - labio) * (1 if x > 0.012 or h < bz + 0.03 else 0.8)
    piel.col[i] = (labio, min(1, ceja + barba), np.clip(0.5 - lap[i] * 0.5, 0.12, 1), 1)
piel.objeto("Piel")

vs, cs, cols = [], [], []
for o in ojos:
    n = len(vs)
    c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    for v in o.data.vertices:
        d = (v.co - c)
        r = math.hypot(d.x, d.z) if d.y > 0 else 1
        rad = max(u.co.y - c.y for u in o.data.vertices)
        q = r / rad
        vs.append(v.co.copy())
        if q < 0.20:
            cols.append((0.01, 0.01, 0.01, 1))
        elif q < 0.50:
            cols.append((0.10, 0.05, 0.025, 1))
        else:
            cols.append((0.72, 0.68, 0.64, 1))
    cs += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
w = np.zeros((len(vs), len(HUESOS)))
w[:, H["Head"]] = 1
Pieza(vs, cs, w, None, cols).objeto("Ojos", uv_pelo)

bpy.data.objects.remove(base)
for o in ojos:
    bpy.data.objects.remove(o)
# El modelo se exporta mirando a +Z (norma glTF y SkeletonProfileHumanoid); HumanoidBody lo gira a -Z.
MEDIA_VUELTA = Matrix.Rotation(math.pi, 4, "Z")
for o in esc.objects:
    o.data.transform(MEDIA_VUELTA)
bpy.context.view_layer.update()
for o in esc.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"persona_{SEXO}.glb"), export_format="GLB", use_selection=True, export_yup=True,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_animations=False, export_skins=True,
                          export_tangents=True, export_materials="EXPORT", export_def_bones=False)
print("HECHO", SEXO, round(ALTO, 3))
