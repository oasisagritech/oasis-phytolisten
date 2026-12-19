"""PhytoListen: count ultrasonic clicks near a plant and remove the ones a control or a reference
microphone also heard.

Concept software, checked on synthetic recordings only (see SOFTWARE-EVIDENCE.md).

    python phytolisten.py analyze --plant plant.wav --control control.wav --reference room.wav \
        --spacing 0.5 --sync-ms 2 --out events.csv
    python phytolisten.py expand plant.wav 12.40 slowed.wav      # 10x slowed copy of one click
    python phytolisten.py allocate --blocks 6 --seed 4117          # treatment order for the study
    python phytolisten.py summarize hourly.csv                     # clicks per plant-hour by treatment

Needs Python 3.10+ and NumPy. Reads 16-bit PCM WAV files.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import wave
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

SPEED_OF_SOUND = 343.0          # m/s in air at about 20 °C
PLANT_BAND = (20_000.0, 100_000.0)   # Hz: covers the published airborne peaks (about 50-58 kHz)
ROOM_BAND = (100.0, 8_000.0)    # Hz: audible events heard by the reference microphone
TREATMENTS = ("watered", "drought", "cut", "empty-pot")


@dataclass
class Event:
    start: float      # s from the start of the file
    peak: float       # s, time of the largest sample
    duration_ms: float
    amplitude: float  # peak of the band-limited signal, full scale = 1
    peak_hz: float    # strongest frequency in a short window around the peak


# ---------------------------------------------------------------- input and filtering

def read_wav(path: str | Path) -> tuple[int, np.ndarray]:
    """Return (sample rate, mono float signal in -1..1). 16-bit PCM only."""
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: only 16-bit PCM WAV is supported")
        rate, channels = w.getframerate(), w.getnchannels()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    if channels > 1:
        data = data.reshape(-1, channels)[:, 0]
    return rate, data / 32768.0


def write_wav(path: str | Path, rate: int, signal: np.ndarray) -> None:
    clipped = np.clip(signal, -1.0, 32767 / 32768)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(rate))
        w.writeframes((clipped * 32768).astype("<i2").tobytes())


def check_band(rate: int, band: tuple[float, float]) -> None:
    """Refuse a band the recording cannot hold. Nyquist: the top of the band must be below rate / 2."""
    if band[1] >= rate / 2:
        raise ValueError(
            f"a {band[1] / 1000:.0f} kHz upper edge needs more than {2 * band[1] / 1000:.0f} kS/s; "
            f"this file is {rate / 1000:.0f} kS/s (ceiling {rate / 2000:.0f} kHz)")


def bandpass(signal: np.ndarray, rate: int, band: tuple[float, float]) -> np.ndarray:
    """Zero-phase band-pass by masking the spectrum. Fine for offline files of a few minutes."""
    check_band(rate, band)
    spectrum = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1.0 / rate)
    spectrum[(freqs < band[0]) | (freqs > band[1])] = 0
    return np.fft.irfft(spectrum, n=len(signal))


# ---------------------------------------------------------------- detection

def noise_floor(x: np.ndarray) -> tuple[float, float]:
    """Median and robust spread (scaled median absolute deviation) of |x|."""
    a = np.abs(x)
    med = float(np.median(a))
    mad = float(np.median(np.abs(a - med))) * 1.4826
    return med, max(mad, 1e-12)


def detect(signal: np.ndarray, rate: int, band: tuple[float, float], k: float = 10.0,
           merge_ms: float = 2.0) -> list[Event]:
    """Band-limit, then mark samples more than k robust spreads above the median.
    Marks closer than merge_ms join into one event."""
    x = bandpass(signal, rate, band)
    med, spread = noise_floor(x)
    above = np.flatnonzero(np.abs(x) > med + k * spread)
    if above.size == 0:
        return []
    gap = max(1, int(merge_ms * 1e-3 * rate))
    splits = np.flatnonzero(np.diff(above) > gap) + 1
    events = []
    for run in np.split(above, splits):
        i0, i1 = int(run[0]), int(run[-1])
        ipk = i0 + int(np.argmax(np.abs(x[i0:i1 + 1])))
        half = max(16, int(0.0005 * rate))
        win = x[max(0, ipk - half):ipk + half] * np.hanning(len(x[max(0, ipk - half):ipk + half]))
        spec = np.abs(np.fft.rfft(win, n=4096))
        freqs = np.fft.rfftfreq(4096, 1.0 / rate)
        events.append(Event(start=i0 / rate, peak=ipk / rate, duration_ms=(i1 - i0 + 1) / rate * 1e3,
                            amplitude=float(abs(x[ipk])), peak_hz=float(freqs[int(np.argmax(spec))])))
    return events


# ---------------------------------------------------------------- removing what is not the plant

def coincidence_window(spacing_m: float, sync_error_s: float, margin_s: float = 0.002,
                       speed: float = SPEED_OF_SOUND) -> float:
    """Half-width (s) of the window in which two microphones can hear the same outside sound.
    Sound in air covers about 0.34 m per ms, so the window grows with the distance between the
    microphones, plus the clock error between them, plus a margin."""
    if spacing_m < 0 or sync_error_s < 0 or margin_s < 0:
        raise ValueError("spacing, sync error and margin must not be negative")
    return spacing_m / speed + sync_error_s + margin_s


def remove_coincident(events: list[Event], others: list[Event], window_s: float,
                      offset_s: float = 0.0) -> tuple[list[Event], list[Event]]:
    """Split events into (kept, removed). An event is removed if it overlaps, within ±window, any
    event on the other channel. offset_s is added to the other channel's times (its clock offset).
    Overlap of whole events is used, not peak times: a knock rings for milliseconds, and its peak
    falls at a different moment on each microphone."""
    spans = sorted((o.start + offset_s - window_s, o.start + offset_s + o.duration_ms / 1e3 + window_s)
                   for o in others)
    starts = np.array([s for s, _ in spans])
    kept, removed = [], []
    for e in events:
        end = e.start + e.duration_ms / 1e3
        j = int(np.searchsorted(starts, end, side="right"))   # spans that begin before this event ends
        if any(spans[i][1] >= e.start for i in range(max(0, j - 50), j)):
            removed.append(e)
        else:
            kept.append(e)
    return kept, removed


def clock_offset(a: list[Event], b: list[Event], first_s: float = 30.0) -> float:
    """Offset to add to channel b's times so its loudest event in the first seconds lines up with
    channel a's. Use a sharp tap heard by every microphone at the start of each session."""
    a0 = [e for e in a if e.peak <= first_s]
    b0 = [e for e in b if e.peak <= first_s]
    if not a0 or not b0:
        raise ValueError("no alignment tap found in the first seconds of both channels")
    return max(a0, key=lambda e: e.amplitude).start - max(b0, key=lambda e: e.amplitude).start


