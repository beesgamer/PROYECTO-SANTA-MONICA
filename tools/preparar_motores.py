"""Bucles de motor de coches viejos (CC0, Freesound) con el tono enderezado.
    python3 tools/preparar_motores.py <carpeta con <número>.ogg>   → assets/audio/motor_{ralenti,marcha,carga}.ogg
En cada tramo se sigue la frecuencia de encendido (la de las explosiones del motor) y se remuestrea para que
quede fija en `base` Hz: así hasta un acelerón sirve de bucle. SoundDirector conoce esas bases (ENGINE_*_HZ)."""
import os, subprocess, sys
import numpy as np
FF, SR, SRC = "ffmpeg", 44100, sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/audio/")
# salida: (número en Freesound, inicio s, fin s, banda en la que buscar el encendido, base Hz, dB RMS)
PIEZAS = {
    "motor_ralenti": ("686742", 9.6, 16.8, (40, 48), 44.0, -20),   # Mini 1976 parado
    "motor_marcha": ("438001", 18.0, 31.0, (56, 70), 64.0, -20),   # coche antiguo a 50 km/h constantes
    "motor_carga": ("832224", 40.8, 45.2, (52, 88), 70.0, -20),    # Vocho acelerando
}


def lee(f):
    r = subprocess.run([FF, "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").astype("f8")


def seguir(x, banda):
    """Frecuencia de encendido por ventana: peine de armónicos + camino más suave (Viterbi)."""
    W, paso, N = int(.4 * SR), int(.05 * SR), 2 ** 18
    g = np.arange(banda[0], banda[1], .1)
    centros, nota = [], []
    for i in range(0, len(x) - W, paso):
        X = np.log(np.abs(np.fft.rfft(x[i:i + W] * np.hanning(W), N)) + 1e-5)
        nota.append(sum(X[np.round(g * h * N / SR).astype(int)] for h in (1, 1.5, 2, 2.5, 3, 4, 5, 6)))
        centros.append(i + W // 2)
    nota = np.array(nota); d = np.abs(g[:, None] - g[None]) * 3.0
    total, atras = nota[0].copy(), []
    for fila in nota[1:]:
        k = np.argmax(total[None] - d, 1); atras.append(k); total = total[k] - d[np.arange(len(g)), k] + fila
    camino = [int(np.argmax(total))]
    for k in atras[::-1]: camino.append(int(k[camino[-1]]))
    f = g[camino[::-1]]; s = np.convolve(np.pad(f, 3, "edge"), np.ones(7) / 7, "valid")
    return np.interp(np.arange(len(x)), centros, s)


for nombre, (fuente, a, b, banda, base, nivel) in PIEZAS.items():
    x = lee(f"{SRC}/{fuente}.ogg")[int(a * SR):int(b * SR)]
    f = seguir(x, banda)
    fase = np.cumsum(f / base)                    # tiempo nuevo de cada muestra
    y = np.interp(np.arange(0, fase[-1]), fase, x)
    w = SR // 4                                   # volumen parejo: sin él, el bucle "respira"
    env = np.sqrt(np.convolve(np.pad(y ** 2, (w, w), "edge"), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), "valid"))
    y = y[:len(env)] / np.maximum(env[:len(y)], 1e-5)
    m = int(.3 * SR); T = SR / base * 2           # dos explosiones = una vuelta: se empalma en el mismo punto
    ref = y[:m]; L0 = len(y) - m - int(2 * T)
    corte = max(range(L0, L0 + int(2 * T)), key=lambda q: float(np.dot(ref, y[q:q + m])))
    s = y[m:corte + m].copy(); t = np.linspace(0, 1, m)
    s[-m:] = y[corte:corte + m] * np.sqrt(1 - t) + y[:m] * np.sqrt(t)
    s *= 10 ** (nivel / 20) / np.sqrt((s ** 2).mean()); s *= min(1, .95 / np.abs(s).max())
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "4", OUT + nombre + ".ogg"], input=s.astype("f4").tobytes(), check=True)
    print("%-14s %.1f s, encendido %.0f a %.0f Hz → %.0f" % (nombre, len(s) / SR, f.min(), f.max(), base))
