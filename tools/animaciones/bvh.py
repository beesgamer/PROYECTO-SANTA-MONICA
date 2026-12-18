"""Lector de BVH (CMU Motion Capture Database, versión MotionBuilder de B. Hahne) con cinemática directa."""
import numpy as np

# pulgadas/0.45 -> metros
ESCALA = 2.54 / 100 / 0.45


def rot(eje, g):
    a = np.radians(g); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a)
    f = {"X": [o, z, z, z, c, -s, z, s, c], "Y": [c, z, s, z, o, z, -s, z, c], "Z": [c, -s, z, s, c, z, z, z, o]}[eje]
    return np.stack(f, -1).reshape(a.shape + (3, 3))


class Toma:
    """nombres, padre, desfase (m), giro local G (T,J,3,3) y raíz (T,3); rg/pg = giro y posición globales."""

    def __init__(s, ruta):
        t = open(ruta).read().split("MOTION"); s.nombres, s.padre, s.desfase, canales = [], [], [], []
        pila, fin = [], False
        for l in t[0].splitlines():
            w = l.split()
            if not w: continue
            if w[0] in ("ROOT", "JOINT"): s.nombres.append(w[1]); s.padre.append(pila[-1] if pila else -1); fin = False; s.desfase.append([0, 0, 0]); canales.append([])
            elif w[0] == "End": fin = True
            elif w[0] == "{": pila.append(len(s.nombres) - 1 if not fin else -9)
            elif w[0] == "}":
                pila.pop(); fin = False
            elif w[0] == "OFFSET" and not fin: s.desfase[-1] = [float(x) * ESCALA for x in w[1:4]]
            elif w[0] == "CHANNELS": canales[-1] = w[2:]
        L = t[1].strip().splitlines(); s.dt = float(L[1].split()[-1]); D = np.array([x.split() for x in L[2:]], float)
        s.desfase = np.array(s.desfase); T, J = len(D), len(s.nombres); s.rg = np.zeros((T, J, 3, 3)); s.pg = np.zeros((T, J, 3)); k = 0
        for j in range(J):
            R = np.broadcast_to(np.eye(3), (T, 3, 3)); p = np.broadcast_to(s.desfase[j], (T, 3)).copy()
            for c in canales[j]:
                if c.endswith("position"): p[:, "XYZ".index(c[0])] = D[:, k] * ESCALA
                else: R = R @ rot(c[0], D[:, k])
                k += 1
            a = s.padre[j]
            if a < 0: s.rg[:, j], s.pg[:, j] = R, p
            else: s.rg[:, j] = s.rg[:, a] @ R; s.pg[:, j] = s.pg[:, a] + np.einsum("tab,tb->ta", s.rg[:, a], p)
        s.i = {n: j for j, n in enumerate(s.nombres)}
