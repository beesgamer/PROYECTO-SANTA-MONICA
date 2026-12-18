"""Acumulador de triángulos en ejes de Godot (x = este, y = altura, z = -norte)."""
import numpy as np
import shapely


class Malla:
    def __init__(self):
        self.v, self.c = [], []

    def tri(self, a, b, c, hacia, color):
        a, b, c = np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)
        n = np.cross(b - a, c - a)
        if n @ n < 1e-10:
            return
        # Godot: la cara visible tiene los vértices en sentido horario.
        self.v += [a, c, b] if n @ np.asarray(hacia, float) > 0 else [a, b, c]
        self.c += [color] * 3

    def cuad(self, a, b, c, d, hacia, color):
        self.tri(a, b, c, hacia, color)
        self.tri(a, c, d, hacia, color)

    def caja(self, centro, tam, giro, color, techo=None):
        """centro = (x, n) y base; tam = (ancho, alto, fondo); giro = ángulo del eje ancho en planta."""
        (x, n, y), (w, h, f) = centro, tam
        c, s = np.cos(giro), np.sin(giro)
        p = [(x + c * u - s * t, n + s * u + c * t) for u, t in ((-w / 2, -f / 2), (w / 2, -f / 2), (w / 2, f / 2), (-w / 2, f / 2))]
        self.prisma(p, y, y + h, color, techo or color)

    def prisma(self, puntos, y0, y1, color, techo=None, abajo=False):
        """Extrusión vertical de un polígono (lista de (x, n) o shapely)."""
        g = puntos if hasattr(puntos, "exterior") else shapely.Polygon(puntos)
        g = shapely.geometry.polygon.orient(g)
        for anillo in [g.exterior, *g.interiors]:
            q = np.asarray(anillo.coords)
            for (ax, an), (bx, bn) in zip(q[:-1], q[1:]):
                self.cuad((ax, y0, -an), (bx, y0, -bn), (bx, y1, -bn), (ax, y1, -an), (bn - an, 0, bx - ax), color)
        for t in triangulos(g):
            if techo is not None:
                self.tri(*[(x, y1, -n) for x, n in t], (0, 1, 0), techo)
            if abajo:
                self.tri(*[(x, y0, -n) for x, n in t], (0, -1, 0), color)

    def cono(self, x, n, y, r0, r1, alto, lados, color):
        for i in range(lados):
            a, b = 2 * np.pi * i / lados, 2 * np.pi * (i + 1) / lados
            p, q = np.array([np.cos(a), 0, np.sin(a)]), np.array([np.cos(b), 0, np.sin(b)])
            o, t = np.array([x, y, -n]), np.array([x, y + alto, -n])
            self.cuad(o + p * r0, o + q * r0, t + q * r1, t + p * r1, p + q + np.array([0, 0.01 if r0 >= r1 else -0.9, 0]), color)
            if r1 > 0:
                self.tri(t, t + p * r1, t + q * r1, (0, 1, 0), color)

    def arbol(self, x, n, y, s, podado=False):
        self.cono(x, n, y - 0.2, 0.17 * s, 0.12 * s, 2.3 * s, 4, TRONCO)
        if podado:
            self.cono(x, n, y + 1.9 * s, 1.0 * s, 1.25 * s, 0.5 * s, 7, HOJA_OSCURA)
            self.cono(x, n, y + 2.4 * s, 1.25 * s, 0.95 * s, 1.1 * s, 7, HOJA)
        else:
            self.cono(x, n, y + 1.7 * s, 0.9 * s, 1.7 * s, 0.9 * s, 6, HOJA_OSCURA)
            self.cono(x, n, y + 2.6 * s, 1.7 * s, 0.5 * s, 1.6 * s, 6, HOJA)


HOJA, HOJA_OSCURA, TRONCO = (0.27, 0.42, 0.2), (0.21, 0.33, 0.16), (0.35, 0.26, 0.18)


def triangulos(g):
    g = shapely.get_parts(shapely.constrained_delaunay_triangles(g))
    if g.size == 0:
        return np.zeros((0, 3, 2))
    c = shapely.get_coordinates(g).reshape(-1, 4, 2)
    return c[:, :3]
