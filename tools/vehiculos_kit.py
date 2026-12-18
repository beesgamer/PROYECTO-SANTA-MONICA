"""Piezas comunes de los constructores de vehículos (build_sedan.py y build_vehiculos.py): mallas, barridos y curvas."""
import math

import bpy
import numpy as np

Y0 = 0.55
MATS = {}


def mat(n):
    if n not in MATS:
        MATS[n] = bpy.data.materials.new(n)
    return MATS[n]


class Malla:
    def __init__(self, nombre, y0=Y0):
        self.n, self.y0, self.v, self.c, self.m, self.uv, self.ms = nombre, y0, [], [], [], [], []

    def cara(self, pts, fuera, m, uv=None):
        p = [np.array(q, float) for q in pts]
        nor = np.zeros(3)
        for i in range(len(p)):
            nor += np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0])
        if np.linalg.norm(nor) < 1e-10:
            return
        uv = uv or [(0, 0)] * len(p)
        if nor @ np.array(fuera, float) < 0:
            p, uv = p[::-1], uv[::-1]
        if m not in self.ms:
            self.ms.append(m)
        k = len(self.v)
        self.v += p
        self.c.append(tuple(range(k, k + len(p))))
        self.m.append(self.ms.index(m))
        self.uv.append(uv)

    def rejilla(self, g, fuera, m, uv=False, salta=None):
        """g[i][j] = punto; fuera = vector o función del centro."""
        ni, nj = len(g), len(g[0])
        for i in range(ni - 1):
            for j in range(nj - 1):
                q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                c = sum(np.array(x, float) for x in q) / 4
                if salta and salta(c, q):
                    continue
                u = [(a / (ni - 1), b / (nj - 1)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))] if uv else None
                self.cara(q, fuera(c) if callable(fuera) else fuera, m, u)

    def caja(self, c, t, m, giro=0.0, radio=0.0):
        """Caja con cantos matados (radio) y giro en X (radianes)."""
        c, h = np.array(c, float), np.array(t, float) / 2
        r = min(radio, h.min() * 0.95)
        cg, sg = math.cos(giro), math.sin(giro)

        def w(p):
            return c + np.array([p[0], p[1] * cg - p[2] * sg, p[1] * sg + p[2] * cg])
        for eje in range(3):
            a, b = (eje + 1) % 3, (eje + 2) % 3
            for s in (-1, 1):
                def pt(u, v, alto):
                    p = np.zeros(3)
                    p[eje], p[a], p[b] = s * alto, u, v
                    return w(p)
                n = np.zeros(3)
                n[eje] = s
                A, B = h[a] - r, h[b] - r
                self.cara([pt(-A, -B, h[eje]), pt(A, -B, h[eje]), pt(A, B, h[eje]), pt(-A, B, h[eje])], w(n) - c, m)
                if r:
                    for sa in (-1, 1):  # bisel con la cara `a`
                        q = np.zeros(3)
                        q[eje], q[a] = s, sa
                        p1, p2 = np.zeros(3), np.zeros(3)
                        p1[eje], p1[a] = s * h[eje], sa * A
                        p2[eje], p2[a] = s * (h[eje] - r), sa * h[a]
                        e = np.zeros(3)
                        e[b] = B
                        self.cara([w(p1 - e), w(p1 + e), w(p2 + e), w(p2 - e)], w(q) - c, m)

    def barra(self, a, b, ancho, grueso, fuera, m):
        """Perfil rectangular de a hasta b; `fuera` es la cara vista."""
        a, b, n = np.array(a, float), np.array(b, float), np.array(fuera, float)
        d = (b - a) / np.linalg.norm(b - a)
        n = n - d * (n @ d)
        n /= np.linalg.norm(n)
        s = np.cross(d, n)
        e = [(-ancho / 2, 0), (-ancho / 2 + grueso * .4, grueso), (ancho / 2 - grueso * .4, grueso), (ancho / 2, 0)]
        for i in range(3):
            p, q = (s * e[i][0] + n * e[i][1]), (s * e[i + 1][0] + n * e[i + 1][1])
            self.cara([a + p, b + p, b + q, a + q], (p + q) - n * grueso, m)

    def barrido(self, camino, perfil, m, cierra=True):
        """Perfil [(fuera, y)] a lo largo de un camino [(x, z, nx, nz)]."""
        g = [[(x + nx * o, y, z + nz * o) for o, y in perfil] for x, z, nx, nz in camino]
        my = sum(p[1] for p in perfil) / len(perfil)
        for i in range(len(g) - 1):
            x, z, nx, nz = camino[i]
            base = np.array([x, my, z])
            for j in range(len(perfil) - 1):
                q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                self.cara(q, sum(np.array(k) for k in q) / 4 - base, m)
        if cierra:
            for k, s in ((0, -1), (-1, 1)):
                t = np.array(camino[k]) - np.array(camino[k + (1 if k == 0 else -1)])
                self.cara(g[k], (t[0], 0, t[1]), m)

    def exporta(self, angulo=32):
        me = bpy.data.meshes.new(self.n)
        me.from_pydata([(p[0], -p[2], p[1] - self.y0) for p in self.v], [], self.c)
        for n in self.ms:
            me.materials.append(mat(n))
        u = me.uv_layers.new(name="UVMap")
        for p, m, uv in zip(me.polygons, self.m, self.uv):
            p.material_index = m
            p.use_smooth = True
            for li, t in zip(p.loop_indices, uv):
                u.data[li].uv = t
        o = bpy.data.objects.new(self.n, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=0.0006)
        bpy.ops.object.mode_set(mode="OBJECT")
        me.set_sharp_from_angle(angle=math.radians(angulo))
        wn = o.modifiers.new("wn", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
        o.select_set(False)
        print("MALLA", self.n, len(me.vertices), len(me.polygons), self.ms)


def curva(x, xs, ys):
    """Interpolación cúbica monótona (PCHIP)."""
    xs, ys = np.array(xs, float), np.array(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros(len(xs))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1))
    t = (x - xs[i]) / h[i]
    return (2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*h[i]*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*h[i]*m[i+1]
