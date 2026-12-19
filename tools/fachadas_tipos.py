"""Fachadas por ficha: cada edificio se describe con sus piezas medidas en la foto, sin código propio.

    RECETAS = {"CasaRoja": casa("CasaRoja", 6.2, ROJO, [P(1, 2.4, 2.7, corre()), V(3, 4, 3.6, 5.4, balcon=True), T(...)], cornisa=0.8)}

Alturas: `y` sobre el piso del local (umbral de la puerta); `top` es el remate. u = a la derecha de quien mira.
También está `Portal`: corredor con columnas o arcos delante de los locales (Palacio Municipal, portal García).
"""
import rotulos_kit
from fachadas_kit import *

CANTERA, CAL, GRIS = (0.9, 0.78, 0.68), (0.95, 0.94, 0.91), (0.62, 0.62, 0.6)
NEGRITA, FINA, MANO, SERIF = "Arial Bold.ttf", "Arial.ttf", "Brush Script.ttf", "Times New Roman.ttf"
corre = de_cortina
FIERRO, BLANCA, CANT = (0.07, 0.07, 0.08), (0.95, 0.93, 0.88), (1.0, 0.86, 0.76)


def vitrina(marco=ALUMINIO, cols=3, zocalo=0.0, color=(0.5, 0.5, 0.5)):
    """Aparador de vidrio; `zocalo`: murete bajo."""
    def hoja(m, f, h, d):
        if zocalo:
            m.plano(lambda u, y: f(u, y, d), h[0], h[1], h[2], h[2] + zocalo, f.dir(0, 0, 1), "concreto", color)
        de_vidrio(marco, cols)(m, f, (h[0], h[1], h[2] + zocalo, h[3]), d)
    return hoja


def media_cortina(baja=0.9, color=GRIS, marco=ALUMINIO, cols=3):
    """Local abierto: cortina enrollada arriba y vidriera debajo."""
    def hoja(m, f, h, d):
        de_vidrio(marco, cols)(m, f, (h[0], h[1], h[2], h[3] - baja), d)
        cortina(m, f, h[0], h[1], h[3] - baja, h[3], d + 0.05, color)
    return hoja


def Pu(u0, u1, alto, hoja, marco=None, **k):
    """Puerta. marco: None = el de la casa, 0 = sin marco; libre=True: hueco abierto, se puede entrar."""
    return dict(t="puerta", u=(u0, u1), alto=alto, hoja=hoja, marco=marco, **k)


def V(u0, u1, y0, y1, hoja=None, balcon=False, reja=False, marco=None, **k):
    return dict(t="ventana", u=(u0, u1), y=(y0, y1), hoja=hoja or de_vidrio((0.5, 0.5, 0.5), 2), balcon=balcon, reja=reja, marco=marco, **k)


def T(u0, u1, y, vuelo, color, texto=None, alto=0.5, franja=None, faldon=0.28, tinta=BLANCO, curvo=False):
    """Toldo; y = canto bajo de la lona, sin el faldón."""
    return dict(t="toldo", u=(u0, u1), y=y, vuelo=vuelo, color=color, texto=texto, alto=alto, franja=franja, faldon=faldon, tinta=tinta, curvo=curvo)


def R(u0, u1, y0, y1, color, *textos, d=0.1):
    """Rótulo de caja. textos: (texto, altura relativa 0..1, tamaño en m, color[, fuente[, ancho]])."""
    return dict(t="rotulo", u=(u0, u1), y=(y0, y1), color=color, textos=[(t, 0.5, *r) for t, *r in textos], d=d)


def L(texto, u, y, alto, color, fuente=NEGRITA, ancho=None, d=0.03):
    """Letras sueltas sobre el muro."""
    return dict(t="letras", texto=texto, u=u, y=y, alto=alto, color=color, fuente=fuente, ancho=ancho, d=d)


def M(u0, u1, y0, y1, vuelo, color, reg="estuco"):
    """Marquesina o pretil volado."""
    return dict(t="marquesina", u=(u0, u1), y=(y0, y1), vuelo=vuelo, color=color, reg=reg)


def X(f):
    """Pieza a mano: f(m, frente, n)."""
    return dict(t="mano", f=f)


def ropa(m, f, u0, u1, y, semilla=0, filas=1):
    """Prendas colgadas contra el muro, junto a la entrada de una tienda. Sin colisión."""
    if lejos():
        return
    for i, u in enumerate(np.arange(u0 + 0.2, u1 - 0.1, 0.36)):
        for k in range(filas):
            C.prenda(m, f, u, y - k * 0.78, 0.1 + 0.05 * ((i + k) % 3), 0.72 + 0.08 * ((i * 5 + semilla) % 3), (i * 3 + k * 2 + semilla) % 8, (i + semilla + k) % 4 == 0)
    caja(m, f, u0, u1, y + 0.02, y + 0.045, 0.06, 0.24, "aluminio", caras="yYD")


def percha(u0, u1, y, sem=0, filas=2):
    return X(lambda m, f, n: ropa(m, f, u0, u1, n.piso + y, sem, filas))


def Pil(u, ancho=0.3, y0=None, y1=3.0, sale=0.1, color=None):
    """Pilastra desde la banqueta (y0 = None)."""
    return X(lambda m, f, n: pilastra(m, f, u, ancho, n.bajo if y0 is None else n.piso + y0, n.piso + y1, sale, color or CANTERA))


def Fr(u0, u1, y0, y1, sale=0.06, color=None):
    """Faja parcial de cantera."""
    return X(lambda m, f, n: faja(m, f, u0, u1, n.piso + y0, n.piso + y1, sale, color or CANTERA))


def Copete(u0, u1, y, color=None):
    """Guardapolvo moldurado sobre una portada o ventana."""
    return X(lambda m, f, n: perfil(m, f, u0, u1, [(0, n.piso + y), (0.06, n.piso + y + 0.05), (0.1, n.piso + y + 0.16), (0.26, n.piso + y + 0.26), (0.28, n.piso + y + 0.34), (0, n.piso + y + 0.42)], color=color or CANTERA))


