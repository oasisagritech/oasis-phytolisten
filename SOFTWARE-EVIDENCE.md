# PhytoListen · software checks

19 December 2026 · Stage: Concept (TRL 2). These are software checks on synthetic data, not a hardware, plant or field result.

**Tested function** — Click detection, control and room-microphone subtraction, clock alignment, slowed playback and the per-pot summary. All inputs are synthetic.

## Result

20 automated tests passed. In synthetic sessions of 20 s at 384 kS/s, every artificial 50 kHz burst was found and its peak frequency fell within 3 kHz of 50 kHz. Without a control, broadband knocks were counted as clicks. With the empty-pot channel, or the room channel alone, every knock was removed and every burst kept. A window narrower than the travel time across the microphone spacing let a knock through. A shared tap recovered a 0.25 s clock offset, and with `--align` a room recording that started 0.25 s late still removed every knock. A tap made beside one microphone, 1.5 m from the other, no longer let a later knock from the far side through. A request to slow down a moment outside the recording is refused instead of returning the wrong stretch of audio. Bands above the recording's Nyquist limit were refused (150 kHz at 192 and 250 kS/s). Across 15 synthetic seeds, the kept count equalled the true burst count every time.

The synthetic bursts are clean damped sine waves well above the noise floor. Real clicks are quieter, varied and mixed with room sound, so these results say only that the code does what it is written to do.

## Repeat the run

Python 3.10 or later with NumPy, from this folder:

```
python -m unittest -v
python synth.py synthetic
python phytolisten.py analyze --plant synthetic/plant.wav --control synthetic/control.wav --reference synthetic/room.wav --spacing 0.5 --sync-ms 0
```

## Evidence still needed

Check each microphone with a repeatable click. Record 24 hours of empty pots to measure the bench's false-click rate. Measure clock drift between USB microphones over a session. Then record plants as in [STUDY.md](STUDY.md).

See [test log](software-evidence/run.txt).
