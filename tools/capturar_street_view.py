"""Captura referencias de Street View en una ventana propia de Safari (macOS).

    python3 tools/capturar_street_view.py <carpeta> nombre:x,n,rumbo[,inclinación[,fov]] ...
x, n = metros del mapa (este, norte); rumbo = grados desde el norte, en sentido horario.
La ventana pasa al frente: tapada, Safari no dibuja el panorama y la captura sale lisa. No taparla hasta que acabe.
Guarda refs/calles/<carpeta>/<nombre>.jpg, sin la barra del navegador, y anota el punto en puntos.txt.
"""
import math
import os
import subprocess
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAT, LON = 20.3410, -102.0204
MX, MY = 111320 * math.cos(math.radians(LAT)) * 1.00118, 110700.0


def safari(orden):
    r = subprocess.run(["osascript", "-e", f'tell application "Safari"\n{orden}\nend tell'], capture_output=True, text=True)
    if r.returncode:
        sys.exit("Safari: " + r.stderr.strip())
    return r.stdout.strip()


def main():
    carpeta = os.path.join(RAIZ, "refs", "calles", sys.argv[1])
    os.makedirs(carpeta, exist_ok=True)
    subprocess.Popen(["caffeinate", "-d", "-w", str(os.getpid())])  # pantalla activa solo mientras dura la captura
    ventana = safari('make new document with properties {URL:"about:blank"}\nset bounds of window 1 to {0, 40, 1400, 900}\nactivate\nreturn id of window 1')
    try:
        for i, punto in enumerate(sys.argv[2:]):
            nombre, datos = punto.split(":")
            x, n, rumbo, *resto = [float(k) for k in datos.split(",")]
            inclina, fov = (resto + [8, 90][len(resto):])[:2]
            url = f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={LAT + n / MY:.6f},{LON + x / MX:.6f}&heading={rumbo:g}&pitch={inclina:g}&fov={fov:g}"
            safari(f'set URL of tab 1 of window id {ventana} to "{url}"')
            time.sleep(13 if i == 0 else 7)
            real = safari(f"get URL of tab 1 of window id {ventana}")
            tmp = os.path.join(carpeta, nombre + ".png")
            subprocess.run(["screencapture", "-x", "-o", "-l", ventana, tmp], check=True)
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", "-c", "1540", "2800", "--cropOffset", "108", "0", "-Z", "1900", tmp, "--out", tmp[:-3] + "jpg"], check=True, capture_output=True)
            os.remove(tmp)
            if os.path.getsize(tmp[:-3] + "jpg") < 60000:
                os.remove(tmp[:-3] + "jpg")
                sys.exit(f"{nombre}: captura en blanco; deja a la vista la ventana de Safari y repite desde aquí")
            try:  # dónde estaba de verdad el panorama más cercano
                la, lo = [float(k) for k in real.split("@")[1].split(",")[:2]]
                real = f"panorama en x={(lo - LON) * MX:.1f} n={(la - LAT) * MY:.1f}"
            except (IndexError, ValueError):
                real = "sin panorama"
            linea = f"{nombre}: pedido x={x:g} n={n:g} rumbo={rumbo:g} incl={inclina:g} fov={fov:g}; {real}"
            print(linea)
            open(os.path.join(carpeta, "puntos.txt"), "a").write(linea + "\n")
    finally:
        safari(f"close window id {ventana}")


if __name__ == "__main__":
    main()
