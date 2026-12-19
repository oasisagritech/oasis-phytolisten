# PhytoListen study protocol: airborne clicks from drying and cut tomato plants

Version 0.1 · 19 December 2026 · Concept. Write the final version and its analysis plan into a public registration (for example OSF) before the first plant is recorded.

## Question

After sounds also heard by an empty-pot microphone or a room microphone are removed, do drying and cut tomato plants click more often per hour than well-watered plants and empty pots?

This repeats the core of Khait et al. (2023) with low-cost parts. It does not test plant communication, perception or early warning in a crop.

## Units and treatments

- **Plant:** tomato (*Solanum lycopersicum*), one cultivar, same age, one plant per pot. Tomato is used because the published airborne method recorded it; woody plants gave no recordable airborne sounds with that method.
- **Treatments, one pot each per block:** watered (kept near pot capacity), drought (watering stopped on day 0), cut (stem cut near the soil on the recording day, recorded at once and for the next hours), empty pot (same substrate, no plant).
- **Blocks:** at least 6. Assign bench positions with `python phytolisten.py allocate --blocks 6 --seed <seed>` and archive the seed and output before day 0.
- **Recording:** each pot's microphone 10 cm from the stem, pointed at it, inside a foam-lined box. Record the same hours every day for each block.

## Measurements

| What | How | When |
| --- | --- | --- |
| Clicks | AudioMoth USB Microphone at 384 kS/s, 16-bit WAV | Continuous during recording hours |
| Room sounds | Audible-range USB microphone outside the pots, 48 kS/s | Same hours |
| Alignment | One sharp tap heard by every microphone at the start of each session, made at the middle of the bench, about the same distance from every microphone. Run `analyze` with `--align`, which lines the control and room microphones up on it | Each session |
| Soil water | Pot weight on a balance (gravimetric), plus one substrate sample dried per batch to set the dry weight | Daily at the same hour |
| Air | Temperature and humidity (SHT45) for vapour pressure deficit | Logged with the audio |
| Plant state | Photo of each plant from a fixed position; first visible wilting noted by an observer who does not see the click counts | Daily |

Drought labels come from pot weight, not a fixed soil-moisture percentage. In the published work most sounds came at very low soil water (5% volumetric water content or less), so a threshold borrowed from elsewhere would mislabel the data.

## Before plant work

1. Check every ultrasonic microphone with a repeatable broadband click at a fixed distance. Archive the recordings and the gain settings.
2. Record 24 hours with empty pots only. The kept click rate after subtraction is the false-click rate of the bench.
3. Tap the bench and the box at several points and confirm the coincidence window removes the taps on every channel. Set the window with `--spacing` equal to the largest distance between microphones and `--sync-ms` from the measured clock drift over a session. With `--align` the window is widened by the travel time across that spacing, because a tap made off centre reaches one microphone first and that delay ends up in the measured clock offset.

## Primary endpoint

Kept clicks per pot-hour over the recording hours of each day, after subtraction, by treatment. Summarize with `python phytolisten.py summarize`, which pools each pot before averaging.

**Primary contrasts:** drought vs watered and cut vs watered, within blocks, on days when the drought pots have lost a prespecified share of their water (set from the pilot and registered). Report each contrast with an interval, not only a p-value.

**Benchmarks from the published work:** about 70% accuracy separating drought from cut sounds, and 84% separating drought from control in a greenhouse. A per-click classifier is not the primary analysis here because watered plants make very few clicks.

## Secondary

- Whether click onset in drought pots comes before the observer's first note of visible wilting.
- Click features (peak frequency, length, amplitude) by treatment.
- Rate of clicks removed by the control and room microphones, as a measure of how noisy the bench is.

## Stopping and reporting

Record until the drought pots reach the prespecified water loss or 14 days, whichever comes first. Publish raw WAV files, the event CSVs, pot weights, photos, the allocation and the code version, whether the result is positive, negative or unclear. Report every pot that was dropped and why.

## Limits

One cultivar, one box, one room. A positive result shows the bench can hear what the published study heard; it does not show a field instrument works. Microphones are checked with a repeatable click, not calibrated in dB SPL, so absolute levels are not comparable with the published 61–66 dB SPL at 10 cm.
