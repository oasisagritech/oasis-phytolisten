# PhytoListen: 3D-printable parts

A bench stand that holds one AudioMoth USB Microphone in front of a potted stem, and a guide that sets the 100 mm distance. The holder is open in front and in the middle, so no plastic stands between the microphone and the plant. The arm slides up and down an 8 mm rod and the holder tilts at least 30 degrees each way.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `phytolisten.scad` (OpenSCAD 2021.01 or later). **Measure your board before printing.** The microphone board is 35 × 40 mm. The maker's [datasheet](https://github.com/OpenAcousticDevices/Datasheets) has no board drawing, so the switch, lights, sockets and microphone hole were placed from the straight-on photos on the [seller's page](https://groupgets.com/products/audiomoth-usb-microphone), to about half a millimetre. The 1.6 mm board thickness is an assumption. Edit `board_w`, `board_h` and `board_t` to match.

| File | Print | Size X × Y × Z (mm) | Solid volume (cm³) |
|---|---|---|---|
| `stl/base.stl` | 4 | 110 × 80 × 34.45 | 55.5 |
| `stl/arm.stl` | 4 | 81 × 16.4 × 14 | 12.0 |
| `stl/mic-holder.stl` | 4 | 41.5 × 60 × 12.6 | 7.4 |
| `stl/distance-guide.stl` | 1 | 41.5 × 104 × 3 | 3.4 |

One stand per pot: watered, drought, cut and empty pot. Each stand also needs one 8 mm rod about 300 mm long and three M4 screws with two nuts.

## Set up

1. Push the rod into the base and tighten the M4 side screw. It cuts its own thread.
2. Clamp the arm on the rod at stem height. Join the holder to the fork with an M4 screw and nut.
3. Slide the board into the rails with the Micro-USB socket at the open end and the plain printed side facing the plant. The rail is cut away beside the slide switch and the two lights. Tape the cable to the rod so it cannot pull the board.
4. Rest the wide end of the guide on the front of the holder and move the stand until the flat tip touches the stem. The board face is then 100 mm from the stem.
5. Take the guide away before recording. Write down the distance you measured.

Plastic can reflect sound and carry knocks along the rod. Run the empty-pot and tap checks in `STUDY.md` with the stands in place, and put foam under each base.

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/phytolisten/

**Changed 21 December 2026:** the first version of the holder did not clear the switch, the lights or the 4.3 mm tall headphone socket. Use the current `mic-holder.stl`.

Licence: CERN-OHL-P-2.0 (hardware).