def Graf(u, y, texto, color=(0.1, 0.25, 0.12), alto=0.4):
    """Pinta de aerosol."""
    return L(texto, u, y, alto, color, MANO, d=0.006)


def Rayas(u0, u1, y, vuelo, colores, alto=0.5, paso=0.75, curvo=False, faldon=0.26):
    """Toldo de franjas de colores."""
    def f_(m, f, n):
        k = max(2, round((u1 - u0) / paso))
        for i in range(k):
            a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
            toldo(m, f, a, b, n.piso + y, alto, vuelo, colores[i % len(colores)], faldon, curvo=curvo, brazos=i in (0, k - 1), lados=(i == 0, i == k - 1))
    return X(f_)


def Sillar(u0, u1, y0, y1, color=CANTERA, paso=0.36, sale=0.07):
    """Cadena de sillares a ras de esquina, alternando largo."""
    def f_(m, f, n):
        k = max(2, round((y1 - y0) / paso))
        for i in range(k):
            a, b = n.piso + y0 + (y1 - y0) * i / k, n.piso + y0 + (y1 - y0) * (i + 1) / k
            q = 0.0 if i % 2 else 0.12 * (u1 - u0)
            caja(m, f, u0 + q, u1 - q, a + 0.012, b, 0, sale, color=[(0.92 + 0.04 * (i * 7 % 4)) * c for c in color], caras="uUyYD")
    return X(f_)


def Clima(u, y):
    """Aparato de aire acondicionado en ménsula."""
    def f_(m, f, n):
        caja(m, f, u - 0.4, u + 0.4, n.piso + y, n.piso + y + 0.55, 0.06, 0.42, "aluminio", (1.3, 1.3, 1.25), "uUyYD")
        if not lejos():
            caja(m, f, u - 0.24, u + 0.12, n.piso + y + 0.08, n.piso + y + 0.46, 0.42, 0.425, "persiana", (0.25, 0.25, 0.25), "D")
    return X(f_)


def Barandal(u0, u1, y, vuelo=1.0, color=(1.2, 1.15, 1.05), macizo=0.0):
    """Balcón corrido de losa. macizo: alto del antepecho de concreto; sin él, barandal de hierro."""
    def f_(m, f, n):
        Y = n.piso + y
        caja(m, f, u0, u1, Y - 0.2, Y, 0, vuelo, "concreto", color, "uUyYD")
        if macizo:
            caja(m, f, u0, u1, Y, Y + macizo, vuelo - 0.12, vuelo, "concreto", color, "uUYDd")
            caja(m, f, u0, u1, Y + macizo + 0.22, Y + macizo + 0.32, vuelo - 0.14, vuelo + 0.02, "concreto", color, "uUyYDd")
            for u in np.arange(u0 + 0.1, u1, 2.1):
                caja(m, f, u - 0.07, u + 0.07, Y + macizo, Y + macizo + 0.22, vuelo - 0.12, vuelo, "concreto", color, "uUDd")
            return
        for yy in (Y + 0.1, Y + 0.95):
            caja(m, f, u0, u1, yy - 0.02, yy + 0.02, vuelo - 0.06, vuelo - 0.02, "hierro", HIERRO, "yYDd")
        if not lejos():
            for u in np.arange(u0 + 0.03, u1, 0.13):
                caja(m, f, u - 0.01, u + 0.01, Y, Y + 0.95, vuelo - 0.05, vuelo - 0.03, "hierro", HIERRO, "uUDd")
    return X(f_)


def Laja(u0, u1, y0, y1, color=(0.85, 0.55, 0.42), semilla=6):
    """Recubrimiento de piedra laja irregular."""
    def f_(m, f, n):
        m.plano(lambda u, y: f(u, y, 0.02), u0, u1, n.piso + y0, n.piso + y1, f.dir(0, 0, 1), "concreto", (0.75, 0.66, 0.58))
        if lejos():
            return
        al = np.random.default_rng(semilla)
        nu, ny = max(1, round((u1 - u0) / 0.72)), max(1, round((y1 - y0) / 0.55))
        pu, py = (u1 - u0) / nu, (y1 - y0) / ny
        q = [[(u0 + i * pu + (al.uniform(-0.24, 0.24) if 0 < i < nu else 0), n.piso + y0 + k * py + (al.uniform(-0.19, 0.19) if 0 < k < ny else 0)) for i in range(nu + 1)] for k in range(ny + 1)]
        for k in range(ny):
            for i in range(nu):
                cel = [q[k][i], q[k][i + 1], q[k + 1][i + 1], q[k + 1][i]]
                cx, cy = sum(p[0] for p in cel) / 4, sum(p[1] for p in cel) / 4
                cel = [(cx + (a - cx) * 0.95, cy + (b - cy) * 0.94) for a, b in cel]
                t = al.uniform(0.72, 1.12)
                caras = [cel] if al.uniform() < 0.5 else [cel[:3], [cel[0], cel[2], cel[3]]]
                for j, c in enumerate(caras):
                    tt = t * (1 if j == 0 else al.uniform(0.85, 1.15))
                    m.cara([f(*p, 0.045) for p in c], f.dir(0, 0, 1), "cantera", [min(1.0, tt * x) for x in color], [(0.4 + (a - cx), 0.4 + (b - cy)) for a, b in c])
    return X(f_)


def Dintel(u0, u1, y, color=None, alto=0.75):
    """Frontón porfiriano: entablamento con cornisa, ménsulas y tableros labrados."""
    def f_(m, f, n):
        c, Y = color or CANTERA, n.piso + y
        caja(m, f, u0, u1, Y, Y + alto, 0, 0.12, color=c, caras="uUyYD")
        perfil(m, f, u0 - 0.1, u1 + 0.1, [(0, Y + alto), (0.16, Y + alto + 0.04), (0.2, Y + alto + 0.14), (0.36, Y + alto + 0.22), (0.36, Y + alto + 0.3), (0, Y + alto + 0.34)], color=c)
        if lejos():
            return
        k = 3
        for i in range(k):
            a, b = u0 + (u1 - u0) * (i + 0.12) / k, u0 + (u1 - u0) * (i + 0.88) / k
            caja(m, f, a, b, Y + alto * 0.2, Y + alto * 0.8, 0.12, 0.17, color=[0.88 * x for x in c], caras="uUyYD")
        for u in (u0 + 0.08, u1 - 0.08):
            caja(m, f, u - 0.1, u + 0.1, Y - 0.45, Y, 0, 0.2, color=c, caras="uUyD")
    return X(f_)


