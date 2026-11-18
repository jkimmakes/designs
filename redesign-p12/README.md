# P12 — broad catch and relaxed PETG spring

This matched test replaces the shallow P11 receiver recess with a substantial catch and a single broad spring per moving part. Print the two compact **PLA receivers first**. The matching P12 sliders are a later **PETG** print; they are not included in the PLA job.

## Interface

- Actual catch engagement: **1.2 mm** for both daily and overflow parts, allowing for running clearance.
- Daily bump projection: 1.5 mm; overflow: 1.6 mm. Nominal receiver pocket depth: 1.5 mm.
- The spring relaxes when fully seated, with no nominal seated preload. Its root is 2 mm thick, tapering to 1.5 mm, with rounded transitions.
- Interior daily dividers use a through-window in the full 3.3 mm web instead of leaving a thin backing wall. The window is 10 mm long, with a 45-degree roof and 4.5 mm of material above its apex. Only one catch operates in each bay.
- The last daily outer wall and the thicker overflow wall use blind pockets to preserve the outside enclosure.
- Existing closed-position shoulders remain separate from the spring catch.

The receivers are cropped from the proposed full body. The overflow crop includes two low crossbars joining its rails, leaving the center underside open. Its upper enclosure and pill spillway are omitted from this compact test. It tests retention and sliding fit, not pill flow or final closure. The proposed full body is reference geometry, not the current print.

## Print now

Use `slice-review/01_P12_RECEIVERS_ONLY_PLA_NO_BRIM_MK3S.3mf` or its matching G-code. The complete project contains embedded settings and has been verified by slicing without an external profile.

| Setting | Value |
|---|---|
| Material | PLA, fixed receiver sections only |
| Printer | Prusa MK3S / MK3S+, 0.4 mm nozzle |
| Layer height | 0.20 mm |
| Perimeters / infill | 4 / 15% gyroid |
| Nozzle / bed | 215°C first layer, 210°C later / 60°C |
| Brim, skirt, raft, supports, wipe tower | All disabled |
| Estimate | 1 hour 55 minutes; 22.35 g |

The plate contains exactly `daily_receiver_PLA` and `overflow_receiver_PLA`. Native receiver exports retain assembly coordinates; use the arranged plate for printing. Normal MK3S startup purge lines are retained.

## Matching parts and evaluation

Later, print `daily_slider_PETG.stl` and `overflow_slider_PETG.stl` in PETG for the compact retention trial. The full P12 scoop and overflow drawer are also exported, but are unnecessary for this first test. Old paired-spring P9/P11 pieces are not the matched P12 trial parts.

The arranged compact PETG plate is `fit-prints/02_P12_MATCHING_SLIDERS_ONLY_PETG_NO_BRIM.3mf`; the complete sliced project and G-code with `_MK3S` suffix are in `slice-review/`. It contains exactly one daily slider and one overflow slider. Use `prepare_petg.py` then `slice_petg.py` to regenerate it without changing the PLA receiver plate. The source/export hashes are checked against the passing P12 geometry report before arrangement.

PETG settings use the installed official Generic PETG preset with the same MK3S printer settings: 240°C nozzle, 85°C first-layer bed and 90°C later, 0.20 mm layers, 4 perimeters, and 15% gyroid infill. Brim, skirt, raft, supports, and wipe tower are disabled. Estimate: **1 hour 25 minutes, 17.26 g**. `validation/slicer_petg.json` verifies the embedded settings by slicing the delivered project without an external profile. `renders/PETG_toolpaths.png` shows inspected first-layer and 3 mm toolpaths, including the spring and catch.

Check that each slider reaches its shoulder, engages the catch, resists gentle taps and ordinary changes of orientation, and withdraws deliberately without cracking or binding. Repeat insertion/removal and inspect the root, catch, and receiver frame before adopting the interface in a full tray. Record which sample/material was tested and any visible wear. Pull force and durability remain unvalidated until this physical trial.

## Deterministic checks

`validation/geometry.json` records closed, connected positive solids; matching source/export hashes; 1.2 mm engagement; zero seated preload; closed body/lid clearance; receiver frame thickness; and a collision-free prescribed withdrawal path with imposed spring bending. Minimum remaining pill-wall separation is 2.49 mm daily and 3.47 mm overflow. The modeled print orientations contain no downward faces steeper than 45 degrees above the first layer.

`validation/slicer.json` records actual G-code material, temperatures, bounds, flow, two PLA-only objects, no supports/brim, and an embedded-project configuration check. CAD movement checks do not establish spring strain, pull force, creep, or fatigue life.

Rebuild in order with the project Python environment: `build.py`, `prepare.py`, `check_geometry.py`, `slice_now.py`, then `render.py`. Earlier revision sources are imported read-only; P12 does not rewrite them. Multi-angle inspection renders are in `renders/`.
