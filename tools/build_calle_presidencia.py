"""Palacio Municipal: dos alas con portal frente a la plaza. Referencias: refs/calles/04_presidencia.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_presidencia.py [-- PalacioReloj ...]

Ala sur, desde 25 de Julio: PalacioPoniente, PalacioAntiguo (la parte vieja, más baja y con pináculos), PalacioSur y
PalacioEsquina. Ala oriente: PalacioReloj (la esquina, con su espadaña) y PalacioOriente (balcón central con escudo).
El corredor se recorre entero: entre módulos hay rampas donde se ven peldaños. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_kit import *
from fachadas_tipos import Portal

CREMA, OCRE, CANT = (0.95, 0.84, 0.6), (0.6, 0.4, 0.14), (0.84, 0.7, 0.62)
MADERA_P = (0.36, 0.15, 0.07)
FONDO = 4.0  # ancho del corredor


def puerta_arco(m, f, h, d):
    """Portón de madera con medio punto de cantera encima."""
    de_tableros(MADERA_P, 0.0, 4)(m, f, (h[0], h[1], h[2], h[3] - 0.6), d)
    m.plano(lambda u, y: f(u, y, d), h[0], h[1], h[3] - 0.6, h[3], f.dir(0, 0, 1), "estuco", CREMA)


def vidriera(m, f, h, d):
    """Puerta de dos hojas con vidrio arriba y tablero abajo."""
    de_tableros(MADERA_P, 0.0, 1)(m, f, (h[0], h[1], h[2], h[2] + 0.95), d)
    de_vidrio(MADERA_P, 2)(m, f, (h[0], h[1], h[2] + 0.95, h[3]), d)


def marcos(m, f, huecos):
    for h in huecos:
        jambas(m, f, h, 0.2, 0.07, CANT, clave=False, umbral=False)


def antiguo(nombre, piso, puertas, extremo):
    def receta(c):
        s = Portal(c, nombre, piso, 20.35, 15.5, sigue=12.42 if extremo else 12.7, frentes=(0, 3) if extremo else (0,), alta=[(0, 0), (15.5, 0), (15.5, 8.4), (0, 8.4)])
        n, g = s.n, s.g
        ps = [n.puerta(a, b, h, hoja) for a, b, h, hoja in puertas]
        n.rampas.clear()
        bordes = [0.0, 3.1, 6.2, 9.3, 12.4, 15.5]
        pila = (0.0,) if extremo else (15.5,)
        s.ejes = [(u, 0.26) for u in bordes if u not in pila]
        s.pilas = [(u, 0.42) for u in pila]

        def fachada(m, _):
            s.bajos(m, ps, [("ARCHIVO MUNICIPAL", 5.4, 3.2, 0.2, NEGRO, 2.6)] if extremo else [("TESORERÍA", 10.6, 3.2, 0.2, NEGRO, 1.6)])
            marcos(m, n.f[0], ps)
            s.arqueria(m, bordes, pila, (extremo, False))
            vent = [1.55, 7.75, 13.95]
            s.altos(m, vent, (), [(u - 1.0, u + 1.0) for u in vent])
            for u in vent:  # pináculos del remate
                for e in (-1.0, 1.0):
                    P.torno(m, [(0.16, 0), (0.16, 0.2), (0.08, 0.28), (0.2, 0.5), (0.17, 0.68), (0.04, 0.85), (0, 0.95)], 8, "cantera", CANT, c=g(u + e, s.top, -0.18))
                perfil(m, g, u - 0.9, u + 0.9, [(0, s.top), (0.05, s.top + 0.1), (0.05, s.top + 0.35), (0.12, s.top + 0.42), (0, s.top + 0.46)], color=CANT)
            farol(m, g, 6.2, s.piso + 4.0)
            if not extremo:
                pilastra(m, g, 15.14, 0.72, s.piso - 0.2, s.top - 0.35, 0.16, CANT, 0.6, 0.3)
                farol(m, g, 12.4, s.piso + 4.0)
            else:
                s.costado(m, n.f[3], 0, 0, True)
            descarapelado(m, g, [(4.6, s.piso + 5.2, 0.3), (10.9, s.piso + 6.5, 0.35)], 80 + extremo)
        n.exportar(fachada, s.top)
    return receta


ALTO_PALACIO = 21.35


def palacio_sur(c):
    s = Portal(c, "PalacioSur", 12.7, ALTO_PALACIO, 14.7, sigue=12.95, alta=[(0, 0), (14.7, 0), (14.7, 11.4), (0, 11.4)])
    n, g = s.n, s.g
    ps = [n.puerta(1.6, 2.9, 2.7, vidriera), n.puerta(5.6, 7.6, 3.2, de_tableros(MADERA_P, 0.5, 4)), n.puerta(10.4, 11.7, 2.7, vidriera)]
    n.rampas.clear()
    bordes = [0.5, 4.05, 7.6, 11.15, 14.7]
    s.ejes = [(u, 0.26) for u in bordes[1:]]
    s.pilas = [(0.5, 0.42)]

    def fachada(m, _):
        s.bajos(m, ps, [("PRESIDENCIA MUNICIPAL", 6.6, 3.6, 0.22, NEGRO, 3.4)])
        marcos(m, n.f[0], ps)
        s.arqueria(m, bordes, (0.5,))
        s.altos(m, [4.8, 8.7], (), [(3.8, 5.8), (7.7, 9.7)])
        farol(m, g, 7.6, s.piso + 4.0)
        farol(m, g, 2.2, s.piso + 4.0)
        descarapelado(m, g, [(12.4, s.piso + 5.9, 0.35), (1.6, s.piso + 7.2, 0.3)], 83)
        for u in (3.2, 10.6):
            P.torno(m, [(0.04, 0), (0.1, 0.1), (0.1, 0.3), (0, 0.36)], 6, "aluminio", c=g(u, s.top, -0.2))
    n.exportar(fachada, s.top)


def palacio_esquina(c):
    L = 14.69
    s = Portal(c, "PalacioEsquina", 12.95, ALTO_PALACIO, L, corredor=[(0, 0), (L, 0), (12.1, FONDO), (0, FONDO)], alta=[(0, 0), (L, 0), (7.3, 11.4), (0, 11.4)])
    n, g = s.n, s.g
    ps = [n.puerta(2.0, 3.3, 2.7, vidriera), n.puerta(5.2, 6.5, 2.7, vidriera), n.puerta(8.4, 9.7, 2.7, vidriera)]
    n.rampas.clear()
    bordes = [0.0, 3.55, 7.1, 10.65, L - 0.42]
    s.ejes = [(u, 0.26) for u in bordes[:-1]]
    s.pilas = [(L - 0.42, 0.42)]

    def fachada(m, _):
        s.bajos(m, ps, [("REGISTRO CIVIL", 4.2, 3.3, 0.2, NEGRO, 2.2)])
        marcos(m, n.f[0], ps)
        s.arqueria(m, bordes, (L - 0.42,))
        s.altos(m, [1.2, 4.9, 8.8, 12.3], (), [(0.2, 5.9), (7.8, 9.8), (11.1, L - 0.05)])
        farol(m, g, 7.1, s.piso + 4.0)
        pilastra(m, g, L - 0.36, 0.72, s.piso - 0.3, s.top - 0.35, 0.1, CANT, 0.6, 0.3)
        descarapelado(m, g, [(6.9, s.piso + 6.4, 0.3)], 84)
    n.exportar(fachada, s.top)


def palacio_reloj(c):
    """Esquina de la plaza, rematada por una espadaña con su campana."""
    L = 13.4
    s = Portal(c, "PalacioReloj", 12.95, ALTO_PALACIO, L, gradas=5, off=-2.54, corredor=[(-2.54, 0), (L - 2.54, 0), (L - 2.54, FONDO), (0, FONDO)], alta=[(-2.54, 0), (L - 2.54, 0), (L - 2.54, 11.4), (4.76, 11.4)])
    n, g = s.n, s.g
    ps = [n.puerta(1.9, 3.3, 3.2, puerta_arco), n.puerta(4.9, 6.3, 2.75, vidriera), n.puerta(7.3, 8.7, 2.75, vidriera)]
    n.rampas.clear()
    bordes = [0.42, 4.75, 9.05, L]
    s.ejes = [(u, 0.26) for u in bordes[1:]]
    s.pilas = [(0.42, 0.42)]

    def fachada(m, _):
        s.bajos(m, ps, [("BIBLIOTECA PÚBLICA", 6.8, 3.25, 0.22, NEGRO, 3.0)])
        marcos(m, n.f[0], ps)
        s.arqueria(m, bordes, (0.42,))
        s.altos(m, [2.2, 7.1], (11.9,), [(0.05, 3.3), (6.1, 8.1)])
        pilastra(m, g, 0.36, 0.72, s.piso - 0.3, s.top - 0.35, 0.1, CANT, 0.6, 0.3)
        farol(m, g, 4.75, s.piso + 4.0)
        farol(m, g, 9.05, s.piso + 4.0)
        # Espadaña de la esquina.
        t = s.top
        caja(m, g, 0.1, 1.5, t, t + 0.5, -1.4, 0.05, color=CANT, caras="uUYdD")
        for a, b in ((0.2, 0.5), (1.1, 1.4)):
            caja(m, g, a, b, t + 0.5, t + 1.75, -0.95, -0.35, color=CANT, caras="uUdD")
        caja(m, g, 0.1, 1.5, t + 1.75, t + 2.0, -1.05, -0.25, color=CANT, caras="uUyYdD")
        P.torno(m, [(0.62, 0), (0.6, 0.2), (0.4, 0.5), (0.14, 0.66), (0.12, 0.8), (0.18, 0.95), (0.05, 1.1), (0, 1.2)], 12, "cantera", CANT, c=g(0.8, t + 2.0, -0.65))
        P.torno(m, [(0.25, 0), (0.2, 0.1), (0.16, 0.35), (0.06, 0.46), (0.02, 0.75)], 10, "hierro", (3.0, 2.2, 1.0), c=g(0.8, t + 0.95, -0.65))
        descarapelado(m, g, [(4.4, s.piso + 6.9, 0.3), (10.2, s.piso + 5.1, 0.25)], 85)
    n.exportar(fachada, s.top)


def palacio_oriente(c):
    """Balcón central con el escudo, entre óculos."""
    n0 = c.negocios["PalacioOriente"]
    L = n0["ancho"]
    s = Portal(c, "PalacioOriente", 12.95, ALTO_PALACIO, L, gradas=5, frentes=(0, 1), alta=[(0, 0), (L, 0), (L, 10.1), (0, 10.1)])
    n, g = s.n, s.g

    def zaguan(m, f, h, d):  # portón entreabierto: detrás solo hay sombra
        de_tableros(MADERA_P, 0.0, 5)(m, f, h, d)
    ps = [n.puerta(1.5, 2.8, 2.75, vidriera), n.puerta(5.2, 7.6, 3.35, zaguan), n.puerta(10.2, 11.5, 2.75, vidriera), n.puerta(13.6, 14.9, 2.75, vidriera), n.puerta(17.6, 19.0, 3.2, puerta_arco)]
    n.rampas.clear()
    bordes = [0.0, 4.25, 8.5, 12.75, 17.0, L - 0.42]
    s.ejes = [(u, 0.26) for u in bordes[:-1]]
    s.pilas = [(L - 0.42, 0.42)]

    def fachada(m, _):
        s.bajos(m, ps, [("MUSEO DE LA CIUDAD", 8.9, 2.4, 0.15, NEGRO, 2.0), ("TURISMO", 14.25, 3.2, 0.2, NEGRO, 1.4)])
        marcos(m, n.f[0], ps)
        s.arqueria(m, bordes, (L - 0.42,), (False, True))
        x = 6.4
        s.altos(m, [x - 0.95, x + 0.95, 19.1], (1.4, 12.9), [(x - 2.1, x + 2.1), (18.0, 20.2)])
        for u in (4.25, 8.5, 17.0):
            farol(m, g, u, s.piso + 4.0)
        # Escudo con guirnaldas y pináculos sobre el balcón central.
        y = s.piso + 7.45
        caja(m, g, x - 1.9, x + 1.9, y, y + 0.14, 0, 0.16, color=CANT, caras="uUyYD")
        seg = 8 if lejos() else 18
        for r, z, tono in ((0.5, 0.14, 1.0), (0.36, 0.2, 0.85)):
            aro = [(x + r * 0.85 * math.cos(2 * math.pi * i / seg), y + 0.62 + r * math.sin(2 * math.pi * i / seg)) for i in range(seg + 1)]
            for p, q in zip(aro, aro[1:]):
                m.cara([g(x, y + 0.62, z), g(*p, z), g(*q, z)], g.dir(0, 0, 1), "cantera", [tono * k for k in CANT])
                m.cara([g(*p, 0), g(*q, 0), g(*q, z), g(*p, z)], g.dir((p[0] + q[0]) / 2 - x, (p[1] + q[1]) / 2 - y - 0.62, 0), "cantera", CANT)
        for e in (-1, 1):
            P.torno(m, [(0.13, 0), (0.07, 0.1), (0.16, 0.3), (0.13, 0.45), (0.03, 0.6), (0, 0.68)], 8, "cantera", CANT, c=g(x + e * 1.55, y + 0.14, 0.08))
            if not lejos():
                for k in range(4):
                    caja(m, g, x + e * (0.62 + k * 0.17) - 0.1, x + e * (0.62 + k * 0.17) + 0.1, y + 0.2, y + 0.62 - k * 0.1, 0, 0.1, color=CANT, caras="uUyYD")
        pilastra(m, g, L - 0.36, 0.72, s.piso - 0.6, s.top - 0.35, 0.1, CANT, 0.6, 0.3)
        s.costado(m, n.f[1], 0, 0, False)
        descarapelado(m, g, [(15.6, s.piso + 5.6, 0.35), (10.6, s.piso + 6.9, 0.3)], 86)
    n.exportar(fachada, s.top)


RECETAS = {"PalacioPoniente": antiguo("PalacioPoniente", 12.12, [(1.2, 2.5, 2.7, vidriera), (8.6, 10.2, 3.2, puerta_arco), (12.6, 13.9, 2.7, vidriera)], True),
           "PalacioAntiguo": antiguo("PalacioAntiguo", 12.42, [(1.6, 2.9, 2.7, vidriera), (5.6, 7.2, 3.2, puerta_arco), (9.9, 11.2, 2.7, vidriera)], False),
           "PalacioSur": palacio_sur, "PalacioEsquina": palacio_esquina, "PalacioReloj": palacio_reloj, "PalacioOriente": palacio_oriente}

if __name__ == "__main__":
    Calle("presidencia").construir(RECETAS)
