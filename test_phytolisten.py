"""Checks on synthetic recordings only. Run: python -m unittest -v"""
import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

import phytolisten as pl
import synth


def matched(events, times, tol=0.002):
    return sum(any(abs(e.peak - t) <= tol for e in events) for t in times)


class Detection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = synth.make()
        cls.plant = (synth.RATE, cls.s["plant"])
        cls.control = (synth.RATE, cls.s["control"])
        cls.room = (synth.ROOM_RATE, cls.s["room"])

    def test_finds_every_synthetic_click(self):
        ev = pl.detect(self.s["plant"], synth.RATE, pl.PLANT_BAND)
        self.assertEqual(matched(ev, self.s["click_times"]), len(self.s["click_times"]))

    def test_peak_frequency_is_near_the_burst(self):
        ev = pl.detect(self.s["plant"], synth.RATE, pl.PLANT_BAND)
        clicks = [e for e in ev if min(abs(e.peak - t) for t in self.s["click_times"]) < 0.002]
        for e in clicks:
            self.assertAlmostEqual(e.peak_hz, 50_000, delta=3_000)

    def test_without_control_the_knocks_are_counted(self):
        res = pl.analyze(self.plant)
        self.assertGreater(res["detected"], len(self.s["click_times"]))

    def test_control_removes_knocks_and_keeps_clicks(self):
        res = pl.analyze(self.plant, self.control, spacing_m=self.s["spacing_m"], sync_error_s=0.0)
        kept = res["events"]["kept"]
        self.assertEqual(matched(kept, self.s["click_times"]), len(self.s["click_times"]))
        self.assertEqual(matched(kept, self.s["knock_times"], tol=0.01), 0)
        self.assertEqual(res["kept"], len(self.s["click_times"]))

    def test_reference_microphone_alone_removes_knocks(self):
        res = pl.analyze(self.plant, reference=self.room, spacing_m=self.s["spacing_m"], sync_error_s=0.0)
        self.assertEqual(matched(res["events"]["kept"], self.s["knock_times"], tol=0.01), 0)
        self.assertEqual(matched(res["events"]["kept"], self.s["click_times"]), len(self.s["click_times"]))

    def test_a_window_too_narrow_for_the_spacing_lets_knocks_through(self):
        # +/-0.1 ms is narrower than the 1.46 ms travel time across 0.5 m: knocks survive
        kept, _ = pl.remove_coincident(pl.detect(self.s["plant"], synth.RATE, pl.PLANT_BAND),
                                       pl.detect(self.s["control"], synth.RATE, pl.PLANT_BAND), 0.0001)
        self.assertGreater(matched(kept, self.s["knock_times"], tol=0.01), 0)

    def test_clock_offset_is_recovered_from_a_shared_tap(self):
        shifted = [pl.Event(e.start + 0.25, e.peak + 0.25, e.duration_ms, e.amplitude, e.peak_hz)
                   for e in pl.detect(self.s["control"], synth.RATE, pl.PLANT_BAND)]
        plant_ev = pl.detect(self.s["plant"], synth.RATE, pl.PLANT_BAND)
        off = pl.clock_offset(plant_ev, shifted)
        self.assertAlmostEqual(off, -0.25 - self.s["spacing_m"] / pl.SPEED_OF_SOUND, delta=0.002)


class Rules(unittest.TestCase):
    def test_window_grows_with_spacing(self):
        self.assertAlmostEqual(pl.coincidence_window(3.43, 0.0, 0.0), 0.010, places=6)
        self.assertGreater(pl.coincidence_window(5, 0.002), pl.coincidence_window(0.5, 0.002))
        with self.assertRaises(ValueError):
            pl.coincidence_window(-1, 0)

    def test_band_above_nyquist_is_refused(self):
        with self.assertRaises(ValueError):
            pl.check_band(192_000, (20_000, 150_000))   # 192 kS/s tops out at 96 kHz
        with self.assertRaises(ValueError):
            pl.check_band(250_000, (20_000, 150_000))   # 250 kS/s tops out at 125 kHz
        pl.check_band(384_000, (20_000, 150_000))
        pl.check_band(250_000, pl.PLANT_BAND)

    def test_silence_gives_no_events(self):
        self.assertEqual(pl.detect(np.zeros(38_400), 384_000, pl.PLANT_BAND), [])

    def test_time_expansion_lowers_the_rate_tenfold(self):
        x = np.zeros(384_000)
        rate, clip = pl.time_expand(x, 384_000, 0.5)
        self.assertEqual(rate, 38_400)
        self.assertEqual(len(clip), 7_680)   # 20 ms of samples, now played over 200 ms

    def test_wav_round_trip(self):
        x = 0.5 * np.sin(np.linspace(0, 100, 4800))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.wav"
            pl.write_wav(p, 48_000, x)
            rate, y = pl.read_wav(p)
        self.assertEqual(rate, 48_000)
        self.assertLess(np.max(np.abs(x - y)), 1e-4)


class Study(unittest.TestCase):
    def test_allocation_is_balanced_and_repeatable(self):
        rows = pl.allocate(5, 4117)
        self.assertEqual(rows, pl.allocate(5, 4117))
        for b in range(1, 6):
            self.assertEqual(sorted(r["treatment"] for r in rows if r["block"] == b), sorted(pl.TREATMENTS))

    def test_summary_pools_each_pot_first(self):
        rows = [
            {"pot_id": "A", "treatment": "drought", "kept_clicks": "30", "hours": "10"},
            {"pot_id": "A", "treatment": "drought", "kept_clicks": "30", "hours": "10"},  # 3/h over 20 h
            {"pot_id": "B", "treatment": "drought", "kept_clicks": "1", "hours": "1"},    # 1/h
            {"pot_id": "C", "treatment": "watered", "kept_clicks": "0", "hours": "12"},
        ]
        out = pl.summarize(rows)
        self.assertAlmostEqual(out["drought"]["mean_clicks_per_hour"], 2.0)
        self.assertEqual(out["watered"]["mean_clicks_per_hour"], 0.0)

    def test_summary_rejects_bad_rows(self):
        with self.assertRaises(ValueError):
            pl.summarize([{"pot_id": "A", "treatment": "music", "kept_clicks": "1", "hours": "1"}])
        with self.assertRaises(ValueError):
            pl.summarize([{"pot_id": "A", "treatment": "cut", "kept_clicks": "1", "hours": "0"}])

    def test_example_hourly_file_summarizes(self):
        here = Path(__file__).parent
        with open(here / "example-hourly.csv", newline="", encoding="utf-8") as f:
            out = pl.summarize(list(csv.DictReader(f)))
        self.assertEqual(set(out), set(pl.TREATMENTS))

    def test_command_line_on_synthetic_files(self):
        with tempfile.TemporaryDirectory() as d:
            with redirect_stdout(io.StringIO()):
                synth.main(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                pl._main(["analyze", "--plant", f"{d}/plant.wav", "--control", f"{d}/control.wav",
                          "--reference", f"{d}/room.wav", "--sync-ms", "0", "--out", f"{d}/ev.csv"])
            res = json.loads(buf.getvalue())
            truth = json.loads(Path(d, "truth.json").read_text())
            self.assertEqual(res["kept"], len(truth["click_times"]))
            self.assertTrue(Path(d, "ev.csv").read_text().startswith("status,"))


if __name__ == "__main__":
    unittest.main()