def analyze(plant: tuple[int, np.ndarray], control: tuple[int, np.ndarray] | None = None,
            reference: tuple[int, np.ndarray] | None = None, spacing_m: float = 0.5,
            sync_error_s: float = 0.002, k: float = 10.0, align: bool = False) -> dict:
    """Detect plant-band clicks, then drop any heard on the control (same band) or matched by an
    audible event on the reference microphone. Returns counts and the three event lists.

    With align=True the control and the reference microphone are each lined up on the start tap.
    The tap reaches the nearest microphone first, so the measured offset can carry up to
    spacing / speed of sound of travel time; the window is widened by that much so a later sound
    from the other side is still caught wherever the tap was made."""
    rate, x = plant
    duration_h = len(x) / rate / 3600
    clicks = detect(x, rate, PLANT_BAND, k)
    window = coincidence_window(spacing_m, sync_error_s)
    if align:
        window += spacing_m / SPEED_OF_SOUND
    out = {"duration_h": duration_h, "window_ms": window * 1e3, "detected": len(clicks)}
    kept, by_control, by_room = clicks, [], []
    if control is not None:
        ctl = detect(control[1], control[0], PLANT_BAND, k)
        off = clock_offset(clicks, ctl) if align else 0.0
        kept, by_control = remove_coincident(kept, ctl, window, off)
        out["control_events"] = len(ctl)
    if reference is not None:
        room = detect(reference[1], reference[0], ROOM_BAND, k)
        off_room = clock_offset(clicks, room) if align else 0.0
        kept, by_room = remove_coincident(kept, room, window, off_room)
        out["room_events"] = len(room)
    out.update(kept=len(kept), removed_by_control=len(by_control), removed_by_room=len(by_room),
               clicks_per_hour=len(kept) / duration_h if duration_h else 0.0,
               events={"kept": kept, "control": by_control, "room": by_room})
    return out


def time_expand(signal: np.ndarray, rate: int, centre_s: float, factor: int = 10,
                half_ms: float = 10.0) -> tuple[int, np.ndarray]:
    """Cut a short clip around a click and give it a sample rate factor times lower, so a 50 kHz
    click plays at 5 kHz and lasts factor times longer. Nothing is resampled."""
    if factor < 1:
        raise ValueError("factor must be 1 or more")
    if half_ms <= 0:
        raise ValueError("half_ms must be more than 0")
    length_s = len(signal) / rate
    if not 0 <= centre_s <= length_s:
        raise ValueError(f"time {centre_s} s is outside the recording (0 to {length_s:.3f} s)")
    i = int(centre_s * rate)
    h = max(1, int(half_ms * 1e-3 * rate))
    return rate // factor, signal[max(0, i - h):min(len(signal), i + h)]


