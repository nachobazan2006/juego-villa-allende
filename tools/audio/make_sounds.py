"""Sonidos del juego hechos por código (sin grabaciones ajenas): escribe game/audio/*.wav, 22 kHz mono.

    python tools/audio/make_sounds.py
Los que se repiten sin corte (LOOPS) se arman dando la vuelta completa: el final empalma con el principio.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 22050
OUT = Path(__file__).resolve().parents[2] / "game" / "audio"
rng = np.random.default_rng(7)


def t(s: float) -> np.ndarray:
    return np.arange(int(SR * s)) / SR


def ruido(n: int, lo: float, hi: float, suave: float = 0.25) -> np.ndarray:
    """Ruido entre dos frecuencias; por FFT, así que ya sale en vuelta completa. Pico 1."""
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** (1 / suave)) / (1 + (f / hi) ** (1 / suave))
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * g, n)
    return x / np.abs(x).max()


def cae(n: int, s: float) -> np.ndarray:
    return np.exp(-np.arange(n) / SR / s)


def sumar(base: np.ndarray, x: np.ndarray, at: float) -> None:
    """Suma dando la vuelta al final."""
    np.add.at(base, (np.arange(len(x)) + int(at * SR)) % len(base), x)


def guardar(name: str, x: np.ndarray, pico: float = 0.85) -> None:
    x = x / np.abs(x).max() * pico
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def motor() -> np.ndarray:
    """Cuatro cilindros a unas 1700 vueltas: explosiones a 56 Hz, cada cilindro apenas distinto."""
    s = 2.0
    x = np.zeros(int(SR * s))
    fuerza = (1.0, 0.86, 0.95, 0.8)
    for k in range(112):
        n = int(SR * 0.06)
        q = np.arange(n) / SR
        p = np.sin(2 * np.pi * 88 * q) * np.exp(-q / 0.011) + 0.45 * np.sin(2 * np.pi * 205 * q) * np.exp(-q / 0.007)
        p += 0.16 * rng.standard_normal(n) * np.exp(-q / 0.005)
        sumar(x, p * fuerza[k % 4] * (1 + 0.05 * rng.standard_normal()), k / 56)
    x = x / np.abs(x).max() + 0.05 * ruido(len(x), 300, 2200)
    return np.tanh(1.6 * x)


def derrape() -> np.ndarray:
    s = 1.5
    q = t(s)
    chilla = sum(a * np.sin(2 * np.pi * f * q + 5 * np.sin(2 * np.pi * v * q)) for f, a, v in ((880, 1, 2), (1034, 0.7, 4), (1770, 0.35, 2)))
    return chilla * (0.6 + 0.4 * ruido(len(q), 5, 40)) * 0.35 + 0.8 * ruido(len(q), 600, 2600)


def bocina(a: float, b: float) -> np.ndarray:
    q = t(1.0)                       # frecuencias enteras: vuelta completa
    return np.tanh(1.5 * sum(np.sin(2 * np.pi * f * k * q) / k ** 0.8 for f in (a, b) for k in range(1, 8)) / 2)


def choque() -> np.ndarray:
    q = t(1.1)
    n = len(q)
    x = 1.1 * ruido(n, 40, 500) * cae(n, 0.09) + 0.8 * ruido(n, 900, 6000) * cae(n, 0.06)
    for f, d in ((187, .16), (311, .13), (523, .2), (871, .16), (1430, .1), (2210, .07)):     # chapa
        x += 0.17 * np.sin(2 * np.pi * f * q + rng.uniform(0, 6)) * cae(n, d)
    for _ in range(26):                                                                       # vidrios que caen
        m = int(SR * 0.05)
        c = np.sin(2 * np.pi * rng.uniform(2800, 7000) * np.arange(m) / SR) * cae(m, 0.012)
        at = int(rng.uniform(0.08, 0.8) * SR)
        x[at:at + m] += 0.13 * rng.uniform(0.3, 1) * c * (1 - at / n)
    return np.tanh(1.8 * x)


def golpe() -> np.ndarray:
    q = t(0.28)
    n = len(q)
    sordo = np.sin(2 * np.pi * (62 * q + 55 * 0.03 * (1 - np.exp(-q / 0.03)))) * cae(n, 0.06)
    return np.tanh(2 * (sordo + 0.9 * ruido(n, 500, 3200) * cae(n, 0.014) + 0.4 * ruido(n, 80, 400) * cae(n, 0.05)))


def aire() -> np.ndarray:
    n = int(SR * 0.24)
    e = np.sin(np.pi * np.linspace(0, 1, n) ** 0.7) ** 2
    return ruido(n, 500, 1900) * e


def paso(f: float) -> np.ndarray:
    n = int(SR * 0.13)
    talon = ruido(n, 90, f) * cae(n, 0.018)
    punta = np.roll(ruido(n, 900, 4200) * cae(n, 0.012), int(SR * 0.035))
    punta[:int(SR * 0.035)] = 0
    return talon + 0.35 * punta


def puerta() -> np.ndarray:
    n = int(SR * 0.4)
    x = ruido(n, 60, 700) * cae(n, 0.045) + 0.3 * ruido(n, 1500, 5000) * cae(n, 0.01)
    c = np.roll(ruido(n, 1800, 6000) * cae(n, 0.006), int(SR * 0.05))
    c[:int(SR * 0.05)] = 0
    return x + 0.35 * c


def notas(fs: tuple, paso_s: float, cola: float) -> np.ndarray:
    x = np.zeros(int(SR * (paso_s * len(fs) + cola)))
    for k, f in enumerate(fs):
        q = np.arange(len(x) - int(SR * paso_s * k)) / SR
        x[-len(q):] += (np.sin(2 * np.pi * f * q) + 0.35 * np.sin(4 * np.pi * f * q) + 0.12 * np.sin(6 * np.pi * f * q)) * np.exp(-q / 0.22) * np.minimum(q / 0.004, 1)
    x[-400:] *= np.linspace(1, 0, 400)
    return x


def dia() -> np.ndarray:
    """Barrio de día: aire, calle lejana y pájaros."""
    s = 16.0
    n = int(SR * s)
    x = 0.10 * ruido(n, 40, 260) + 0.035 * ruido(n, 300, 1500) * (0.6 + 0.4 * ruido(n, 0.05, 0.4))
    for _ in range(15):
        at, base, a = rng.uniform(0, s), rng.uniform(2300, 4600), rng.uniform(0.02, 0.085)
        kind = rng.integers(3)
        for k in range(rng.integers(2, 7)):
            d = (0.07, 0.13, 0.045)[kind]
            q = t(d)
            f = base * (1 + (0.22, -0.16, 0.1)[kind] * q / d) * (1 + 0.03 * rng.standard_normal())
            sumar(x, a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / d) ** 1.5, at + k * d * 1.7)
    return x


def noche() -> np.ndarray:
    """Grillos cerca y lejos, y un perro que ladra a la distancia."""
    s = 16.0
    n = int(SR * s)
    x = 0.07 * ruido(n, 40, 220)
    for f, a, cada, fase in ((4300, 0.05, 0.8, 0.0), (4720, 0.032, 1.0, 0.4), (3900, 0.02, 0.64, 0.2)):
        for k in range(int(round(s / cada))):
            for j in range(3):
                q = t(0.03)
                sumar(x, a * np.sin(2 * np.pi * f * q) * np.sin(np.pi * q / 0.03), fase + k * cada + j * 0.045)
    for at in (5.2, 5.6, 6.3, 12.4, 12.8):
        q = t(0.16)
        f = 520 - 1100 * np.abs(q - 0.05)
        lad = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) + 0.4 * ruido(len(q), 400, 1500)
        lad = np.convolve(lad, np.ones(9) / 9, "same")
        sumar(x, 0.035 * lad * np.sin(np.pi * q / 0.16), at)
    return x


def _voz(f: np.ndarray, d: float, arm: tuple = (1.0, 0.35, 0.15)) -> np.ndarray:
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(a * np.sin((k + 1) * ph) for k, a in enumerate(arm)) * np.sin(np.pi * np.linspace(0, 1, len(f))) ** 0.6


def benteveo() -> np.ndarray:
    """"Bien-te-veo": una nota larga que sube, una corta y otra que cae."""
    x = np.zeros(int(SR * 2.6))
    for at in (0.0, 1.35):
        for a, d, f0, f1, f2 in ((0.0, 0.3, 2500, 3500, 2900), (0.37, 0.12, 2500, 2700, 2500), (0.54, 0.38, 3300, 3500, 2200)):
            q = np.linspace(0, 1, int(SR * d))
            sumar(x, _voz(np.interp(q, (0, 0.35, 1), (f0, f1, f2)), d) * (1 + 0.25 * np.sin(2 * np.pi * 75 * q * d)), at + a)
    return x


def paloma() -> np.ndarray:
    """Torcaza: arrullo grave de cuatro notas."""
    x = np.zeros(int(SR * 2.4))
    for at, d, f in ((0.0, 0.22, 480), (0.34, 0.5, 560), (1.0, 0.36, 500), (1.5, 0.36, 490)):
        q = np.linspace(0, 1, int(SR * d))
        sumar(x, _voz(f * (1 + 0.05 * np.sin(np.pi * q)), d, (1.0, 0.12)), at)
    return x


def chicharras() -> np.ndarray:
    """Siesta de verano: el chirrido arranca, se sostiene temblando y se apaga."""
    n = int(SR * 7)
    q = np.arange(n) / SR
    x = ruido(n, 4200, 7600, 0.12) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 47 * q))) + 0.5 * np.sin(2 * np.pi * 5300 * q) * (0.5 + 0.5 * np.sin(2 * np.pi * 94 * q))
    return x * np.interp(q, (0, 1.6, 5.4, 7), (0, 1, 0.85, 0))


def perro() -> np.ndarray:
    x = np.zeros(int(SR * 1.9))
    for at, k in ((0.0, 1.0), (0.33, 1.06), (0.95, 0.96), (1.26, 1.03)):
        q = t(0.17)
        f = k * (540 - 1500 * np.abs(q - 0.05))
        l = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) + 0.5 * ruido(len(q), 400, 2200)
        sumar(x, np.convolve(l, np.ones(5) / 5, "same") * np.sin(np.pi * q / 0.17) ** 0.6, at)
    return x


def _pasa(s: float, f0: float, arm: float, aspero: float) -> np.ndarray:
    """Un motor que viene, pasa y se va: volumen y tono."""
    q = np.arange(int(SR * s)) / SR
    k = (q - s * 0.45) / (s * 0.16)
    f = f0 * (1 - 0.07 * np.tanh(k * 1.4)) * (1 + 0.02 * np.sin(2 * np.pi * 0.7 * q))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(arm * (np.sin(ph) + 0.6 * np.sin(2 * ph + 0.6) + 0.4 * np.sin(3 * ph))) + aspero * ruido(len(q), 150, 2400)
    return x / (1 + k * k) * np.minimum(1, np.minimum(q, s - q) / 0.5)


def cortadora() -> np.ndarray:
    n = int(SR * 9)
    q = np.arange(n) / SR
    f = 96 * (1 + 0.05 * ruido(n, 0.1, 0.5) - 0.1 * np.interp(q, (3.6, 4.1, 5.2, 5.6), (0, 1, 1, 0)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.tanh(2.2 * (np.sin(ph) + 0.7 * np.sin(2 * ph))) + 0.5 * ruido(n, 500, 3800)) * np.interp(q, (0, 1.2, 7.6, 9), (0, 1, 1, 0))


def campana() -> np.ndarray:
    x = np.zeros(int(SR * 11))
    for i in range(5):
        q = t(4.2)
        x[int(i * 1.55 * SR):][:len(q)] += sum(a * np.sin(2 * np.pi * 392 * r * q) * np.exp(-q / d) for r, a, d in
                                               ((0.5, 0.5, 2.0), (1, 1, 1.3), (1.19, 0.6, 0.9), (1.5, 0.4, 0.7), (2.0, 0.5, 0.5), (2.74, 0.25, 0.25)))[:len(x) - int(i * 1.55 * SR)]
    return x * np.minimum(1, np.linspace(0, 1, len(x))[::-1] * 12)


def silbato() -> np.ndarray:
    """Silbato de práctica y dos pelotazos."""
    x = np.zeros(int(SR * 2.6))
    for at, d in ((0.0, 0.16), (0.24, 0.5)):
        q = t(d)
        sumar(x, 0.6 * np.sin(2 * np.pi * np.cumsum(2850 + 130 * np.sign(np.sin(2 * np.pi * 38 * q))) / SR) * np.minimum(1, np.minimum(q, d - q) / 0.02), at)
    for at in (1.3, 2.1):
        q = t(0.2)
        sumar(x, np.sin(2 * np.pi * (170 - 300 * q) * q) * np.exp(-q / 0.045) + 0.25 * ruido(len(q), 500, 3000) * np.exp(-q / 0.015), at)
    return x


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    guardar("motor", motor())
    guardar("derrape", derrape(), 0.7)
    guardar("bocina", bocina(415, 523), 0.7)
    guardar("bocina_grave", bocina(330, 392), 0.7)
    guardar("choque", choque(), 0.95)
    guardar("golpe", golpe(), 0.95)
    guardar("aire", aire(), 0.6)
    for k, f in enumerate((520, 640, 440)):
        guardar(f"paso{k + 1}", paso(f), 0.6)
    guardar("puerta", puerta(), 0.8)
    guardar("mision", notas((523.25, 659.25, 783.99), 0.09, 0.6), 0.6)
    guardar("mision_ok", notas((523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5), 0.11, 0.9), 0.65)
    guardar("mision_mal", notas((392.0, 369.99, 349.23, 261.63), 0.17, 0.8), 0.6)
    guardar("dia", dia(), 0.6)
    guardar("noche", noche(), 0.5)
    guardar("benteveo", benteveo(), 0.6)
    guardar("paloma", paloma(), 0.6)
    guardar("chicharras", chicharras(), 0.5)
    guardar("perro", perro(), 0.7)
    guardar("motito", _pasa(5.5, 118, 1.8, 0.25), 0.6)
    guardar("colectivo", _pasa(7.0, 52, 2.6, 0.7), 0.7)
    guardar("cortadora", cortadora(), 0.6)
    guardar("campana", campana(), 0.7)
    guardar("silbato", silbato(), 0.6)


if __name__ == "__main__":
    main()
