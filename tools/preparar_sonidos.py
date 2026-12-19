"""Recorta, empareja y nivela los sonidos del juego (todos CC0, grabados por gente de Freesound).
    python3 tools/preparar_sonidos.py <carpeta con <nombre>.ogg y <nombre>.json>   → assets/audio/*.ogg y créditos
Los originales no se guardan en el proyecto: FUENTES tiene el número de cada uno (freesound.org/s/<número>).
Los bucles se cierran fundiendo su final con lo que había justo antes del principio."""
import json, os, subprocess, sys
import numpy as np
FF, SR, SRC = "/opt/local/bin/ffmpeg", 44100, sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/audio/"); os.makedirs(OUT, exist_ok=True)
# salida: (fuente, inicio s, duración s o None, tipo, nivel dB RMS de bucles o pico de golpes, canales)
PIEZAS = {
    "motor_v8": ("motor_mustang", 6.0, 8.0, "bucle", -20, 1),
    "llantas": ("llanta1", 8.05, 1.25, "bucle", -20, 1), "sirena": ("sirena1", 2.0, 8.0, "bucle", -20, 1),
    "calle_dia": ("calle3", 76.0, 40.0, "bucle", -30, 2), "calle_viva": ("calle2", 6.0, 34.0, "bucle", -30, 2), "noche_grillos": ("noche1", 16.0, 50.0, "bucle", -36, 2),
    "fuente": ("fuente1", 0.6, 9.0, "bucle", -26, 1),
    "choque_fuerte": ("choque2", 0, None, "golpe", -1, 1), "choque_leve": ("choque3", 0, None, "golpe", -3, 1),
    "claxon_a": ("claxon1", 0, None, "golpe", -3, 1), "claxon_b": ("claxon2", 0, None, "golpe", -3, 1),
    "pistola": ("pistola1", 0, 1.6, "golpe", -1, 1), "subfusil": ("smg1", 0, .8, "golpe", -2, 1), "recarga": ("recarga1", 0, None, "golpe", -6, 1), "gatillo_seco": ("seco", 0, None, "golpe", -8, 1),
    "punetazo_a": ("golpe1", 0, 1.0, "golpe", -2, 1), "punetazo_b": ("golpe2", 0, None, "golpe", -2, 1), "manotazo": ("swing", 0, None, "golpe", -8, 1),
    "explosion": ("explosion1", 0, 6.5, "golpe", -1, 1), "puerta_coche": ("puerta1", 0, None, "golpe", -6, 1), "compra": ("compra", 0, None, "golpe", -8, 1),
    "chapuzon": ("splash1", 0, None, "golpe", -4, 1), "campana": ("campana", 0, 9.0, "golpe", -4, 1),
    "quejido_a": ("grito2", 0, None, "golpe", -5, 1), "quejido_b": ("grito3", 0, None, "golpe", -5, 1), "grito_hombre": ("grito1", 0, None, "golpe", -4, 1),
    "grito_mujer_a": ("grito_m2", 0, None, "golpe", -5, 1), "grito_mujer_b": ("grito_m3", 0, None, "golpe", -5, 1),
}


def lee(n, c):
    return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", f"{SRC}/{n}.ogg", "-ac", str(c), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, c).astype("f8")


def guarda(n, x):
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-c:a", "libvorbis", "-q:a", "4", OUT + n + ".ogg"], input=np.clip(x, -.98, .98).astype("f4").tobytes(), check=True)


db = lambda v: 20 * np.log10(v + 1e-9)
usadas = set()
for n, (f, ini, dur, tipo, nivel, c) in PIEZAS.items():
    usadas.add(f); x = lee(f, c); a = int(ini * SR); L = int(dur * SR) if dur else len(x) - a
    if tipo == "bucle":
        m = min(int(.35 * SR) if dur > 3 else int(.12 * SR), a)
        if n.startswith(("motor", "sirena", "llantas")):   # mismo punto del ciclo: se busca el mejor empalme
            g = x[:, 0]; ref = g[a - m:a]; r = SR // 12 if n != "sirena" else SR; k = [float(np.dot(ref, g[a + L + d - m:a + L + d])) for d in range(-r, r) if a + L + d <= len(g)]
            L += int(np.argmax(k)) - r
        s = x[a:a + L].copy(); t = np.linspace(0, 1, m)[:, None]
        p = (np.sqrt(t), np.sqrt(1 - t)) if not n.startswith(("motor", "sirena", "llantas")) else (t, 1 - t)
        s[-m:] = s[-m:] * p[1] + x[a - m:a] * p[0]
        s *= 10 ** ((nivel - db(np.sqrt((s ** 2).mean()))) / 20); s *= min(1, .95 / np.abs(s).max())
    else:
        s = x[a:a + L].copy(); e = np.abs(s).max(1); i = max(int(np.argmax(e > e.max() * .06)) - 100, 0); fin = len(e) - int(np.argmax(e[::-1] > e.max() * .004)); s = s[i:fin]
        s *= 10 ** (nivel / 20) / np.abs(s).max(); q = min(int(.06 * SR), len(s) // 4); s[-q:] *= np.linspace(1, 0, q)[:, None]
    guarda(n, s); print("%-15s %5.2f s  rms %.0f pico %.0f" % (n, len(s) / SR, db(np.sqrt((s ** 2).mean())), db(np.abs(s).max())))
# pasos sueltos: se separan los golpes de una grabación caminando
usadas.add("pasos"); x = lee("pasos", 1)[:, 0]; w = 441; e = np.array([np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, len(x) - w, w)]); P, u = [], -99
for i in np.argsort(-e):
    if all(abs(i - j) > 30 for j in P) and 8 < i < len(e) - 40: P.append(i)
    if len(P) == 14: break
med = np.median([e[i] for i in P]); P = sorted(sorted(P, key=lambda i: abs(e[i] - med))[:6])
for k, i in enumerate(P):
    s = x[(i - 4) * w:(i + 26) * w].copy(); s *= 10 ** (-6 / 20) / np.abs(s).max(); s[:200] *= np.linspace(0, 1, 200); s[-3000:] *= np.linspace(1, 0, 3000); guarda(f"paso_{k + 1}", s[:, None])
print("pasos en", [round(i * w / SR, 2) for i in P])
F = []
for f in sorted(usadas):
    j = json.load(open(f"{SRC}/{f}.json")); assert "publicdomain/zero" in j["lic"], f
    F.append(j)
F += [j for j in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonidos_fuentes.json"))) if j["n"] in ("motor_ralenti", "motor_marcha", "motor_carga")]   # de preparar_motores.py
json.dump(F, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonidos_fuentes.json"), "w"), ensure_ascii=False, indent=1)