def Tejas(u0, u1, y, vuelo=0.9, sube=0.55, color=(0.75, 0.24, 0.12)):
    """Visera inclinada de teja de barro."""
    def f_(m, f, n):
        Y = n.piso + y
        a, b = lambda u, e=0.0: f(u, Y + sube + e, 0), lambda u, e=0.0: f(u, Y + e, vuelo)
        paso = (u1 - u0) if lejos() else 0.24
        k = max(1, round((u1 - u0) / paso))
        for i in range(k):
            p, q = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
            t = [c * (1.0 - 0.14 * (i % 3)) for c in color]
            if lejos():
                m.cara([a(p), a(q), b(q), b(p)], f.dir(0, 1, 0.5), "liso", color, [(0.3, 0.3)] * 4)
                continue
            r = [(p + (q - p) * j / 4, 0.08 * math.sin(math.pi * j / 4)) for j in range(5)]
            for v, w in zip(r, r[1:]):
                m.cara([a(*v), a(*w), b(*w), b(*v)], f.dir(0, 1, 0.5), "cantera", t)
            m.cara([b(*v) for v in r], f.dir(0, 0, 1), "cantera", [0.6 * c for c in t])
        caja(m, f, u0, u1, Y - 0.14, Y, vuelo - 0.1, vuelo, "concreto", BLANCA, "uUyYDd")
        m.cara([a(u0), a(u1), b(u1), b(u0)], f.dir(0, -1, 0), "concreto", (0.6, 0.55, 0.5))
        for u, s in ((u0, -1), (u1, 1)):
            m.cara([f(u, Y + sube, 0), f(u, Y, vuelo), f(u, Y - 0.1, 0)], f.dir(s, 0, 0), "concreto", BLANCA, [(0.2, 0.2)] * 3)
    return X(f_)


def RejaAlta(u0, u1, y, alto=1.3, color=FIERRO, onda=0.0):
    """Reja sobre un murete o sobre el pretil."""
    def f_(m, f, n):
        Y = n.piso + y
        for yy in (Y + 0.08, Y + alto - 0.12):
            caja(m, f, u0, u1, yy, yy + 0.03, -0.08, -0.05, "hierro", color, "yYDd")
        if not lejos():
            for u in np.arange(u0 + 0.05, u1, 0.13):
                caja(m, f, u, u + 0.018, Y, Y + alto, -0.08, -0.06, "hierro", color, "uUDd")
    return X(f_)


def Grafos(lista):
    """Pintas: (texto, u, y, alto, color, fuente)."""
    return [L(t, u, y, h, c, fu, None, 0.008) for t, u, y, h, c, fu in lista]


def Fronton(u0, u1, y, color=CANT, alto=0.6):
    """Frontón triangular de cantera sobre un vano."""
    def f_(m, f, n):
        Y, c = n.piso + y, (u0 + u1) / 2
        caja(m, f, u0, u1, Y, Y + 0.14, 0, 0.2, "cantera", color, "uUyYD")
        for a, b in (((u0, Y + 0.14), (c, Y + alto)), ((c, Y + alto), (u1, Y + 0.14))):
            q = [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + 0.16), (a[0], a[1] + 0.16)]
            m.cara([f(*p, 0.2) for p in q], f.dir(0, 0, 1), "cantera", color)
            m.cara([f(*q[3], 0), f(*q[3], 0.2), f(*q[2], 0.2), f(*q[2], 0)], f.dir(0, 1, 0), "cantera", color)
            m.cara([f(*q[0], 0), f(*q[0], 0.2), f(*q[1], 0.2), f(*q[1], 0)], f.dir(0, -1, 0), "cantera", [0.7 * k for k in color])
        m.cara([f(u0, Y + 0.14, 0.06), f(u1, Y + 0.14, 0.06), f(c, Y + alto, 0.06)], f.dir(0, 0, 1), "cantera", [0.85 * k for k in color], [(0.1, 0.1), (0.9, 0.1), (0.5, 0.6)])
    return X(f_)


def Balaustrada(u0, u1, y, color=CANT, remates=()):
    def f_(m, f, n):
        Y = n.piso + y
        balaustres(m, f, u0, u1, Y, color)
        for u in remates:
            caja(m, f, u - 0.16, u + 0.16, Y, Y + 1.05, -0.36, -0.02, "cantera", color, "uUYDd")
            if not lejos():
                P.tubo(m, [f(u, Y + 1.05 + a, -0.19) for a in (0, 0.12, 0.3, 0.42, 0.6)], [0.05, 0.05, 0.16, 0.14, 0.02], 8, "cantera", color)
    return X(f_)


def Ondas(u0, u1, y, k, color, alto=0.5, canto=CANT):
    """Pretil ondulado con su cordón."""
    def f_(m, f, n):
        Y, p = n.piso + y, 24 if lejos() else 72
        h = lambda u: 0.12 + alto * abs(math.sin(math.pi * k * (u - u0) / (u1 - u0)))
        for i in range(p):
            a, b = u0 + (u1 - u0) * i / p, u0 + (u1 - u0) * (i + 1) / p
            for d in (0.0, -0.25):
                m.cara([f(a, Y, d), f(b, Y, d), f(b, Y + h(b), d), f(a, Y + h(a), d)], f.dir(0, 0, 1 if d == 0 else -1), "estuco", color)
            m.cara([f(a, Y + h(a), 0.07), f(b, Y + h(b), 0.07), f(b, Y + h(b), -0.3), f(a, Y + h(a), -0.3)], f.dir(0, 1, 0), "cantera", canto)
            m.cara([f(a, Y + h(a) - 0.12, 0.07), f(b, Y + h(b) - 0.12, 0.07), f(b, Y + h(b), 0.07), f(a, Y + h(a), 0.07)], f.dir(0, 0, 1), "cantera", canto)
    return X(f_)


