"""Synthetic recordings for testing PhytoListen. None of this is plant data.

    python synth.py out_dir      # writes plant.wav, control.wav, room.wav and truth.json

Plant channel: short damped 50 kHz bursts (a stand-in for a click) in noise.
Every channel: an alignment tap at 0.5 s and a few broadband knocks (door, bench), arriving later at microphones further away.
Room channel (48 kS/s, audible band): the same knocks, louder.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from phytolisten import SPEED_OF_SOUND, write_wav

RATE = 384_000
ROOM_RATE = 48_000


def burst(rate: int, freq: float = 50_000, tau_ms: float = 0.15, amp: float = 0.25) -> np.ndarray:
    t = np.arange(int(rate * tau_ms * 8e-3)) / rate
    return amp * np.sin(2 * np.pi * freq * t) * np.exp(-t / (tau_ms * 1e-3))


def knock(rng: np.random.Generator, rate: int, amp: float, ms: float = 3.0) -> np.ndarray:
    n = int(rate * ms * 1e-3)
    return amp * rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))


def make(seconds: float = 20.0, clicks: int = 12, knocks: int = 4, spacing_m: float = 0.5,
         seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    plant = 0.004 * rng.standard_normal(n)
    control = 0.004 * rng.standard_normal(n)
    room = 0.002 * rng.standard_normal(int(seconds * ROOM_RATE))
    click_t = np.sort(rng.uniform(1.0, seconds - 1.0, clicks))
    knock_t = np.sort(rng.uniform(1.0, seconds - 1.0, knocks))
    # keep clicks well clear of knocks so the truth is unambiguous
    click_t = np.array([t for t in click_t if np.min(np.abs(knock_t - t)) > 0.05])
    # alignment tap at 0.5 s, louder than anything else, heard by every microphone
    for arr, rate, lag in ((plant, RATE, 0.0), (control, RATE, spacing_m / SPEED_OF_SOUND), (room, ROOM_RATE, 0.0)):
        tap = knock(rng, rate, 0.9, ms=1.0)
        i = int((0.5 + lag) * rate)
        arr[i:i + len(tap)] += tap
    knock_t = np.concatenate([[0.5], knock_t])
    b = burst(RATE)
    for t in click_t:
        i = int(t * RATE)
        plant[i:i + len(b)] += b
    delay = spacing_m / SPEED_OF_SOUND  # control sits further from the knock source
    for t in knock_t[1:]:
        kp, kc = knock(rng, RATE, 0.3), knock(rng, RATE, 0.3)
        i, j = int(t * RATE), int((t + delay) * RATE)
        plant[i:i + len(kp)] += kp
        control[j:j + len(kc)] += kc
        kr = knock(rng, ROOM_RATE, 0.5)
        r = int(t * ROOM_RATE)
        room[r:r + len(kr)] += kr
    return {"plant": plant, "control": control, "room": room,
            "click_times": click_t.tolist(), "knock_times": knock_t.tolist(), "spacing_m": spacing_m}


def main(out: str) -> None:
    d = Path(out)
    d.mkdir(parents=True, exist_ok=True)
    s = make()
    write_wav(d / "plant.wav", RATE, s["plant"])
    write_wav(d / "control.wav", RATE, s["control"])
    write_wav(d / "room.wav", ROOM_RATE, s["room"])
    (d / "truth.json").write_text(json.dumps({k: s[k] for k in ("click_times", "knock_times", "spacing_m")},
                                             indent=2))
    print(f"wrote synthetic recordings to {d}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "synthetic")
