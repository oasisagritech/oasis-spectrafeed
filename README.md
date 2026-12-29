# SpectraFeed

**Prototype (TRL 2)** · bench trials pending. This is the stage shown on [oasisagritech.org](https://oasisagritech.org/products/spectrafeed/).

Can a scan of chopped Egyptian berseem hay help a grower decide which lots deserve a laboratory moisture check first? This Oasis Agritech prototype records reflected light at six wavelengths. The first study pairs those readings with moisture reported as a percentage of the original sample mass. Calibration, hardware trials and selection of a university partner are pending.

[Project page](https://oasisagritech.org/products/spectrafeed/) · [Try the spectrum viewer](https://oasisagritech.org/products/spectrafeed/kit/software/viewer.html)

## Start offline

Download and extract the kit. Open `software/viewer.html` in a browser. It starts with a synthetic dark reading, white-reference reading and sample reading. Change one sample count to see its effect, or paste three lines from the optical head. Save the raw readings under the sample ID and replicate number. Keep the original counts for later analysis. The viewer has no external dependencies.

## Assemble a single optical head

1. Print `hardware/cup.stl` and `hardware/cover.stl` in opaque dark material. The design has a 40 mm opening and 18 mm fill depth. Check fit and light leakage on the first print. Edit the dimensions in `hardware/cup.scad` if needed. The cap is for transport. Use a sealed bag for the assay split.
2. Mount the sensor facing down in a rigid, light-tight hood over the open cup. Start with a 15 mm air gap above the levelled surface, then use spacers to lock the first geometry that gives adequate reference signal without clipping. Record the distance. Place the diffuse white reference at the same surface height. Keep the head, printed cup and reference together as one numbered set.
3. With power disconnected, wire a Raspberry Pi Pico (RP2040) to the SparkFun Triad in its default I²C mode. Using the Arduino-Pico core and its default Pico Wire bus, connect Pico **GP4 (pin 6)** to SDA, **GP5 (pin 7)** to SCL, **3V3 OUT (pin 36)** to 3.3 V, and **GND (pin 38)** to GND. Follow the breakout labels. Both boards use 3.3 V logic. The sensor's onboard white and infrared LEDs provide the controlled light.
4. In Arduino IDE select Raspberry Pi Pico using the Earle Philhower Arduino-Pico core. Install the SparkFun AS7265X library and upload `hardware/head/head.ino`. The firmware uses fixed gain, integration time and LED current. Record any setting change as a new configuration. [Sensor and hookup documentation](https://www.sparkfun.com/sparkfun-triad-spectroscopy-sensor-as7265x-qwiic.html) · [Vendor raw-count example](https://github.com/sparkfun/SparkFun_AS7265x_Arduino_Library/blob/main/examples/Example4_ReadRawValues/Example4_ReadRawValues.ino)
5. Connect the Pico by USB data cable to the Pi, using the OTG adapter on the Pi Zero 2 W data port. Run a serial terminal at 115200 baud. With the hood closed, send **d** for LEDs off, **w** with the white standard in place, then **s** with hay at the same height. Copy the three returned lines into the viewer. Confirm that opening the hood changes a dark reading and that closing it restores the baseline.

## Buying the parts

Start with the university's existing bench and request an EGP assay quote. For the first purchased host, use the Pi.

| Component | Listing price (USD) | Procurement decision |
|---|---:|---|
| Raspberry Pi Zero 2 W starter kit including storage, PSU and OTG | get a quote | Host for the first bench. [PiShop](https://www.pishop.ca/product/raspberry-pi-zero-2-w-starter-kit/) lists it in Canadian dollars |
| SparkFun AS7265x Triad SEN-15050 | $69.95 | Optical sensor. [SparkFun](https://www.sparkfun.com/products/15050) |
| USB data cable, micro B | $2.95 | Connects the Pico to the host. [Adafruit](https://www.adafruit.com/product/592) |

The sensor and cable total $72.90 before the Pi kit, Pico, fixture, reference, shipping, tax and assays. Allow about $72–180 as a provisional reserve for common bench accessories if the university can lend a diffuse reference and balance. A purchased optical standard needs its own quote. Confirm stock, Egypt-compatible power supplies and transport costs before ordering. See `BOM.csv` for quantities. Consider a borrowed longer-wave spectrometer only after repeatability and blind-lot results identify a reason to change the optics.

## Egyptian testing options

**First choice — Kafrelsheikh University, Faculty of Veterinary Medicine.** Its Laboratory for the Analysis of Water, Feed and Food of Animal Origin lists moisture, crude protein, neutral detergent fiber and acid detergent fiber. Ask for feed analysis through the faculty at vet@vet.kfs.edu.eg or 047 311 6209, El Gaish Street beside Sanaa Park, Kafrelsheikh. [Analysis menu](https://kfs.edu.eg/engvet/display_dep.aspx?dep=3862&topic=113519) · [Faculty contacts](https://kfs.edu.eg/engvet/display.aspx?topic=23456)

**Giza alternative — Agricultural Research Center, Regional Center for Food and Feed.** The A2LA directory lists commercially available chemical testing at 9 El Gamma Street, Giza. Contact rcff.arc@gmail.com or +20 2 3573 2280. Confirm the specific hay moisture method and whether it is within the current scope. [A2LA laboratory entry](https://customer.a2la.org/index.cfm?event=directory.detail&labPID=F5EDD5E8-489B-42E8-8217-582F409B1B06)

**Commercial alternative — Lashin Feed, Quesna, Menoufia.** Its feed laboratory lists moisture analysis and a domestic contact number, 01229171465. Ask if it accepts outside berseem samples and can provide the requested gravimetric reference method. [Laboratory services](https://lashin-feed.com/en/the-lab/)

The plan assumes a lab conversation can take place. Before sending material, obtain its written method, sample mass, packaging and transport instructions, duplicate agreement, fees, turnaround and permission for publishing anonymized paired data. Confirm which site can supply independently identified lots.

## Field validation protocol

### Before commissioning the pilot

- [ ] **Get the lab instructions and quote in writing.** Start with Kafrelsheikh University’s Faculty of Veterinary Medicine (vet@vet.kfs.edu.eg, 047 311 6209). Ask whether the lab accepts berseem hay for gravimetric moisture testing on an as-received basis. Request the minimum sample mass, sealing and transport instructions, turnaround time, and an EGP quote for 30 samples plus five blind duplicates. Save the reply with the study records.
- [ ] **Check whether the same hay gives consistent scans.** Assemble the optical head on the Raspberry Pi. On each of three days, scan a stationary white reference 10 times, then empty and refill the cup 10 times from one well-mixed hay sample. Save each reading. For each retained wavelength, aim for a coefficient of variation (standard deviation divided by mean) of 2% or less on the reference and 5% or less on the hay repacks. If a target is missed, adjust the fixture or packing procedure and repeat the check.
- [ ] **Proceed to the 30-lot trial.** Once the lab terms are confirmed and the bench meets the repeatability targets, commission the assays. Scan three separate cup fills per lot and seal a matching lab portion as instructed. Reserve 10 entire lots for blind evaluation before fitting the moisture model on the other 20.

1. **Define the reference.** Request gravimetric moisture on an as-received, wet basis with method ID, drying conditions and duplicate results. If the lab reports as-received dry matter, moisture percent is 100 minus dry-matter percent. Avoid pooling results from different methods until split samples establish agreement.
2. **Test the bench.** On three days collect 10 scans of a stationary reference, then 10 independently repacked scans of the same well-mixed hay. Repeat with room lights on and off around the closed hood. Log dark counts, white counts and channel spread. Reject clipping, a white-minus-dark signal below 100 counts, or a channel whose sample signal sits within three dark standard deviations of zero. Check the actual hardware saturation limit at the chosen integration setting. Provisional repeatability goals are ≤2% coefficient of variation on the reference and ≤5% on repacks for retained channels. Rework the geometry if repacking dominates. Fix retained channels before unblinding.
3. **Pair physical samples.** Aim for 30 separately identified harvest or delivery lots from at least three sources over several days. Mix subsamples from each lot using the lab's sampling guidance. Apply the same recorded chop and packing procedure. Prepare three independent cup fills and seal a representative companion split immediately. Record timestamps, fill masses, lot and lab split IDs in `study/samples.csv`. Submit blind duplicates for at least five lots. A lab duplicate or repeat scan does not add an independent lot.
4. **Reserve 10 whole lots before modelling.** Balance source and collection day where feasible. Keep every scan and duplicate from a lot on its assigned side. Average accepted replicates per lot. Fit a ridge regression on the 20 development lots, fitting scaling and selecting regularization only inside grouped development folds. Compare with always predicting the development-set mean moisture. Freeze preprocessing, model and exclusion rules before opening the 10 reference results.
5. **Decide whether to continue.** Report the moisture range, error of every held-out lot, mean absolute error in percentage points, signed bias, duplicate disagreement and rejected-scan rate. Provisional feasibility targets are MAE ≤2 percentage points, absolute bias ≤1 point, and lower MAE than the mean baseline. Agree the operational tolerance with the lab and end user before collecting labels. A narrow moisture range, poor reference agreement or too few accepted lots calls for another pilot. Passing leads to a fresh harvest/site evaluation before field use.

## What it cannot tell you

The viewer estimates relative light return. The six-band head ends at 940 nm and its useful range depends on illumination and signal strength. Physical testing will determine whether it contains enough information to estimate moisture. Protein, NDF and ADF each require separate reference results, suitable optics and independent validation. Keep the project at the research stage until measured performance supports a farm decision.

## Virtual board

`sim/board` runs the compiled head program, with the real SparkFun library, on a virtual Pico wired to a model of the AS7265x. Dark, tile and hay scans match the light on the sensor, and the lamps go off after each scan.

## Cite

Haddad H. (2026). SpectraFeed v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24847323

This DOI always resolves to the latest archived version.

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list, [BOM.csv](BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/`](hardware/). [Turn them in 3D](https://oasisagritech.org/designs/spectrafeed/). CAD only: not yet sliced, printed or fit-checked.