def Celosia(u0, u1, y0, y1, color=(0.9, 0.9, 0.9)):
    """Pretil de celosía calada."""
    return X(lambda m, f, n: m.plano(lambda u, y: f(u, y, 0.02), u0, u1, n.piso + y0, n.piso + y1, f.dir(0, 0, 1), "celosia", color))



def pieza(m, f, n, q, marco):
    y = n.piso
    t = q["t"]
    if t == "toldo":
        a, b = q["u"]
        toldo(m, f, a, b, y + q["y"], q["alto"], q["vuelo"], q["color"], q["faldon"], curvo=q["curvo"], franja=q["franja"])
        if q["texto"]:
            letras(m, f, q["texto"], (a + b) / 2, y + q["y"] - q["faldon"] * 0.5, q["faldon"] * 0.55, q["vuelo"] + 0.014, rotulos_kit.legible(q["tinta"], [0.8 * k for k in (q["franja"] or q["color"])], 3.0), NEGRITA, min(b - a - 0.3, len(q["texto"]) * q["faldon"] * 0.42))
    elif t == "rotulo":
        cartel(m, f, *q["u"], y + q["y"][0], y + q["y"][1], q["color"], q["textos"], q["d"])
    elif t == "letras":
        letras(m, f, q["texto"], q["u"], y + q["y"], q["alto"], q["d"], q["color"], q["fuente"], q["ancho"])
    elif t == "marquesina":
        (a, b), (y0, y1) = q["u"], q["y"]
        caja(m, f, a, b, y + y0, y + y1, 0, q["vuelo"], q["reg"], q["color"], "uUyYD")
    elif t == "ventana" and q["balcon"]:
        a, b = q["u"]
        balcon(m, f, a - 0.35, b + 0.35, y + q["y"][0] - 0.02, q.get("vuelo", 0.45), 0.95, marco)
    elif t == "mano":
        q["f"](m, f, n)


def casa(nombre, top, color, piezas, lados=None, marco=CANTERA, g=0.16, reg="estuco", zocalo=None, cornisa_=0.0, c_cornisa=None, fajas=(),
         gargola=None, faroles=(), medidores=(), manchas=(), alto=3.3, piedra=None, dentellon=False, clave=False, tinacos=(), pretil=0.5, frentes=None, semilla=None, extra=None, bajo=None, sube=0.0):
    """Receta de un edificio. lados: {índice de lado: piezas}; piedra: juego de sillares ("silleria", "mamposteria") en lugar de estuco.

    zocalo: (alto, color[, región]); fajas: (y0, y1, sale, color); bajo: (alto, color) pinta de otro color la planta baja.
    sube: metros que se levanta el piso, cuando el terreno asoma dentro del local.
    """
    def receta(c):
        todos = {0: piezas, **(lados or {})}
        n = c.edificio(nombre, frentes=frentes or tuple(sorted(todos)), alto=alto, **({"piedra": piedra} if piedra else {}))
        n.piso = round(n.piso + sube, 3)
        n.desde = n.bajo  # los costados llegan al suelo: no quedan huecos negros entre vecinos
        Y = n.piso
        huecos = {}
        for i, ps in todos.items():
            for q in ps:
                if q["t"] == "puerta":
                    huecos.setdefault(i, []).append((n.puerta(*q["u"], q["alto"], q["hoja"], lado=i, libre=q.get("libre", False)), q))
                elif q["t"] == "ventana":
                    huecos.setdefault(i, []).append(((*q["u"], Y + q["y"][0], Y + q["y"][1]), q))
        sem = semilla if semilla is not None else sum(map(ord, nombre))

        def fachada(m, s):
            for i in n.frentes:
                f = n.f[i]
                hs = [h for h, _ in huecos.get(i, [])]
                franjas = []
                if zocalo and len(zocalo) < 3:
                    franjas.append((n.bajo, Y + zocalo[0], zocalo[1]))
                if bajo:
                    franjas.append((Y + zocalo[0] if franjas else n.bajo, Y + bajo[0], bajo[1]))
                muro(s if piedra else m, f, 0, f.largo, n.bajo, Y + top, hs, franjas, color, piedra or reg, desfase=(0, 0) if piedra else (sem % 40 / 10 + i, 0))
                if zocalo and len(zocalo) > 2:
                    cortes = sorted((h[0], h[1]) for h in hs if h[2] < Y + zocalo[0] - 0.02)
                    u = 0.0
                    for a, b in [*cortes, (f.largo, f.largo)]:
                        if a - u > 0.05:
                            caja(m, f, u, a, n.bajo, Y + zocalo[0], 0, 0.05, zocalo[2], zocalo[1], "uUYD")
                        u = b
                for h, q in huecos.get(i, []):
                    c_m = marco if q["marco"] is None else q["marco"]
                    derrame(m, f, h, 0.22, "cantera" if c_m else "estuco", c_m or color)
                    if q["t"] == "ventana":
                        q["hoja"](m, f, h, -0.2)
                        if q["reja"]:
                            reja(m, f, h, 0.03)
                    if q.get("arco"):
                        arco(m, f, h, "estuco", color, q["arco"], g, 0.06, c_m or color, fondo=0.22)
                    elif c_m:
                        jambas(m, f, (h[0], h[1], h[2] if q["t"] == "ventana" else n.bajo + 0.3, h[3]), g, 0.06, c_m, clave=clave, umbral=False)
                        if q["t"] == "ventana" and not q["balcon"]:
                            faja(m, f, h[0] - g - 0.05, h[1] + g + 0.05, h[2] - 0.12, h[2], 0.12, c_m)
                for q in todos.get(i, ()):
                    pieza(m, f, n, q, marco or CANTERA)
                for y0, y1, sale, col in fajas:
                    faja(m, f, 0, f.largo, Y + y0, Y + y1, sale, col)
                if cornisa_:
                    cornisa(m, f, 0, f.largo, Y + top, cornisa_, c_cornisa or marco or CANTERA, dentellon)
                elif not lejos():
                    caja(m, f, 0, f.largo, Y + top - 0.07, Y + top, 0, 0.04, "concreto", [min(1.0, 1.05 * k) for k in (c_cornisa or color)], "uUyD")
            f = n.f[0]
            if gargola:
                gargolas(m, f, gargola[0], Y + gargola[1])
            for u, y in faroles:
                farol(m, f, u, Y + y)
            for u, y in medidores:
                medidor(m, f, u, Y + y)
            for u, d in tinacos:
                tinaco(m, f, u, -d, Y + top - pretil)
            descarapelado(m, f, [(u, Y + y, r) for u, y, r in manchas], sem)
            if extra:
                extra(m, s, n)
        n.exportar(fachada, Y + top, pretil)
    return receta


