# PhytoListen

<a href="https://certification.oshwa.org/ca000084.html"><img src="assets/oshw-certified-CA000084-wide.svg" alt="OSHW certified open source hardware, UID CA000084" width="240"></a>

Version 0.1.1 is [OSHWA-certified open source hardware](https://certification.oshwa.org/ca000084.html), ID CA000084. See [Open hardware](#open-hardware) for what that covers.

**Concept (TRL 2)** · Click counter with control and room-microphone subtraction: software checked on synthetic recordings only ([checks and limits](SOFTWARE-EVIDENCE.md)). No physical build, plant recording or field trial yet.

Ultrasonic microphones 10 cm from potted tomatoes count short clicks. One more ultrasonic microphone over an empty pot and an audible-range microphone in the room hear the knocks, fans and footsteps, and anything they also heard is taken out of the plants' counts.

**After outside sounds are removed, do drying and cut tomato plants click more often than well-watered plants and an empty pot?** [Product page](https://oasisagritech.org/products/phytolisten/) · Contact version for woody stems: [XylemPop](https://github.com/oasisagritech/oasis-xylempop)

## Current evidence

Concept. The analysis software runs on synthetic recordings and passes its tests. No microphone has been bench-tested, no plant has been recorded, and the airborne result this kit sets out to repeat comes from one laboratory ([Khait et al. 2023](https://doi.org/10.1016/j.cell.2023.03.009)). Nothing here detects drought, pests or disease in a crop.

## What it does

1. **Listen.** Each ultrasonic channel is recorded at 384 kS/s, so it can hold sound up to 192 kHz. The software counts clicks in the 20–100 kHz band, which covers the published airborne peaks of about 50–58 kHz. It refuses a band that a recording's sample rate cannot hold.
2. **Remove what is not the plant.** A click is dropped if the empty-pot microphone or the room microphone heard a sound at the same time. "The same time" is a window set from the microphone spacing (sound covers about 0.34 m per millisecond), the clock error between microphones and a margin, not a fixed few milliseconds.
3. **Line the clocks up.** Separate USB microphones keep separate clocks. A sharp tap at the start of each session, heard by every microphone, lets the software measure the offset.
4. **Hear it.** Any click can be saved as a 10x slowed copy, so a 50 kHz click plays at 5 kHz.
5. **Count per plant-hour.** Well-watered plants made fewer than one sound per hour in the published work, so the study compares click rates per pot and hour, not single clicks.

## Assemble the first bench

Parts are in [BOM.csv](BOM.csv), with the supplier and the date each price was read. About $487 for the priced parts (four ultrasonic microphones and their cables, the Pi and its supply and card, the climate sensor), before freight, tax and the quoted items (room microphone, powered USB hub, balance, enclosure, stand rods and screws, printing, pots and seedlings). Prices are planning figures, not quotes. The AudioMoth USB Microphone was still sold out at its US distributor on 21 December 2026, and no Canadian seller was found. The same shop had the larger AudioMoth Dev board in stock ($89.99, same microphone part, up to 384 kS/s); it would need the maker's USB microphone firmware, which we have not tested on it, and it does not fit the printed holder.

Before any plant work, check each ultrasonic microphone with a repeatable broadband click (for example a 0.5 mm pencil lead broken against a hard surface at a fixed distance) and keep the recordings. Two low-cost MEMS microphones named in early notes are rated only to 10–20 kHz, so do not substitute a microphone without this check.

## 3D-printable parts

A microphone stand (print four) and a 100 mm distance guide: OpenSCAD source and STL files are in [`hardware/3d/`](https://github.com/oasisagritech/oasis-phytolisten/tree/main/hardware/3d). [Turn them in 3D](https://oasisagritech.org/designs/phytolisten/). CAD only: not yet sliced, printed or fit-checked.

## Run the software

Python 3.10 or later with NumPy. From this folder:

```sh
python -m unittest -v
python synth.py synthetic
python phytolisten.py analyze --plant synthetic/plant.wav --control synthetic/control.wav \
    --reference synthetic/room.wav --spacing 0.5 --sync-ms 0 --out synthetic/events.csv
python phytolisten.py expand synthetic/plant.wav 1.54 slowed.wav
python phytolisten.py allocate --blocks 6 --seed 4117
python phytolisten.py summarize example-hourly.csv
```

`analyze` prints the counts and writes every kept and removed event, with its time, length, amplitude and peak frequency. `summarize` pools each pot before averaging, so a pot recorded for longer does not count more. The example files are synthetic.

## Study and references

[Study protocol](STUDY.md) · [Annotated research basis](RESEARCH.md) · [Bibliography CSV](references.csv)

## What it cannot tell you

- A click is a sound, not a diagnosis. Cavitation is the leading candidate source of airborne plant clicks, but the mechanism is not settled and other tissues also emit.
- The published airborne method recorded no sounds from almond or the woody parts of grapevine. Olive, date and citrus are not airborne targets until shown otherwise; use the contact kit, XylemPop, for woody stems.
- Contact studies place cavitation-linked emissions at 100–200 kHz and above, outside this kit's 20–100 kHz airborne band.
- Whether clicks start before visible wilting has not been measured; the study records both so it can be.
- Subtraction only removes sounds the control or room microphone also heard. A sound that reaches only the plant microphone stays in the count.

## Later stages (not built)

Earlier design notes describe a larger platform: a stem-contact pod, an audible sound classifier, playback of stimuli with sham trials, several plants on one network and a GPU hub. Those parts stay out of this kit until the first bench result exists. If the bench works, the next step is a stimulus trial with randomized active and sham playback, built on [Leaf Vibration](https://github.com/oasisagritech/oasis-leaf-vibration).

## Open hardware

Version 0.1.1 of this design was certified by the Open Source Hardware Association (OSHWA) on 28 December 2026, with the ID [CA000084](https://certification.oshwa.org/ca000084.html). The certification covers version 0.1.1 only; a later version would need its own certification and ID. It is about openness, meaning that the files here let anyone study, build, change and sell the design. It says nothing about how well the instrument works. This is still a concept: nothing has been built or recorded.

**Certified files.** The certificate covers the design files as they were in this repository on 28 December 2026, at [commit 68f654a](https://github.com/oasisagritech/oasis-phytolisten/tree/68f654a574501240bc175b1110574661cd05c8c3). The v0.1.1 release archive does not contain the CAD files. Later changes, on the main branch and in later releases, are not covered by the certificate.

## Cite

Haddad H. (2026). PhytoListen v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.25407630

This DOI always resolves to the latest archived version.

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

## Licensing

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the parts list in [BOM.csv](BOM.csv) and the 3D parts): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation and example data (this README, the study, research notes and CSV examples): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

Third-party publications retain their own rights.

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.
