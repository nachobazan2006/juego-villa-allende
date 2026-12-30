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


if __name__ == "__main__":
    main()