def redondo(u, d, r):
    return [[-u + r * math.cos(math.pi * (2 * i + 1) / 8), d + r * math.sin(math.pi * (2 * i + 1) / 8)] for i in range(8)]


class Portal:
    """Un módulo con corredor. off: u del primer punto del frente; corredor: su planta en (u, d), con el frente en d = 0."""

    def __init__(self, c, nombre, piso, top, largo, off=0.0, corredor=None, frentes=(0,), alta=None, sigue=None, gradas=0, faldon=(False, False), fondo=4.0, imposta=2.4, techo=4.1, color=(0.95, 0.84, 0.6), cant=(0.84, 0.7, 0.62), zocalo=(0.6, 0.4, 0.14), vigas=(0.3, 0.05, 0.035), cielo=(0.42, 0.07, 0.05), alto_v=2.25):
        self.n = n = c.edificio(nombre, frentes=frentes, alto=3.9)
        self.L, self.alto_v = largo, alto_v
        self.fondo, self.imposta, self.techo = fondo, imposta, techo
        self.color, self.cant, self.zocalo, self.vigas, self.cielo = color, cant, zocalo, vigas, cielo
        self.g = Frente((off, 0), (off + largo, 0))
        self.piso = n.piso = round(piso - n.y if piso else max(n.suelo) + 0.14, 3)
        self.top = round(top - n.y if piso else self.piso + top, 3)
        n.desde = self.piso + self.techo  # las paredes entre módulos no bajan al corredor
        self.q = corredor or [(off, 0), (off + largo, 0), (off + largo, fondo), (off, fondo)]
        n.planta_alta = alta
        self.sigue = None if sigue is None else round(sigue - n.y, 3)  # piso del módulo de la derecha, más alto
        self.gradas, self.faldon = gradas, faldon
        self.ejes, self.ventanas, self.pilas = [], [], []
        pend = (n.suelo[1] - n.suelo[0]) / n.ancho
        self.ras = lambda u: n.suelo[0] + 0.1 + pend * (u + off)
        n.solidos.append(self.solido)

    def peldanos(self):
        return self.gradas or max(1, math.ceil((self.piso - min(self.ras(0), self.ras(self.L))) / 0.17))

    def solido(self, m):
        g, L = self.g, self.L
        q = [[-u, d] for u, d in self.q]
        P.prisma(m, q, self.n.bajo - 0.4, self.piso)
        P.prisma(m, q, self.piso + self.techo, self.top)
        for u, r in self.ejes + self.pilas:
            P.prisma(m, redondo(g.a[0] + u, 0.24, r), self.piso, self.piso + self.techo)
        if self.sigue:
            m.cara([g(L - 1.0, self.piso, 0), g(L, self.sigue, 0), g(L, self.sigue, -self.fondo), g(L - 1.0, self.piso, -self.fondo)], (0, 1, 0), "liso")
        d = self.peldanos() * 0.32 + 0.15
        a, b = self.ras(0) - 0.03, self.ras(L) - 0.03
        m.cara([g(0, a, d), g(L, b, d), g(L, self.piso, 0), g(0, self.piso, 0)], (0, 1, 0), "liso")
        for u, e, y in [q for q, si in zip(((0, -1.0, a), (L, 1.0, b)), self.faldon) if si]:  # gradas que doblan la esquina
            m.cara([g(u, y, d), g(u, self.piso, 0), g(u + e, y - 0.05, 0)], (0, 1, 0), "liso")

    def bajos(self, m, puertas, letreros=()):
        """Corredor: piso, gradas, muro de los locales con su guardapolvo ocre, vigas y cielo."""
        n, g, L, p = self.n, self.g, self.L, self.piso
        q = [[-u, d] for u, d in self.q]
        P.tapa(m, q, p, "concreto", (0.75, 0.66, 0.62))
        P.tapa(m, q, p + self.techo, "estuco", self.cielo, arriba=False)
        if self.sigue:  # dos peldaños hasta el módulo siguiente
            medio = (self.piso + self.sigue) / 2
            caja(m, g, L - 0.4, L, p, medio, -self.fondo, 0, "cantera", (0.88, 0.78, 0.72), "uYD")
            caja(m, g, L - 0.03, L, medio, self.sigue, -self.fondo, 0, "cantera", (0.88, 0.78, 0.72), "uYD")
        k = self.peldanos()
        for i in range(k):
            y = p - 0.16 * (i + 1)
            m.plano(lambda u, e: g(u, y, e), 0, L, i * 0.32, (i + 1) * 0.32, (0, 1, 0), "cantera", (0.88, 0.78, 0.72))
            m.plano(lambda u, t: g(u, t, i * 0.32), 0, L, y, y + 0.16, g.dir(0, 0, 1), "cantera", (0.7, 0.58, 0.52))
        for (a, b), si in zip(((-1, 0), (L, L + 1)), self.faldon):
            for i in range(k if si else 0):
                r, y = (i + 1) * 0.32 * 0.94, p - 0.16 * (i + 1)
                caja(m, g, max(a, -r), min(b, L + r), y - 0.16, y, 0, r, "cantera", (0.88, 0.78, 0.72), "uUYD")
        m.plano(lambda u, t: g(u, t, k * 0.32), 0, L, n.bajo - 0.4, p - 0.16 * k, g.dir(0, 0, 1), "cantera", (0.7, 0.58, 0.52))
        for u, s, si in ((0, -1, self.faldon[0]), (L, 1, self.faldon[1])):
            for i in range(0 if si else k):  # costado de las gradas: sin él se veían huecas por el extremo
                m.plano(lambda e, t, u=u: g(u, t, e), i * 0.32, (i + 1) * 0.32, n.bajo - 0.4, p - 0.16 * (i + 1), g.dir(s, 0, 0), "cantera", (0.7, 0.58, 0.52))
        f = n.f[0]
        muro(m, f, 0, f.largo, p, p + self.techo, puertas, [(p, p + 1.15, self.zocalo), (p + 1.15, p + 1.2, self.color), (p + 1.2, p + 1.25, (0.8, 0.55, 0.25))], self.color)
        for h in puertas:
            derrame(m, f, h, 0.24, "cantera", self.cant)
        if not lejos():
            for u in np.arange(0.4, f.largo, 0.85):
                caja(m, f, u - 0.07, u + 0.07, p + self.techo - 0.2, p + self.techo, 0, self.fondo - 0.4, "corteza", self.vigas, "uUy")
        for t, u, y, alto, color, ancho in letreros:
            letras(m, f, t, u, p + y, alto, 0.01, color, "Arial Bold.ttf", ancho)

    def arqueria(self, m, bordes, pila=(), cierre=(False, False)):
        """Arcos entre los ejes `bordes`; `pila`: ejes con pilar cuadrado en lugar de columna.
        cierre: extremos (u = 0, u = L) que cierra costado(); allí el pilar no lleva cara propia en el plano del muro."""
        g, p, L = self.g, self.piso, self.L

        def pilar(a, b, y0_, y1_, d0, d1, color, caras):
            # La cara del pilar en el plano del costado se peleaba con su muro (z-fighting): solo queda lo que sobresale.
            for u, k, si in ((a, "u", a <= 0 and cierre[0]), (b, "U", b >= L and cierre[1])):
                if si:
                    caras = caras.replace(k, "")
                    if d1 > 0:
                        m.plano(lambda e, y, u=u: g(u, y, e), 0, d1, y0_, y1_, g.dir(-1 if k == "u" else 1, 0, 0), "cantera", color)
            caja(m, g, a, b, y0_, y1_, d0, d1, "cantera", color, caras)
        y0 = p + self.imposta
        self.claros = []
        for a, b in zip(bordes, bordes[1:]):
            a1, b1 = a + (0.42 if a in pila else 0.25), b - (0.42 if b in pila else 0.25)
            flecha = min(1.4, (b1 - a1) / 2)
            h = (a1, b1, y0 - 0.02, y0 + flecha)
            self.claros.append(h)
            arco(m, g, h, "estuco", self.color, flecha, 0.2, 0.05, self.cant, fondo=0.46)
            x, r, seg = (a1 + b1) / 2, (b1 - a1) / 2, 6 if lejos() else 12
            z = [(x - r * math.cos(math.pi * i / seg), y0 + flecha * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
            for s, t in zip(z, z[1:]):  # la cara que mira al corredor
                m.cara([g(*s, -0.46), g(*t, -0.46), g(t[0], p + self.techo, -0.46), g(s[0], p + self.techo, -0.46)], g.dir(0, 0, -1), "estuco", [0.8 * c for c in self.color], [(0.02, 0.02), (0.04, 0.02), (0.04, 0.06), (0.02, 0.06)])
        for i, u in enumerate(bordes):
            if u in pila:
                w = 0.42
                a, b = max(0, u - w), min(L, u + w)
                pilar(a, b, p - 0.1, y0 + 0.02, -0.6, 0.06, self.cant, "uUYdD")
                pilar(a, b, p - 0.1, p + 0.5, -0.64, 0.1, [0.9 * c for c in self.cant], "uUYdD")
                pilar(a, b, y0 - 0.22, y0 + 0.02, -0.64, 0.12, self.cant, "uUyYdD")
                m.plano(lambda x, y: g(x, y, -0.46), a, b, y0, p + self.techo, g.dir(0, 0, -1), "estuco", [0.8 * c for c in self.color])
                continue
            c = g(u, p, -0.24)
            P.torno(m, [(0.3, 0), (0.3, 0.14), (0.25, 0.2), (0.27, 0.26), (0.215, 0.34), (0.2, 1.2), (0.185, self.imposta - 0.36), (0.22, self.imposta - 0.32), (0.2, self.imposta - 0.26), (0.3, self.imposta - 0.12)], 14, "cantera", self.cant, c=c)
            caja(m, g, max(0, u - 0.31), min(L, u + 0.31), y0 - 0.13, y0, -0.54, 0.07, "cantera", self.cant, "uUyYdD")
            caja(m, g, max(0, u - 0.25), min(L, u + 0.25), y0, p + self.techo, -0.46, -0.46, "estuco", [0.8 * c for c in self.color], "d")

    def altos(self, m, ventanas, oculos=(), balcones=(), color=None, mas=()):
        g, p, L = self.g, self.piso, self.L
        y2 = p + self.techo + 0.45
        v = [(u - 0.6, u + 0.6, y2, y2 + self.alto_v) for u in ventanas] + [(a, b, p + c, p + e) for a, b, c, e in mas]
        muro(m, g, 0, L, p + self.imposta, self.top, self.claros + v, color=color or self.color, desfase=(self.n.y * 7 % 4, 0.5))
        faja(m, g, 0, L, y2 - 0.4, y2 - 0.22, 0.07, self.cant)
        for h in v:
            derrame(m, g, h, 0.22, "cantera", self.cant)
            de_vidrio((0.8, 0.82, 0.85), 2)(m, g, h, -0.2)
            portada(m, g, h, 0.2, 0.07, 0.24, color=self.cant)
        for a, b in balcones:
            balcon(m, g, a, b, y2 - 0.02, 0.55, 0.95, self.cant)
        for u in oculos:
            y, seg = y2 + 1.45, 8 if lejos() else 16
            aro = [(math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg)) for i in range(seg + 1)]
            for (a, b), (c, d) in zip(aro, aro[1:]):
                m.cara([g(u, y, 0.012), g(u + 0.26 * a, y + 0.26 * b, 0.012), g(u + 0.26 * c, y + 0.26 * d, 0.012)], g.dir(0, 0, 1), "vidrio", VIDRIO, [(0.4, 0.4), (0.5, 0.4), (0.5, 0.5)])
                m.cara([g(u + 0.25 * a, y + 0.25 * b, 0.07), g(u + 0.25 * c, y + 0.25 * d, 0.07), g(u + 0.42 * c, y + 0.42 * d, 0.05), g(u + 0.42 * a, y + 0.42 * b, 0.05)], g.dir(0, 0, 1), "cantera", self.cant)
                m.cara([g(u + 0.42 * a, y + 0.42 * b, 0), g(u + 0.42 * c, y + 0.42 * d, 0), g(u + 0.42 * c, y + 0.42 * d, 0.05), g(u + 0.42 * a, y + 0.42 * b, 0.05)], g.dir(a, b, 0), "cantera", self.cant)
        cornisa(m, g, 0, L, self.top, 0.8, self.cant)

    def costado(self, m, f, d0, d1, izquierda):
        """Cierre del corredor en un extremo: arco al frente y muro en los locales. f: lado de la planta con los locales."""
        p = self.piso
        e = Frente((self.g.a[0], self.fondo), (self.g.a[0], 0)) if izquierda else Frente((self.g.a[0] + self.L, 0), (self.g.a[0] + self.L, self.fondo))
        a, b = 0.65, self.fondo - 0.65
        h = (a, b, p + self.imposta, p + self.imposta + 1.3)
        muro(m, e, 0, a, self.n.bajo, p + self.imposta, color=self.color)
        muro(m, e, b, self.fondo, self.n.bajo, p + self.imposta, color=self.cant, reg="cantera")  # costado del pilar de esquina
        muro(m, e, 0, self.fondo, p + self.imposta, self.top, [h], color=self.color)
        muro(m, e, a, b, self.n.bajo, p, color=self.cant, reg="cantera")
        arco(m, e, h, "estuco", self.color, 1.3, 0.2, 0.05, self.cant, fondo=0.4)
        for u, s in ((a, 1), (b, -1)):
            m.plano(lambda k, y: e(u, y, -k), 0, 0.4, p, p + self.imposta, e.dir(s, 0, 0), "cantera", self.cant)
        muro(m, f, 0, f.largo, self.n.bajo, self.top, color=self.color)


# ---------------------------------------------------------------- paleta y piezas comunes de los lotes 13 en adelante
BLANCA, HUESO, CREMA, GRISACEA = (0.95, 0.93, 0.88), (0.82, 0.74, 0.6), (0.9, 0.74, 0.5), (0.6, 0.57, 0.52)
CANT, ROSA, TERRACOTA, TURQUESA = (0.95, 0.8, 0.7), (0.72, 0.36, 0.28), (0.82, 0.36, 0.16), (0.12, 0.5, 0.47)
ROJO, AZUL, AMARILLO, VERDE, NARANJA, LIMA = (0.6, 0.03, 0.03), (0.04, 0.12, 0.45), (0.9, 0.62, 0.15), (0.04, 0.16, 0.09), (0.75, 0.2, 0.03), (0.2, 0.55, 0.05)
CLARA, TINTA, NOGAL, FIERRO, ACERO = (0.75, 0.75, 0.73), (0.06, 0.06, 0.07), (0.3, 0.13, 0.06), (0.07, 0.07, 0.08), (0.42, 0.45, 0.46)
abierto = lambda cols=3, baja=0.35: media_cortina(baja, CLARA, cols=cols)
aluminio = de_vidrio((0.5, 0.5, 0.5), 3)
oscura = de_vidrio((0.1, 0.1, 0.1), 3)
madera = de_tableros(NOGAL, 0.5, 4)
cancel = de_reja(FIERRO)
REDONDA = "Arial Rounded Bold.ttf"


VINO, MORADO, PIEDRA, CORAL, CELESTE = (0.22, 0.05, 0.06), (0.38, 0.04, 0.14), (0.75, 0.62, 0.5), (0.75, 0.22, 0.1), (0.4, 0.52, 0.72)
ARENA = (0.85, 0.68, 0.42)


def Azulejo(u0, u1, y0, y1, a=(0.55, 0.22, 0.06), b=(0.85, 0.62, 0.3)):
    """Guardapolvo de azulejo en damero."""
    def f_(m, f, n):
        k, j = max(2, round((u1 - u0) / 0.22)), max(2, round((y1 - y0) / 0.22))
        if lejos():
            m.plano(lambda u, y: f(u, y, 0.02), u0, u1, n.piso + y0, n.piso + y1, f.dir(0, 0, 1), "liso", [(p + q) / 2 for p, q in zip(a, b)])
            return
        for i in range(k):
            for o in range(j):
                p, q = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
                r, t = n.piso + y0 + (y1 - y0) * o / j, n.piso + y0 + (y1 - y0) * (o + 1) / j
                m.cara([f(p, r, 0.02), f(q, r, 0.02), f(q, t, 0.02), f(p, t, 0.02)], f.dir(0, 0, 1), "liso", a if (i + o) % 2 else b)
    return X(f_)


def Poste(u, y0=0.0, y1=2.7):
    """Poste de barbero con franjas."""
    def f_(m, f, n):
        k = 12
        for i in range(k):
            caja(m, f, u - 0.1, u + 0.1, n.piso + y0 + (y1 - y0) * i / k, n.piso + y0 + (y1 - y0) * (i + 1) / k, 0.0, 0.12, "liso", [(0.6, 0.03, 0.03), BLANCA, (0.03, 0.08, 0.4), BLANCA][i % 4], "uUD")
    return X(f_)


def Arquivolta(uc, ancho, y, color=CANTERA, gruesa=0.28):
    """Dovelas labradas alrededor de un arco de medio punto que arranca en y."""
    def f_(m, f, n):
        r, k, Y = ancho / 2, 8 if lejos() else 15, n.piso + y
        for i in range(k):
            a, b = math.pi * i / k, math.pi * (i + 1) / k
            s = 0.1 if i % 2 else 0.15
            p = [(uc + q * math.cos(t), Y + q * math.sin(t)) for q, t in ((r, a), (r + gruesa, a), (r + gruesa, b), (r, b))]
            m.cara([f(u, v, s) for u, v in p], f.dir(0, 0, 1), "estuco", color)
            for g, h in ((0, 1), (1, 2), (2, 3), (3, 0)):
                (u, v), (w, x) = p[g], p[h]
                m.doble([f(u, v, 0), f(w, x, 0), f(w, x, s), f(u, v, s)], f.dir(0, 1, 0), "estuco", [0.8 * c for c in color])
        for e in (-1, 1):
            caja(m, f, uc + e * (r + gruesa / 2) - gruesa / 2, uc + e * (r + gruesa / 2) + gruesa / 2, n.bajo, Y, 0, 0.12, "estuco", color, "uUYD")
    return X(f_)


def Lamina(u0, u1, y0, y1, color=(0.72, 0.73, 0.74)):
    """Lámina acanalada."""
    def f_(m, f, n):
        k = max(2, round((u1 - u0) / (0.8 if lejos() else 0.16)))
        for i in range(k):
            p, q = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
            e, g = (0.02, 0.06) if i % 2 else (0.06, 0.02)
            m.cara([f(p, n.piso + y0, e), f(q, n.piso + y0, g), f(q, n.piso + y1, g), f(p, n.piso + y1, e)], f.dir(0, 0, 1), "liso", color)
    return X(f_)


def Seto(u0, u1, y0, y1, d=0.1, semilla=2):
    """Macizo de hojas pegado al muro."""
    def f_(m, f, n):
        al = np.random.default_rng(semilla)
        for _ in range(int((u1 - u0) * (y1 - y0) * (12 if lejos() else 60))):
            u, y, e = al.uniform(u0, u1 - 0.2), n.piso + al.uniform(y0, y1), al.uniform(0.03, d)
            m.doble([f(u, y, e), f(u + 0.2, y + 0.05, e + 0.04), f(u + 0.17, y + 0.2, e), f(u - 0.02, y + 0.16, e + 0.05)], f.dir(0, 0, 1), "hojas", (0.7, 0.9, 0.5))
    return X(f_)


corrida = lambda u0, u1, y0, y1: V(u0, u1, y0, y1, marco=0, hoja=de_vidrio((0.1, 0.1, 0.1), max(3, round((u1 - u0) / 1.3))))


def Malla_(u0, u1, y0, y1, postes=3.0):
    """Malla ciclónica entre tubos, con guías secas enredadas."""
    def f_(m, f, n):
        Y = n.piso
        k = max(1, round((u1 - u0) / postes))
        for i in range(k + 1):
            u = u0 + (u1 - u0) * i / k
            caja(m, f, u - 0.03, u + 0.03, Y + y0 - 0.1, Y + y1 + 0.25, 0.02, 0.08, "hierro", (1.5, 0.9, 0.6), "uUYDd")
        for y in (y0, y1):
            caja(m, f, u0, u1, Y + y - 0.02, Y + y + 0.02, 0.03, 0.07, "hierro", (1.5, 0.9, 0.6), "yYDd")
        if lejos():
            return
        h, p, g = y1 - y0, 0.16, 0.006
        for s in (1, -1):
            for u in np.arange(u0 - h, u1, p):
                a, b = max(u, u0), min(u + h, u1)
                if b - a < 0.05:
                    continue
                ya, yb = (y0 + a - u, y0 + b - u) if s > 0 else (y1 - a + u, y1 - b + u)
                m.doble([f(a, Y + ya - g, 0.05), f(b, Y + yb - g, 0.05), f(b, Y + yb + g, 0.05), f(a, Y + ya + g, 0.05)], f.dir(0, 0, 1), "hierro", (4.0, 4.0, 4.0))
        al = np.random.default_rng(int(u0 * 7))
        for _ in range(int((u1 - u0) * 14)):
            u, y = al.uniform(u0, u1 - 0.2), Y + y1 - abs(al.normal(0, 0.5))
            m.doble([f(u, y, 0.09), f(u + 0.16, y + 0.05, 0.1), f(u + 0.13, y - 0.16, 0.12), f(u - 0.03, y - 0.14, 0.1)], f.dir(0, 0, 1), "hojas", (0.75, 0.7, 0.4))
    return X(f_)


def Visera(u0, u1, y, color=GRISACEA):
    """Guardasol de concreto inclinado sobre una ventana."""
    def f_(m, f, n):
        Y = n.piso + y
        q = [(0, Y + 0.65), (0, Y), (0.5, Y + 0.0), (0.18, Y + 0.65)]
        m.cara([f(u0, q[3][1], q[3][0]), f(u1, q[3][1], q[3][0]), f(u1, q[2][1], q[2][0]), f(u0, q[2][1], q[2][0])], f.dir(0, 0.5, 1), "concreto", color)
        m.cara([f(u0, Y + 0.65, 0), f(u1, Y + 0.65, 0), f(u1, Y + 0.65, 0.18), f(u0, Y + 0.65, 0.18)], f.dir(0, 1, 0), "concreto", color)
        m.cara([f(u0, Y, 0), f(u1, Y, 0), f(u1, Y, 0.5), f(u0, Y, 0.5)], f.dir(0, -1, 0), "concreto", [0.6 * c for c in color])
        for u, s in ((u0, -1), (u1, 1)):
            m.cara([f(u, y_, d) for d, y_ in q], f.dir(s, 0, 0), "concreto", color)
    return X(f_)