# ---------------------------------------------------------------- study helpers

def allocate(blocks: int, seed: int) -> list[dict]:
    """One pot per treatment in every block, in a shuffled bench position. Keep the seed."""
    if blocks < 1:
        raise ValueError("need at least one block")
    rng = random.Random(seed)
    rows = []
    for b in range(1, blocks + 1):
        order = list(TREATMENTS)
        rng.shuffle(order)
        rows += [{"block": b, "position": p, "treatment": t, "pot_id": f"B{b}-{t}"}
                 for p, t in enumerate(order, start=1)]
    return rows


def summarize(rows: list[dict]) -> dict:
    """Mean clicks per pot-hour by treatment from rows with pot_id, treatment, kept_clicks, hours.
    Pools each pot first so a pot recorded longer does not count more."""
    pots: dict[str, dict] = {}
    for r in rows:
        if r["treatment"] not in TREATMENTS:
            raise ValueError(f"unknown treatment {r['treatment']!r}")
        hours, clicks = float(r["hours"]), int(r["kept_clicks"])
        if hours <= 0 or clicks < 0:
            raise ValueError(f"{r['pot_id']}: hours must be > 0 and clicks >= 0")
        p = pots.setdefault(r["pot_id"], {"treatment": r["treatment"], "hours": 0.0, "clicks": 0})
        if p["treatment"] != r["treatment"]:
            raise ValueError(f"{r['pot_id']}: treatment changed between rows")
        p["hours"] += hours
        p["clicks"] += clicks
    out = {}
    for t in TREATMENTS:
        rates = [p["clicks"] / p["hours"] for p in pots.values() if p["treatment"] == t]
        if rates:
            out[t] = {"pots": len(rates), "mean_clicks_per_hour": sum(rates) / len(rates),
                      "min": min(rates), "max": max(rates)}
    return out


# ---------------------------------------------------------------- command line

def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--plant", required=True)
    a.add_argument("--control")
    a.add_argument("--reference")
    a.add_argument("--spacing", type=float, default=0.5, help="largest microphone spacing, m")
    a.add_argument("--sync-ms", type=float, default=2.0, help="clock error between channels, ms")
    a.add_argument("--k", type=float, default=10.0, help="threshold in robust spreads")
    a.add_argument("--align", action="store_true", help="line every channel up on a tap at the start (widens the window by spacing / speed of sound)")
    a.add_argument("--out", help="write kept and removed events to this CSV")
    e = sub.add_parser("expand")
    e.add_argument("wav")
    e.add_argument("time", type=float)
    e.add_argument("out")
    e.add_argument("--factor", type=int, default=10)
    al = sub.add_parser("allocate")
    al.add_argument("--blocks", type=int, required=True)
    al.add_argument("--seed", type=int, required=True)
    s = sub.add_parser("summarize")
    s.add_argument("csv")
    args = ap.parse_args(argv)

    if args.cmd == "analyze":
        res = analyze(read_wav(args.plant), read_wav(args.control) if args.control else None,
                      read_wav(args.reference) if args.reference else None,
                      args.spacing, args.sync_ms / 1e3, args.k, args.align)
        events = res.pop("events")
        if args.out:
            with open(args.out, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["status", *Event.__dataclass_fields__])
                w.writeheader()
                for status, evs in events.items():
                    for ev in evs:
                        w.writerow({"status": status, **asdict(ev)})
        print(json.dumps(res, indent=2))
    elif args.cmd == "expand":
        rate, x = read_wav(args.wav)
        r2, clip = time_expand(x, rate, args.time, args.factor)
        write_wav(args.out, r2, clip)
        print(f"{args.out}: {len(clip)} samples at {r2} Hz")
    elif args.cmd == "allocate":
        w = csv.DictWriter(sys.stdout, fieldnames=["block", "position", "treatment", "pot_id"])
        w.writeheader()
        w.writerows(allocate(args.blocks, args.seed))
    elif args.cmd == "summarize":
        with open(args.csv, newline="", encoding="utf-8") as f:
            print(json.dumps(summarize(list(csv.DictReader(f))), indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(_main(sys.argv[1:]))
    except ValueError as err:
        sys.exit(f"error: {err}")
