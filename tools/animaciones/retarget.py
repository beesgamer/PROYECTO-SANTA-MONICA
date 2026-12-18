"""Captura de movimiento de CMU -> clips para el esqueleto humanoide estándar (SkeletonProfileHumanoid).

    python3 tools/animaciones/retarget.py          escribe tools/animaciones/clips.json
    godot --headless --path . -s res://tools/build_animaciones.gd     -> assets/animations/*.res

Cada giro se guarda global y relativo a la pose en T del perfil (mirando a +Z), así que no depende del cuerpo.
Los pasos se guardan como UN ciclo de 1 s que empieza con el pie izquierdo adelante: caminar, trotar, correr,
de lado y hacia atrás se mezclan con los pies sincronizados y la cadencia la pone HumanoidBody según la
velocidad real (sin patinar). Para añadir un clip: dejar el .bvh en cmu/ y una línea al final.
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from bvh import Toma

X, Y, Z = np.eye(3)
MAPA = {"Hips": "Hips", "Spine": "Spine", "Chest": "Spine1", "Neck": "Neck1", "Head": "Head"}
EJE = {}
for a, b, s in (("Left", "Left", 1), ("Right", "Right", -1)):
    MAPA.update({a + "UpperArm": b + "Arm", a + "LowerArm": b + "ForeArm", a + "Hand": b + "Hand",
                 a + "UpperLeg": b + "UpLeg", a + "LowerLeg": b + "Leg", a + "Foot": b + "Foot"})
    EJE.update({a + "UpperArm": (b + "ForeArm", X * s), a + "LowerArm": (b + "Hand", X * s), a + "UpperLeg": (b + "Leg", -Y), a + "LowerLeg": (b + "Foot", -Y)})
HUESOS = list(MAPA); I = {n: i for i, n in enumerate(HUESOS)}
INFERIOR = ["Hips"] + [l + p for l in ("Left", "Right") for p in ("UpperLeg", "LowerLeg", "Foot")]
# Medidas del cuerpo del juego (metros): cadera -> pierna, muslo, espinilla; suela respecto al tobillo.
CADERA, LADO, BAJA, MUSLO, ESPINILLA = 0.935, 0.092, 0.05, 0.41, 0.39
SUELA = np.array([[0, -0.085, -0.05], [0, -0.085, 0.13]])


def entre(a, b):
    """Giro mínimo que lleva a -> b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def ry(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def a_quat(R):
    """Matrices (...,3,3) -> cuaterniones xyzw."""
    f = R.reshape(-1, 3, 3); q = np.zeros((len(f), 4))
    for n, m in enumerate(f):
        K = np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
                      [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0], [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], m.trace()]]) / 3
        w, v = np.linalg.eigh(K); q[n] = v[:, -1]
    return q.reshape(R.shape[:-2] + (4,))


