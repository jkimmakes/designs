# Full P20 PETG moving parts

Seven complete daily scoops numbered 1–7 and one complete overflow drawer fit on a single MK3S bed. Use PETG for every part on this plate. The main tray/receiver remains a separate PLA print.

Slicer estimate: **11 h 39 min 22 s**, **145.46 g PETG**. 0.20 mm layers, 0.4 mm nozzle, four perimeters, 15% gyroid, 240 C nozzle, 85 C first-layer / 90 C later bed. **No brim, skirt, raft, supports or wipe tower.** Normal front-apron purge lines remain.

`parts/` contains the full printable meshes. The original P20 daily shape is preserved outside a small engraved-digit region high in the front grip; no spring root or stop is replaced. The overflow uses the latest full raw/relaxed-spring P20 mesh, rather than the deflected seated inspection pose. `prepare.py` checks source integrity, closed solids, unchanged geometry outside the digits and plate spacing. `slice.py` embeds the PETG settings in the full project, slices without an external profile, and audits the actual G-code's material, eight object names, temperatures, extrusion bounds, volumetric flow and adhesion/support settings. All eight parts begin on the first layer.

Open `slice-review/P20_7_SCOOPS_AND_OVERFLOW_PETG_NO_BRIM_MK3S.3mf` in PrusaSlicer for the complete project. The arranged model-only STL/3MF are one level above. Actual upload/start status is recorded in `../../print-jobs/2026-11-12/petg-preflight.json`; preparation or slicing does not imply a print has started.
