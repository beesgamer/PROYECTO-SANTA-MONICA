"""Calle mariano_silva: Mariano Silva y Aceves, de la plaza a Benito Juárez. Referencias: refs/calles/02_mariano_silva.

    /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/build_calle_mariano_silva.py [-- CasaRoja ...]

Acera oriente (Block_Centro_14), desde la plaza: CasonaCostado (sigue a CasonaDelBanco, de la calle hidalgo),
EdificioBlancoMuro, EdificioBlancoVitrina y RestauranteVerde. Acera poniente (Block_Centro_10), desde Juárez:
CasonaDePiedra, CasaNaranja, CasaRoja, Financiera, LocalOcre, LocalMarquesina y MuroDelPortal.
Las marcas son ficticias. Sin luces.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fachadas_kit import *

BLANCA = (1.0, 1.0, 1.0)
CAL = (0.97, 0.96, 0.95)
COPPER = "/System/Library/Fonts/Supplemental/Copperplate.ttc"
CASONA = 14.301  # cota del arranque de CasonaDelBanco: sus molduras siguen aquí
REMATE_PORTAL = 22.83  # cota del muro alto que asoma sobre el portal sur


# ==================================================================== acera oriente
def casona_costado(c):
    n = c.edificio("CasonaCostado", alto=3.4)
    f, L, off = n.f[0], n.ancho, CASONA - n.y
    top, piso2 = 9.7 + off, 4.95 + off
    cant, cal = (1.0, 0.9, 0.82), (0.92, 0.84, 0.8)
    ejes = [L * k for k in (1 / 6, 0.5, 5 / 6)]
    vent = [(x - 0.6, x + 0.6, 1.2, 3.45) for x in ejes]

    def fachada(m, s):
        muro(s, f, 0, L, n.bajo, piso2 - 0.35, vent)
        muro(m, f, 0, L, piso2 - 0.35, top - 0.5, [(x - 0.6, x + 0.6, piso2 + 0.1, piso2 + 2.75) for x in ejes], color=cal)
        faja(m, f, 0, L, n.bajo, 0.62, 0.07, (0.85, 0.82, 0.8))
        for y in (0.95, 1.75, 2.55):  # hiladas rehundidas
            faja(m, f, 0, L, y, y + 0.025, 0.012, (0.5, 0.42, 0.36))
        for h in vent:
            ventana_rejada(m, s, f, h, cant, 4.5 + off)
        cornisa(m, f, 0, L, piso2, 0.8, cant)
        faja(m, f, 0, L, 6.75 + off, 6.9 + off, 0.04, cant)
        faja(m, f, 0, L, 8.35 + off, 8.5 + off, 0.05, cant)
        cornisa(m, f, 0, L, top, 1.15, cant, dentellon=True)
        for u in (0.22, L / 3, 2 * L / 3, L - 0.22):
            pilastra(m, f, u, 0.4, piso2, top - 0.4, 0.1, cant, 0.3, 0.45)
            if not lejos():
                for j in range(5):
                    caja(m, f, u - 0.26, u + 0.26, piso2 + 0.45 + j * 0.62, piso2 + 0.75 + j * 0.62, 0, 0.13, color=cant, caras="uUyYD")
        balaustres(m, f, 0.1, L - 0.1, top, cant, L / 3)
        for x in ejes:
            vano_porfiriano(m, f, x, piso2, cant, cal)
        mufa(m, f, L - 0.6, 3.0, 5.2)
    n.exportar(fachada, top)


def blanco(n, m, huecos, vitrinas):
    """Edificio blanco contemporáneo: planta baja de cristal y caja ciega volada. Cota de la caja común a los dos módulos."""
    f, L, off = n.f[0], n.ancho, 14.83 - n.y
    y0, top = 3.75 + off, 8.3 + off
    muro(m, f, 0, L, n.bajo, y0, huecos + vitrinas, color=CAL)
    for h in huecos:
        derrame(m, f, h, 0.24, "estuco", CAL)
    for h in vitrinas:
        ventana(m, f, h, 0.2, 4, 0.74, (1.5, 1.75, 1.75), (0.55, 0.55, 0.54), "estuco", CAL)
    muro(m, f, 0, L, y0, top, color=CAL, d=0.42, desfase=(n.y * 3 % 4, 1.0))
    m.plano(lambda u, k: f(u, y0, k), 0, L, 0, 0.42, f.dir(0, -1, 0), "estuco", (0.75, 0.74, 0.73))
    m.plano(lambda u, k: f(u, top, k), 0, L, 0, 0.42, f.dir(0, 1, 0), "concreto")
    for u, k in ((0, -1), (L, 1)):
        m.plano(lambda d, y: f(u, y, d), 0, 0.42, y0, top, f.dir(k, 0, 0), "estuco", CAL)
    if not lejos():
        for u in np.arange(1.2, L, 2.4):  # luminarias embutidas, apagadas
            P.torno(m, [(0.0, -0.03), (0.1, -0.03), (0.11, 0.0)], 8, "aluminio", c=f(u, y0, 0.24))
    return y0, top


def edificio_blanco_muro(c):
    n = c.edificio("EdificioBlancoMuro")
    p = n.puerta(5.3, 6.7, 3.2, de_vidrio(ALUMINIO, 1))
    v = [(7.2, 12.6, n.piso + 0.3, 3.45)]
    top = 8.3

    def fachada(m, s):
        blanco(n, m, [p], v)
        f = n.f[0]
        if not lejos():
            caja(m, f, 4.85, 5.02, n.piso + 1.3, n.piso + 1.6, 0, 0.05, "liso", (0.1, 0.1, 0.11), "uUyYD")
        descarapelado(m, f, [(2.4, 1.5, 0.1), (0.5, 0.5, 0.16)], 21)
        lamina(m, f, 1.2, 2.0, 2.2, 2.6, 0.015, "liso", (0.2, 0.28, 0.4))
        letras(m, f, "SE RENTA", 1.6, 2.4, 0.12, 0.02, BLANCA)
    n.exportar(fachada, top)


def edificio_blanco_vitrina(c):
    n = c.edificio("EdificioBlancoVitrina")
    top = 8.3 + 14.83 - n.y
    v = [(0.4, 6.0, n.piso + 0.3, 3.15), (6.7, 12.3, n.piso + 0.3, 3.15)]

    def fachada(m, s):
        blanco(n, m, [], v)
        mufa(m, n.f[0], 12.75, 2.5, 5.5)
        descarapelado(m, n.f[0], [(12.7, 0.5, 0.2)], 22)
    n.exportar(fachada, top)


def restaurante_verde(c):
    """Esquina con Juárez: zócalo verde con visera, planta alta amarilla y faldón de lámina con teja."""
    n = c.edificio("RestauranteVerde", frentes=(0, 1, 2))
    verde, ama, top = (0.015, 0.17, 0.06), (0.88, 0.62, 0.27), 7.5
    f, g, k = n.f[:3]
    p1 = n.puerta(6.0, 8.5, 2.5, de_cortina((0.35, 0.3, 0.33)))
    p2 = n.puerta(10.3, 12.4, 2.5, de_tableros((0.28, 0.13, 0.07), 0.0, 3))
    p3 = n.puerta(1.3, 3.2, 2.5, de_vidrio((0.3, 0.2, 0.14), 2), lado=2)
    vg = (2.0, 4.6, n.piso + 0.85, n.piso + 2.4)

    def fachada(m, s):
        altas = {0: [(0.7, 1.9), (3.0, 4.6), (6.2, 8.2), (9.8, 12.2)], 1: [(1.7, 4.9)], 2: [(1.2, 3.4)]}
        for i, q, bajos in ((0, f, [p1, p2]), (1, g, [vg]), (2, k, [p3])):
            L = q.largo
            va = [(a, b, 4.75, 6.05) for a, b in altas[i]]
            muro(m, q, 0, L, n.bajo, 3.45, bajos, color=verde, desfase=(i * 1.3, 0.3))
            muro(m, q, 0, L, 3.45, top, va, color=ama, desfase=(i * 0.7, 0))
            for h in bajos:
                if h is not vg:
                    derrame(m, q, h, 0.24, "estuco", verde)
            for h in va:
                ventana(m, q, h, 0.16, 3 if h[1] - h[0] > 1.5 else 2, 0.5, VIDRIO, (0.06, 0.28, 0.3), "estuco", ama)
                if not lejos():
                    m.cara([q(h[0] + 0.06, h[2], -0.15), q(h[0] + (h[1] - h[0]) * 0.45, h[2], -0.15), q(h[0] + (h[1] - h[0]) * 0.4, h[3], -0.15), q(h[0] + 0.06, h[3], -0.15)], q.dir(0, 0, 1), "lona", (0.4, 0.2, 0.1))
            caja(m, q, 0, L, 3.35, 3.55, 0, 0.6, "estuco", (0.02, 0.22, 0.12), "uUyYD")
            # Faldón inclinado de lámina y bocateja encima.
            m.plano(lambda u, t: q(u, 6.75 + t * 0.94, 0.45 - t * 0.35), 0, L, 0, 0.8, q.dir(0, 0.35, 0.94), "cortina", (0.28, 0.33, 0.42))
            m.plano(lambda u, t: q(u, 6.75, t), 0, L, 0, 0.45, q.dir(0, -1, 0), "liso", (0.2, 0.2, 0.22))
            caja(m, q, 0, L, 7.44, 7.62, -0.1, 0.24, "azotea", (0.75, 0.3, 0.2), "uUyYD")
        ventana(m, g, vg, 0.12, 1, None, VIDRIO, (0.85, 0.85, 0.83), "estuco", verde)
        faja(m, g, vg[0] - 0.12, vg[1] + 0.12, vg[3], vg[3] + 0.12, 0.05, (0.9, 0.9, 0.88), "liso")
        letras(m, g, "RESTAURANTE", g.largo / 2, 6.98, 0.3, 0.45, (0.85, 0.8, 0.65), COPPER, 2.6)
        letras(m, f, "EL PATIO VERDE", 6.5, 6.98, 0.3, 0.45, (0.85, 0.8, 0.65), COPPER, 3.4)
        farol(m, g, 0.5, 5.0)
        farol(m, f, 9.1, 5.0)
        if not lejos():
            # Tanque de gas sobre la visera y equipo de aire.
            P.tubo(m, [f(0.7, 3.8, 0.3), f(0.85, 3.8, 0.3), f(2.3, 3.8, 0.3), f(2.45, 3.8, 0.3)], [0.12, 0.24, 0.24, 0.12], 12, "aluminio", (1, 1, 1), tapas=True)
            caja(m, f, 4.9, 5.7, 4.3, 4.9, 0.1, 0.42, "aluminio", (1, 1, 0.98), "uUyYDd")
            lamina(m, g, 0.5, 1.5, 2.7, 2.9, 0.015, "liso", (0.9, 0.9, 0.88))
            letras(m, g, "AV. BENITO JUÁREZ", 1.0, 2.8, 0.075, 0.02, NEGRO, ancho=0.85)
            P.tubo(m, [f(9.3, 3.35, 0.06), f(9.3, 2.3, 0.06)], 0.03, 6, "aluminio", (0.2, 0.5, 0.3))
        descarapelado(m, f, [(4.2, 0.4, 0.2), (9.4, 1.2, 0.14), (5.4, 6.4, 0.2)], 23)
        medidor(m, f, 9.6, 1.8)
    n.exportar(fachada, top, 0.4)


# ==================================================================== acera poniente
def casona_de_piedra(c):
    """Casona de un piso en la esquina con Juárez: piedra braza, marcos de cantera y portón tallado."""
    n = c.edificio("CasonaDePiedra", frentes=(0, 3, 4, 5), piedra="mamposteria", alto=3.6)
    f, top, cant = n.f[0], 6.4, (0.98, 0.9, 0.8)
    v1 = (2.7, 4.2, n.piso + 0.75, n.piso + 3.4)
    porton = n.puerta(8.2, 9.85, 3.35, de_tableros((0.36, 0.12, 0.05), 0.85, 3))
    lado = (1.1, 2.6, n.piso + 0.75, n.piso + 3.3)

    def fachada(m, s):
        for i, hs in ((0, [v1, porton]), (3, [lado]), (4, []), (5, [])):
            q = n.f[i]
            L = q.largo
            muro(s, q, 0, L, n.bajo, top, hs)
            faja(m, q, 0, L, n.bajo, 0.72, 0.08, (0.9, 0.82, 0.74))
            tramos = [(0, L)] if i else [(0, v1[0] - 0.3), (v1[1] + 0.3, porton[0] - 0.3), (porton[1] + 0.3, L)]
            for a, b in tramos if i != 3 else [(0, lado[0] - 0.3), (lado[1] + 0.3, L)]:
                perfil(m, q, a, b, [(0, 1.75), (0.09, 1.79), (0.12, 1.88), (0.06, 1.95), (0, 1.97)], color=cant)
            cornisa(m, q, 0, L, top, 1.0, cant, dentellon=True)
            faja(m, q, 0, L, top - 0.95, top - 0.82, 0.05, cant)
        for q, h in ((f, v1), (n.f[3], lado)):
            derrame(m, q, h, 0.26, "cantera", cant)
            hojas_puerta(m, q, h, -0.25, "tablas", (0.34, 0.16, 0.09))
            reja(m, q, h, 0.03)
            portada(m, q, h, 0.26, 0.11, 0.4, color=cant)
            faja(m, q, h[0] - 0.34, h[1] + 0.34, h[2] - 0.2, h[2], 0.2, cant)
        derrame(m, f, porton, 0.26, "cantera", cant)
        portada(m, f, porton, 0.3, 0.14, 0.45, color=cant)
        for u in (7.35, 10.52):  # pilastras pareadas que flanquean la entrada
            pilastra(m, f, u, 0.46, n.bajo, top - 0.4, 0.14, cant, 0.0, 0.4)
            if not lejos():
                for t in (-0.1, 0.1):
                    caja(m, f, u + t - 0.035, u + t + 0.035, 1.0, top - 0.95, 0.14, 0.17, color=[1.05 * x for x in cant], caras="uUyYD")
        # Pretil más alto en la esquina.
        for i in (4, 5):
            q = n.f[i]
            caja(m, q, 0, q.largo, top, top + 0.45, -0.3, 0, color=cant, caras="uUYDd")
        farol(m, n.f[5], 1.4, 4.5)
        farol(m, n.f[4], 1.2, 4.5)
        if not lejos():
            q = n.f[4]
            lamina(m, q, 3.2, 4.2, 2.75, 2.95, 0.02, "liso", (0.9, 0.9, 0.88))
            letras(m, q, "AV. BENITO JUÁREZ", 3.7, 2.85, 0.075, 0.026, NEGRO, ancho=0.85)
            letras(m, f, "46", 7.8, 3.0, 0.15, 0.02, NEGRO)
    n.exportar(fachada, top)


ROJA, NARANJA = (0.56, 0.105, 0.055), (0.74, 0.235, 0.05)


def puerta_reja(m, f, h, d):
    """Cancel de vidrio tras una reja negra."""
    de_vidrio((0.06, 0.06, 0.065), 2)(m, f, h, d)
    reja(m, f, h, d + 0.08)


def casa_naranja(c):
    n = c.edificio("CasaNaranja")
    f, top, cant = n.f[0], 5.75, (0.72, 0.64, 0.56)
    p = n.puerta(1.15, 2.4, 3.1, puerta_reja)

    def fachada(m, s):
        muro(m, f, 0, n.ancho, n.bajo, top, [p], [(4.35, top, (0.9, 0.83, 0.76))], NARANJA)
        derrame(m, f, p, 0.24, "estuco", NARANJA)
        jambas(m, f, (p[0], p[1], n.bajo, p[3]), 0.2, 0.08, cant, clave=False)
        copete(m, f, p, 0.2, 0.14, cant)
        descarapelado(m, f, [(3.4, 4.4, 0.35), (0.5, 4.3, 0.3), (2.9, 4.35, 0.2), (0.35, 0.4, 0.25)], 41, "estuco", (0.92, 0.85, 0.78))
        cornisa(m, f, 0, n.ancho, top, 0.5, (0.8, 0.4, 0.22))
        medidor(m, f, 0.5, 1.6)
        if not lejos():
            letras(m, f, "40", 2.85, 3.1, 0.14, 0.01, (0.9, 0.88, 0.8))
    n.exportar(fachada, top)


def casa_roja(c):
    n = c.edificio("CasaRoja")
    f, top, cant = n.f[0], 5.85, (0.72, 0.64, 0.56)
    p1 = n.puerta(1.0, 2.25, 3.1, puerta_reja)
    p2 = n.puerta(4.6, 6.4, 2.75, de_cortina((0.85, 0.82, 0.78)))

    def fachada(m, s):
        muro(m, f, 0, n.ancho, n.bajo, top, [p1, p2], [(4.9, top, (0.85, 0.62, 0.52))], ROJA)
        for h in (p1, p2):
            derrame(m, f, h, 0.24, "estuco", ROJA)
        jambas(m, f, (p1[0], p1[1], n.bajo, p1[3]), 0.2, 0.08, cant, clave=False)
        copete(m, f, p1, 0.2, 0.14, cant)
        farol(m, f, 0.25, 4.5)
        descarapelado(m, f, [(7.5, 1.1, 0.62), (8.3, 0.6, 0.42), (7.0, 3.3, 0.3), (6.75, 0.5, 0.3), (4.2, 2.9, 0.22), (3.2, 0.5, 0.35), (2.9, 4.9, 0.4), (8.2, 4.6, 0.35)], 42)
        descarapelado(m, f, [(5.2, 4.9, 0.4), (7.0, 4.95, 0.45), (1.2, 4.95, 0.3), (3.6, 3.6, 0.16)], 43, "estuco", (0.92, 0.82, 0.74), 0.003)
        cornisa(m, f, 0, n.ancho, top, 0.5, (0.8, 0.42, 0.3))
        caja(m, f, 4.5, 6.5, 4.25, 4.33, 0, 0.12, "concreto", caras="uUyYD")
        if not lejos():
            letras(m, f, "38", 2.7, 3.1, 0.14, 0.01, (0.9, 0.88, 0.8))
            for k in range(3):  # cables viejos grapados
                P.tubo(m, [f(u, 4.55 + 0.07 * k + 0.05 * math.sin(u * 2 + k), 0.02) for u in np.linspace(0.6, 8.8, 14)], 0.008, 3, "liso", NEGRO)
        medidor(m, f, 2.95, 1.6)
    n.exportar(fachada, top)


def financiera(c):
    n = c.edificio("Financiera")
    f, L, top = n.f[0], n.ancho, 5.5
    rojo, azul, gris = (0.42, 0.02, 0.025), (0.06, 0.12, 0.32), (0.62, 0.62, 0.62)

    def hoja(m, f, h, d):
        cortina(m, f, *h[:4], d, (1.35, 1.35, 1.35))
        a, b = h[0] + 0.07, h[1] - 0.07
        for y0, y1, t in ((h[2] + 0.1, 1.15, rojo), (1.22, 1.4, azul)):
            m.plano(lambda u, y: f(u, y, d + 0.012), a, b, y0, y1, f.dir(0, 0, 1), "cortina", t, (-h[0], -h[2]))
    ps = [n.puerta(a, b, 2.75, hoja) for a, b in ((0.7, 3.0), (3.6, 6.9), (7.7, 11.3))]

    def fachada(m, s):
        muro(m, f, 0, L, n.bajo, top, ps, [(n.bajo, 1.15, rojo), (1.22, 1.4, azul)], CAL)
        for h in ps:
            derrame(m, f, h, 0.24, "estuco", CAL)
        cartel(m, f, 0.3, 11.6, 3.0, 3.85, gris, d=0.05, canto=gris)
        dorado = (0.5, 0.36, 0.12)
        for u, t in ((2.0, dorado), (8.6, (0.95, 0.95, 0.95))):
            lamina(m, f, u - 1.5, u - 0.85, 3.08, 3.78, 0.07, "liso", (0.9, 0.88, 0.82))
            if not lejos():  # sol naciente del emblema
                for i in range(7):
                    g = math.pi * i / 6
                    m.cara([f(u - 1.175 + 0.1 * math.cos(g - 0.12), 3.25 + 0.1 * math.sin(g - 0.12), 0.075), f(u - 1.175 + 0.3 * math.cos(g), 3.25 + 0.42 * math.sin(g), 0.075), f(u - 1.175 + 0.1 * math.cos(g + 0.12), 3.25 + 0.1 * math.sin(g + 0.12), 0.075)], f.dir(0, 0, 1), "liso", dorado, [(0.3, 0.3)] * 3)
            letras(m, f, "FINANCIERA", u + 0.45, 3.6, 0.2, 0.09, t, "Arial.ttf", 2.2)
            letras(m, f, "AURORA", u + 0.45, 3.28, 0.3, 0.09, t, "Arial Bold.ttf", 2.2)
        d = -0.205
        letras(m, f, "¡PIDE TU PRÉSTAMO!", 5.25, 2.2, 0.26, d, (0.55, 0.03, 0.03), "Rockwell.ttc", 2.7)
        letras(m, f, "Lunes a viernes", 5.25, 0.78, 0.17, d + 0.005, BLANCA, "Rockwell.ttc")
        letras(m, f, "9:00 a 18:30 hrs.", 5.25, 0.52, 0.17, d + 0.005, BLANCA, "Rockwell.ttc")
        letras(m, f, "FINANCIERA AURORA", 9.5, 2.1, 0.22, d, (0.12, 0.12, 0.13), "Arial Bold.ttf", 2.4)
        letras(m, f, "Préstamos personales", 9.5, 0.65, 0.19, d + 0.005, BLANCA, "Rockwell.ttc", 2.5)
        lamina(m, f, 7.02, 7.6, 1.5, 2.9, 0.02, "cartel_a", (0.85, 1.0, 0.85))
        # Losa volada con óxido en el canto.
        caja(m, f, 0, L, 4.25, 4.45, 0, 1.05, "concreto", (1.3, 1.3, 1.28), "uUyYD")
        descarapelado(m, f, [(11.9, 0.6, 0.2), (3.3, 2.5, 0.12), (12.2, 3.6, 0.25)], 51)
        caja(m, f, 0, L, top - 0.15, top, 0, 0.06, "concreto", (1.2, 1.2, 1.2), "uUyD")
        tinaco(m, f, 3.0, -3.0, top - 0.5)
        medidor(m, f, 11.95, 1.75)
        if not lejos():
            P.tubo(m, [f(12.2, 1.9, 0.03), f(12.25, 3.2, 0.03), f(12.0, 4.1, 0.04), f(12.3, 4.2, 0.05)], 0.018, 5, "liso", NEGRO)
    n.exportar(fachada, top)


def local_ocre(c):
    n = c.edificio("LocalOcre")
    f, L, top, ocre, cant = n.f[0], n.ancho, 5.35, (0.52, 0.29, 0.065), (0.85, 0.78, 0.72)
    p = n.puerta(0.85, 3.15, 3.0, de_cortina((1.15, 1.13, 1.1)))

    def fachada(m, s):
        muro(m, f, 0, L, n.bajo, top, [p], color=ocre)
        derrame(m, f, p, 0.24, "cantera", cant)
        portada(m, f, p, 0.24, 0.1, 0.26, color=cant)
        for t, y, a in (("LAPSO", 2.02, 1.05), ("JEANS", 1.78, 0.6)):
            letras(m, f, t, 2.0, y, 0.2 if a > 1 else 0.13, -0.205, NEGRO, "Arial Black.ttf", a)
        farol(m, f, 0.4, 4.55)
        balaustres(m, f, 0.05, L - 0.05, top, BLANCA, 2.0)
        descarapelado(m, f, [(0.35, 1.5, 0.14), (3.7, 0.5, 0.2), (2.2, 4.7, 0.25)], 52)
    n.exportar(fachada, top)


def local_marquesina(c):
    n = c.edificio("LocalMarquesina")
    f, L, top = n.f[0], n.ancho, 5.2
    ps = [n.puerta(a, b, 2.55, de_cortina((0.72, 0.68, 0.64))) for a, b in ((1.3, 2.9), (4.2, 8.2))]

    def fachada(m, s):
        muro(m, f, 0, L, n.bajo, top, ps, color=(0.9, 0.89, 0.88), desfase=(2, 0.2))
        for h in ps:
            derrame(m, f, h, 0.24, "estuco", (0.85, 0.84, 0.83))
        caja(m, f, 0, L, 3.85, 4.1, 0, 1.0, "concreto", (1.25, 1.23, 1.2), "uUyYD")
        descarapelado(m, f, [(0.4, 0.5, 0.28), (0.5, 3.3, 0.22), (3.5, 0.45, 0.2), (8.8, 0.8, 0.3), (6.0, 4.7, 0.3)], 53)
        if not lejos():  # varilla a la vista en el canto roto
            for u in (0.15, 0.4):
                P.tubo(m, [f(u, 3.95, 1.0), f(u + 0.25, 3.88, 1.06)], 0.01, 4, "corteza", (0.6, 0.25, 0.12))
            P.tubo(m, [f(0.9, 4.0, 0.03), f(0.9, 3.0, 0.03), f(1.1, 2.95, 0.03), f(3.5, 2.98, 0.03)], 0.012, 4, "liso", (0.6, 0.6, 0.6))
        grafiti(m, f, [[(8.55, 1.6), (8.7, 1.25), (8.8, 1.6), (8.95, 1.2), (9.05, 1.55), (9.2, 1.3)]])
    n.exportar(fachada, top)


def muro_del_portal(c):
    """Costado encalado del portal sur: muro alto y, en la ochava, una cortina ancha."""
    n = c.edificio("MuroDelPortal", frentes=(0, 1))
    f, g, top = n.f[0], n.f[1], REMATE_PORTAL - n.y
    p = n.puerta(1.5, 4.9, 3.1, de_cortina((1.3, 1.28, 1.24)), lado=1)
    cal = (0.98, 0.96, 0.92)

    def fachada(m, s):
        muro(m, f, 0, f.largo, n.bajo, top, color=cal)
        muro(m, g, 0, g.largo, n.bajo, top, [p], color=cal, desfase=(1.7, 0))
        derrame(m, g, p, 0.24, "estuco", cal)
        for q in (f, g):
            cornisa(m, q, 0, q.largo, top, 0.7, (0.9, 0.84, 0.78))
            faja(m, q, 0, q.largo, 4.95, 5.07, 0.05, (0.92, 0.88, 0.82))
        # Lápida de cantera empotrada.
        caja(m, f, 2.6, 3.7, 3.35, 4.05, 0, 0.05, color=(0.85, 0.72, 0.62), caras="uUyYD")
        for a, b in ((2.5, 2.6), (3.7, 3.8)):
            caja(m, f, a, b, 3.25, 4.15, 0, 0.08, color=(0.75, 0.62, 0.52), caras="uUyYD")
        for a, b in ((3.25, 3.35), (4.05, 4.15)):
            caja(m, f, 2.6, 3.7, a, b, 0, 0.08, color=(0.75, 0.62, 0.52), caras="yYD")
        anillo = lambda x, y, r, k=1.0: [(x + r * k * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0.4, 2 * math.pi + 0.9, 18)]
        grafiti(m, f, [anillo(0.9, 1.5, 0.3, 0.8), anillo(0.95, 1.5, 0.14), anillo(1.75, 1.55, 0.24), [(0.7, 1.2), (0.5, 0.6)], [(1.3, 1.1), (1.6, 0.8), (1.5, 0.5)]], (0.2, 0.19, 0.18))
        descarapelado(m, f, [(2.2, 1.35, 0.16), (0.3, 1.5, 0.2), (4.3, 1.1, 0.14), (3.5, 0.45, 0.18)], 54)
        descarapelado(m, g, [(0.8, 0.6, 0.22), (5.6, 0.5, 0.2), (3.0, 6.4, 0.3)], 55)
        mufa(m, f, 5.1, 2.6, 6.0)
        if not lejos():
            lamina(m, g, 5.35, 6.25, 2.7, 2.9, 0.02, "liso", (0.9, 0.9, 0.88))
            letras(m, g, "MARIANO SILVA", 5.8, 2.8, 0.075, 0.026, NEGRO, ancho=0.75)
    n.exportar(fachada, top)


RECETAS = {"CasonaCostado": casona_costado, "EdificioBlancoMuro": edificio_blanco_muro, "EdificioBlancoVitrina": edificio_blanco_vitrina, "RestauranteVerde": restaurante_verde,
           "CasonaDePiedra": casona_de_piedra, "CasaNaranja": casa_naranja, "CasaRoja": casa_roja, "Financiera": financiera, "LocalOcre": local_ocre,
           "LocalMarquesina": local_marquesina, "MuroDelPortal": muro_del_portal, "Mobiliario": mobiliario}

if __name__ == "__main__":
    Calle("mariano_silva").construir(RECETAS)