def de_quat(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                     2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def seguido(q):
    """Mismo hemisferio en el tiempo (eje 0)."""
    q = q.copy()
    for k in range(1, len(q)):
        q[k] *= np.where((q[k] * q[k - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q


class Clip:
    """D (T,H,3,3) giros, p (T,3) cadera en m a escala del cuerpo, suela (T,) altura de la suela más baja."""

    def __init__(s, nombre):
        t = Toma(f"{AQUI}/cmu/{nombre}.bvh"); n0 = 1; i = t.i; D = []
        for h in HUESOS:
            j = i[MAPA[h]]; d = np.einsum("tab,cb->tac", t.rg[n0:, j], t.rg[0, j])
            if h in EJE: d = d @ entre(EJE[h][1], t.pg[0, i[EJE[h][0]]] - t.pg[0, j])
            D.append(d)
        s.D = np.stack(D, 1); s.dt = t.dt
        # La mano de CMU casi no tiene datos: se queda a medio camino del antebrazo.
        for l in ("Left", "Right"):
            q = seguido(np.stack([a_quat(s.D[:, I[l + "LowerArm"]]), a_quat(s.D[:, I[l + "Hand"]])])); s.D[:, I[l + "Hand"]] = de_quat(q[0] * 0.7 + q[1] * 0.3)
        k = CADERA / (t.pg[0, 0, 1] - t.pg[0, [i["LeftFoot"], i["RightFoot"]], 1].mean() + 0.085)
        s.p = t.pg[n0:, 0] * k
        tob = np.stack([t.pg[n0:, i["LeftFoot"]], t.pg[n0:, i["RightFoot"]]], 1) * k
        s.pies = tob
        s.suelas = np.stack([tob[:, f, None] + np.einsum("tab,sb->tsa", s.D[:, I[("Left", "Right")[f] + "Foot"]], SUELA) for f in (0, 1)], 1)

    def aprieta(s, a, b, veces):
        """Acelera el tramo a-b (s) entrando y saliendo suave: el actor se quedó parado ahí."""
        n = len(s.D); u = np.arange(n) * s.dt; r = 1 + (veces - 1) * np.clip(np.minimum(u - a, b - u) / 0.25, 0, 1)
        fin = np.concatenate([[0], np.cumsum(1 / r[:-1])]); k = np.round(np.interp(np.arange(int(fin[-1]) + 1), fin, np.arange(n))).astype(int)
        s.D, s.p, s.suelas = s.D[k], s.p[k], s.suelas[k]; return s

    def corta(s, a, b):
        a, b = int(round(a / s.dt)), int(round(b / s.dt)); s.D, s.p, s.pies, s.suelas = (v[a:b].copy() for v in (s.D, s.p, s.pies, s.suelas)); return s

    def gira(s, ang):
        R = ry(ang); s.D = R @ s.D
        for n in ("p", "pies", "suelas"): setattr(s, n, getattr(s, n) @ R.T)
        return s

    def frente(s, k=slice(None)):
        f = s.D[k, I["Hips"]] @ Z; f = f.reshape(-1, 3).mean(0); return np.arctan2(f[0], f[2])

    def orienta(s, k=slice(None)): return s.gira(-s.frente(k))

    def ciclo(s, lmin, lmax, alto=True):
        """Mejor trozo que se repite; el error que quede se reparte por todo el ciclo."""
        n = int(0.6 / 30 / s.dt) or 1; f = s.D[::1].reshape(len(s.D), -1); v = np.gradient(f, axis=0) / s.dt * 0.08
        g = np.concatenate([f, v], 1); mejor = (1e9, 0, 0); T = len(f)
        for L in range(int(lmin / s.dt), min(int(lmax / s.dt), T - 1), 2):
            e = ((g[L:] - g[:T - L]) ** 2).mean(1); a = int(e.argmin())
            if e[a] < mejor[0]: mejor = (e[a], a, L)
        e, a, L = mejor; s.error, s.largo = float(e) ** 0.5, L * s.dt
        s.vel = (s.p[a + L] - s.p[a]) / s.largo
        w = np.linspace(0, 1, L + 1); q = seguido(a_quat(s.D[a:a + L + 1]))
        dif = np.einsum("hba,hbc->hac", s.D[a + L], s.D[a]); dq = a_quat(dif); dq *= np.where(dq[:, 3:] < 0, -1, 1)
        for k in range(L + 1): s.D[a + k] = s.D[a + k] @ de_quat(np.array([0, 0, 0, 1.0]) * (1 - w[k]) + dq * w[k])
        for n in ("p", "pies", "suelas"):
            x = getattr(s, n)[a:a + L + 1].copy(); d = x[-1] - x[0]
            base = s.p[a + L] - s.p[a]
            for k in range(L + 1): x[k] = x[k] - (base * w[k] if n != "p" else d * w[k])
            setattr(s, "_" + n, x)
        s.p, s.pies, s.suelas = s._p, s._pies, s._suelas
        s.D = s.D[a:a + L + 1]; s.p[:, [0, 2]] -= s.p[:-1, [0, 2]].mean(0); return s

    def fase(s):
        """Empieza con el pie izquierdo lo más adelantado en el sentido de la marcha."""
        u = s.vel * [1, 0, 1]; u /= np.linalg.norm(u); r = ((s.pies[:-1, 0] - s.pies[:-1, 1]) @ u); k = int(r.argmax())
        for n in ("D", "p", "pies", "suelas"):
            x = getattr(s, n)[:-1]; x = np.roll(x, -k, 0); setattr(s, n, np.concatenate([x, x[:1]]))
        return s

    def invierte(s):
        for n in ("D", "p", "pies", "suelas"): setattr(s, n, getattr(s, n)[::-1].copy())
        s.vel = -s.vel; return s

    def cruza(s, ang):
        """Caderas y piernas giradas hacia la marcha con el pecho al frente (correr de lado apuntando)."""
        R = ry(ang)
        for h in INFERIOR: s.D[:, I[h]] = R @ s.D[:, I[h]]
        s.D[:, I["Spine"]] = ry(ang * 0.5) @ s.D[:, I["Spine"]]; s.D[:, I["Chest"]] = ry(ang * 0.12) @ s.D[:, I["Chest"]]
        for n in ("p", "pies", "suelas"): setattr(s, n, getattr(s, n) @ R.T)
        s.vel = ry(np.sign(ang) * np.pi / 2) @ s.vel; return s

    def muestras(s, n, aire=False):  # aire: la suela más baja siempre a ras (al andar hay un pie en el suelo)
        """n+1 claves; la altura de la cadera se ajusta para que la suela pise donde pisaba la del actor."""
        T = len(s.D); u = np.linspace(0, T - 1, n + 1); a = np.floor(u).astype(int).clip(0, T - 2); f = (u - a)
        q = seguido(a_quat(s.D)); m = q[a] * (1 - f)[:, None, None] + q[a + 1] * f[:, None, None]; m /= np.linalg.norm(m, axis=-1, keepdims=True)
        lin = lambda x: x[a] * (1 - f).reshape((-1,) + (1,) * (x.ndim - 1)) + x[a + 1] * f.reshape((-1,) + (1,) * (x.ndim - 1))
        R = de_quat(m); p = lin(s.p); src = s.suelas[..., 1].min((1, 2)); suelo = np.percentile(src, 4) if not hasattr(s, "suelo") else s.suelo
        alto = np.zeros(n + 1) if aire else np.maximum(lin(src) - suelo, 0); low = np.full(n + 1, 9.0)
        for l, sg in (("Left", 1), ("Right", -1)):
            j = R[:, I["Hips"]] @ np.array([sg * LADO, -BAJA, 0]) + R[:, I[l + "UpperLeg"]] @ (-Y * MUSLO) + R[:, I[l + "LowerLeg"]] @ (-Y * ESPINILLA)
            low = np.minimum(low, (j[:, None] + np.einsum("tab,sb->tsa", R[:, I[l + "Foot"]], SUELA))[..., 1].min(1))
        p[:, 1] = alto - low if s.deja_pies else p[:, 1] - suelo; return m, p

    deja_pies = True

    def nivela(s):
        """Mirada al frente: quita la inclinación media de la cabeza (el actor miraba al suelo)."""
        f = (s.D[:, I["Head"]] @ Z).mean(0); a = np.arctan2(f[1], np.hypot(f[0], f[2])) + 0.03
        for h, k in (("Neck", 0.4), ("Head", 1.0)):
            for n in range(len(s.D)): s.D[n, I[h]] = entre(np.array([0, np.sin(a * k), np.cos(a * k)]), Z) @ s.D[n, I[h]]
        return s


SAL = {}


def guarda(nombre, c, largo=None, n=None, bucle=True, aire=False, **meta):
    largo = largo or c.dt * (len(c.D) - 1); n = n or max(2, int(round(largo * 30))); q, p = c.muestras(n, aire)
    if bucle: q[-1] = q[0] * np.where((q[-1] * q[0]).sum(-1, keepdims=True) < 0, -1, 1); p[-1] = p[0]
    if hasattr(c, "vel"): meta.update(velocidad=[round(float(c.vel[0]), 3), round(float(c.vel[2]), 3)], ciclo=round(c.largo, 3))
    SAL[nombre] = dict(largo=largo, bucle=bucle, q=np.round(q, 5).tolist(), p=np.round(p / CADERA, 5).tolist(), **meta)
    print(f"{nombre:18s} {largo:.2f}s error {getattr(c, 'error', 0):.3f}", meta, "cadera", np.round(p[:, 1].min(), 3), np.round(p[:, 1].max(), 3))


def paso(nombre, toma, a, b, lmin, lmax, lateral=False):
    c = Clip(toma).corta(a, b)
    if lateral: c.orienta()
    else:
        v = c.p[-1] - c.p[0]; c.gira(-np.arctan2(v[0], v[2]) + (np.pi if nombre.startswith("atras") else 0))
    c.ciclo(lmin, lmax); return c.fase().nivela()


if __name__ == "__main__":
    guarda("caminar", paso("", "35_01", 0.1, 2.9, 0.9, 1.4), 1.0, 32, aire=True)
    guarda("caminar_b", paso("", "113_25", 1.2, 3.6, 0.9, 1.5), 1.0, 32, aire=True)
    guarda("trotar", paso("", "35_17", 0.05, 1.4, 0.55, 0.95), 1.0, 32)
    guarda("correr", paso("", "143_01", 0.01, 0.8, 0.5, 0.78), 1.0, 32)
    guarda("atras", paso("atras", "141_31", 0.7, 2.4, 0.7, 1.4), 1.0, 32, aire=True)
    guarda("atras_trote", paso("", "35_17", 0.05, 1.4, 0.55, 0.95).invierte().fase(), 1.0, 32)
    guarda("lado_der", paso("", "141_33", 1.0, 4.1, 0.7, 1.6, True), 1.0, 32, aire=True)
    guarda("lado_izq", paso("", "141_33", 4.9, 8.0, 0.7, 1.6, True), 1.0, 32, aire=True)
    guarda("lado_der_trote", paso("", "35_17", 0.05, 1.4, 0.55, 0.95).cruza(-1.2), 1.0, 32)
    guarda("lado_izq_trote", paso("", "35_17", 0.05, 1.4, 0.55, 0.95).cruza(1.2), 1.0, 32)
    for n, t, a, b in (("reposo", "77_02", 1.0, 7.7), ("reposo_b", "113_21", 1.5, 11.0)):
        c = Clip(t).corta(a, b).orienta(); c.ciclo(4.5, 9.0); del c.vel; guarda(n, c.nivela(), aire=True)
    c = Clip("16_05"); y = c.suelas[..., 1].min((1, 2)); suelo = np.percentile(y, 5); alto = np.where(y > suelo + 0.04)[0]; a, b = alto[0], alto[-1]
    v = c.p[b] - c.p[a]; c.gira(-np.arctan2(v[0], v[2])); c.suelo = suelo; print("salto", a * c.dt, b * c.dt)
    import copy
    d = copy.deepcopy(c).corta(a * c.dt, b * c.dt); d.p[:, [0, 2]] = 0; guarda("salto", d, bucle=False, aire=True)
    d = c.corta(b * c.dt, b * c.dt + 0.75); d.p[:, [0, 2]] -= d.p[:, [0, 2]]; guarda("aterrizar", d, bucle=False)
    c = Clip("79_96"); g = c.corta(2.35, 2.75); m = g.D[:, I["LeftHand"]]; g.orienta(); c = g; c.p[:, [0, 2]] = 0; guarda("apuntar", c, bucle=False)
    c = Clip("77_18"); c.corta(2.4, 6.6).aprieta(1.95, 4.0, 3.5).orienta(slice(-30, None)); c.deja_pies = False; c.suelo = np.percentile(c.suelas[..., 1].min((1, 2)), 5); c.p[:, [0, 2]] -= c.p[-1, [0, 2]]; v = c.D[0, I["Chest"]] @ Y; guarda("levantarse", c, bucle=False, cabeza=round(float(np.arctan2(v[0], v[2])), 3))
    c = Clip("79_73").corta(5.15, 6.25); c.orienta(slice(0, 10)); c.p[:, [0, 2]] -= c.p[0, [0, 2]]; guarda("susto", c, bucle=False)
    json.dump(dict(huesos=HUESOS, clips=SAL), open(AQUI + "/clips.json", "w"))
