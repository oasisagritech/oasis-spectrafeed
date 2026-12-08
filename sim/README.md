# SpectraFeed virtual build

Tests the optical head and the pilot study before any part is bought. Two parts:

1. **Firmware emulation**: `hardware/head/head.ino` compiled unchanged for a PC, with the SparkFun
   AS7265x Triad replaced by an optical model (white and 875 nm IR LEDs, white tile or hay, six
   channels from 730 to 940 nm, counts clipped at 65535). Its serial output is read by the viewer's
   own `parseScan` from `software/viewer.html`, run in Node.
2. **Pilot-study Monte Carlo**: the 30-lot design in the README (20 development lots, 10 blind lots,
   3 fills per lot, ridge regression, MAE ≤ 2 points, |bias| ≤ 1, better than the mean baseline).

Neither is a measurement. Light levels and moisture sensitivity are assumptions; only the bench and
the lab assays can say whether the head works.

## Run

    python -m pytest sim -q      # builds the emulator (g++/clang++ or Visual Studio), 15 checks
    python sim/study_mc.py       # pass rates by moisture range and sensitivity

Needs Python with numpy and pytest, and Node.js for the viewer checks.

    sim/build/spectrafeed_host --commands dws
    sim/build/spectrafeed_host --commands dws --brightness 4 --ambient-sample 60
    sim/build/spectrafeed_host --absent-ms 7000

## What it found (2026-12-08)

**Firmware and viewer.** No faults. Output lines match what the viewer expects (it accepts the
Pico's CR LF line ends); a steady light leak through the hood cancels out in the dark subtraction;
other characters are ignored; a missing sensor repeats "Sensor unavailable" and the viewer refuses it.

**Optics (check on first power-up).** The Triad's lamps are a white LED, which gives almost no light
beyond about 750 nm, and an 875 nm IR LED. The 940 nm channel, the one closest to the 970 nm water
band, sits off both, and 810 nm falls between them. In the model 940 nm gets about 1.5% of the light
860 nm gets. With one gain for all channels there is a window where 860 nm stays below clipping and
940 nm stays above the viewer's 100-count minimum, but it is narrow:

- Set gain and integration on the white tile so that **860 nm reads 60–85% of full scale**, then
  check that 940 nm and 810 nm are each at least a few hundred counts above dark.
- If 940 nm is too weak, try raising only the IR LED current (25 mA) before changing gain.

**Light leaking during the sample read is not detected.** Lifting the hood or a room light changing
between `d` and `s` inflates the reflectance (by 30% at 940 nm in the test) and nothing exceeds 100%,
so the viewer gives no warning. Take a second `d` after `s` and compare the two dark lines; reject the
scan if they differ by more than a few counts.

**The pilot's pass rule can be met by a sensor that knows nothing about moisture.** 1,000 simulated
studies per setting:

| Hay moisture range | Useless sensor passes | 1%/point sensor passes | 2%/point sensor passes |
| --- | --- | --- | --- |
| 10–14% | 40% | 66% | 95% |
| 9–18% | 10% | 86% | 99% |
| 8–24% | 0% | 82% | 99% |

With a narrow range, always guessing the average already gives MAE near 1 point, so "MAE ≤ 2" is met
for free and "lower than the mean baseline" on 10 lots is close to a coin toss. Two changes fix it,
before any lots are collected:

- **Recruit lots that span at least 9 moisture points**, including deliberately under-dried ones.
- **Require held-out MAE at most 75% of the mean baseline.** That cuts the useless sensor's pass rate
  to 0–1% in every range and keeps 76–98% for a 1–2%/point sensor on 9–18% hay.

These are suggestions for the provisional targets in the README; the decision is the study team's.

## Assumptions

| Item | Value used | Basis |
| --- | --- | --- |
| LED spectra | white falls off above 650 nm (e-folding 45 nm); IR peak 875 nm, FWHM ~40 nm | SparkFun Triad lists 5700 K white and 875 nm IR LEDs; shapes assumed |
| Channel centres | 730, 760, 810, 860, 900, 940 nm (T U V W K L) | AS7265x datasheet |
| Hay reflectance | 0.38–0.45 | assumed |
| Repacking | 5% CV, 90% shared across channels | the README's bench target |
| Lot effects unrelated to moisture | 4% | assumed |
| Lab duplicates | 0.4 points SD | assumed |
| Moisture response by channel | 940 nm strongest, 900 nm 40% of it, shorter channels little | water band at 970 nm; strength swept |

## Not covered

LED warm-up drift, temperature of the head, real particle-size effects, and the actual absolute
signal. The three-day bench repeatability check in the README covers those.
