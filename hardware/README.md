# SpectraFeed: 3D-printable parts

Sample cup and transport cover for the optical head.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `cup.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/cup.stl` | 44.8 × 44.8 × 20.4 | 9.5 | 9.5 | 1% |
| `stl/cover.stl` | 50.4 × 50.4 × 8.4 | 7.0 | 6.9 | 1% |
| **All** | | 16.5 | 16.4 | 1% |

**Revision 3 (2026-12-18):** both parts get a half-round rim, a 0.6 mm chamfer on the bed edge (stops elephant's foot) and a 1 mm fillet where the floor meets the wall, so the cup is easier to clean. They are already 2.4 mm thin-walled vessels, so the saving is about 1%. The 40 mm bore, 18 mm depth, wall, floor and the cover's 45.6 mm bore are unchanged (checked by `parts_check.json` with `tools/parts_check/parts_check.py` from the website repo). The older `cup.stl` and `cover.stl` beside `cup.scad` are earlier exports; the current files are in `stl/`. Volumes are solid volumes; actual filament depends on infill.

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/spectrafeed/

Licence: CERN-OHL-P-2.0 (hardware).
