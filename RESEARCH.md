# PhytoListen research basis

Each reference was looked up on PubMed on 19 December 2026; titles, journals and DOIs below are as indexed there. The notes say what each source supports and what it does not.

## Airborne plant sounds

**Khait et al. (2023), Cell 186(7):1328–1336.e10.** [doi:10.1016/j.cell.2023.03.009](https://doi.org/10.1016/j.cell.2023.03.009)
Tomato and tobacco plants under drought or cutting emitted airborne ultrasonic sounds that were recorded in an acoustic box and a greenhouse and classified by machine learning. The study is the basis for this kit's question, distance (10 cm), sample rate choice and empty-pot control. It reports that well-watered plants made very few sounds, that most sounds came at very low soil water, and that its method recorded no sounds from almond or the woody parts of grapevine. It treats cavitation as one possible mechanism, not an established one.

## Contact acoustic emissions and cavitation

**Tyree & Dixon (1983), Plant Physiology 72(4):1094–1099.** [doi:10.1104/pp.72.4.1094](https://doi.org/10.1104/pp.72.4.1094)
Contact emissions at 0.1–1 MHz from *Thuja* sapwood, decaying within 20–100 µs, appeared only below a xylem pressure threshold and stopped when water potential was raised. Strong circumstantial evidence for cavitation as a source of contact emissions, at frequencies far above this kit's airborne band.

**Nolf et al. (2015), New Phytologist 208(2):625–632.** [doi:10.1111/nph.13476](https://doi.org/10.1111/nph.13476)
Across 16 species and three crop tree cultivars, the water potential at peak emission rate tracked the water potential at 50% loss of conductivity. The abstract notes that signal interpretation is still debated and that late-stage emissions are problematic. (An earlier draft cited this paper under the wrong authors and volume.)

**Vergeynst et al. (2016), Tree Physiology 36(6):786–796.** [doi:10.1093/treephys/tpw023](https://doi.org/10.1093/treephys/tpw023)
Clustering of grapevine emissions found three signal types; the cluster with 100–200 kHz content was strongly correlated with cavitation, and gas emboli could not explain all signals. Supports separate signatures for contact and airborne channels.

**De Roo et al. (2016), Applied Sciences 6(3):71.** [doi:10.3390/app6030071](https://doi.org/10.3390/app6030071)
Review of acoustic emission methods for drought-induced cavitation; there is no consensus on how vulnerability is best measured.

## Sound as a stimulus (later stages)

**Appel & Cocroft (2014), Oecologia 175(4):1257–1266.** [doi:10.1007/s00442-014-2995-6](https://doi.org/10.1007/s00442-014-2995-6)
Arabidopsis pre-treated with caterpillar feeding vibrations had higher defences when later fed upon, and responded differently to chewing than to wind or insect song.

**Veits et al. (2019), Ecology Letters 22(9):1483–1492.** [doi:10.1111/ele.13331](https://doi.org/10.1111/ele.13331)
*Oenothera drummondii* flowers produced sweeter nectar within 3 minutes of bee-flight playback; the response was frequency-specific.

**Appel & Cocroft (2023), Trends in Ecology & Evolution 38(7):623–630.** [doi:10.1016/j.tree.2023.02.001](https://doi.org/10.1016/j.tree.2023.02.001)
Opinion piece: plant responses to natural sound and vibration are barely explored, and tests need methods that precisely measure and reproduce the stimulus the plant receives. (An earlier draft gave the wrong journal.)

**Mos, Kassner & Robson (2026), Plant Signaling & Behavior 21(1):2709223.** [doi:10.1080/15592324.2026.2709223](https://doi.org/10.1080/15592324.2026.2709223)
Review: plant responses to sound are highly context-dependent, the primary sites of perception are unresolved, and methods need standardizing.

## Corrections carried from the design notes

The first design notes for this product (December 2026) were checked against sources on 19 December 2026. Changes made here:

- Cavitation is described as the leading candidate for airborne clicks, not the established cause.
- The click band is 20–100 kHz at 384 kS/s. The notes claimed 20–150 kHz at sample rates (192–250 kS/s) that cannot hold it.
- Two low-cost MEMS microphones in the notes are rated only to 10–20 kHz; the kit uses a full-spectrum USB microphone and a click check before use.
- The MCP3202 ADC (100 kS/s) and the "80+ kHz" substitute microphone are dropped.
- Phase 1 is tomato only; woody crops go to the contact kit.
- Coincidence windows come from microphone spacing and clock error, not a fixed ±5 ms.
- The drought label comes from pot weight, not "below 25% soil moisture".
- The accuracy target follows the published benchmarks rather than an unsupported 80%.
- The GPU hub, gas sensor, camera, stimulus playback and multi-plant network are deferred; their prices and claims (for example red:far-red from the AS7341, green-leaf volatiles from the BME688) were not carried over.
