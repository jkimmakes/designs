# P11 — one-piece PETG scoops with stronger retention

Decision, October 31: use **one PETG part per scoop, including its springs**. The user accepts either material arrangement and is concerned that a separate spring mounting joint could fail. This revision removes that extra joint. The existing P9 PLA receiver sections are reused unchanged.

This is an **unprinted prototype**. Local CAD and slicing checks are separate from establishing usable pull force, repeated-use durability and long-term spring set. No new job has been uploaded or started.

## Print the small retention test first

Open [the small PETG test project](slice-review/01_SMALL_retention_sliders_PETG_NO_BRIM_MK3S.3mf) as a project in PrusaSlicer. It contains two short sliders cut directly from the final daily and overflow scoop geometry, preserving the spring roots, detents, stops and running surfaces. Their length is 36 mm and maximum height 10.5 mm. They fit the PLA receiver samples from the October 30 print.

- Estimated **1 h 15 min 56 s; 15.18 g PETG** for both sliders.
- MK3S+ / 0.4 mm nozzle / 0.20 mm layers / four perimeters.
- **PETG throughout. No brim, skirt, raft, wipe tower or supports.**
- The installed official Generic PETG preset supplies 240°C nozzle, 85°C first-layer bed / 90°C later, and an 8 mm³/s flow limit. Match the eventual spool's requirements before starting.
- The delivered 3MF embeds the PETG settings. Slicing that project without an external profile was audited to confirm PETG temperatures, no adhesion borders, no supports and two PETG-labeled objects. The model-only files in `fit-prints/` are intermediate arrangement files; use the configured project linked above.
- The existing PLA receivers are not included. Neither the loaded filament nor the current bed state has been confirmed for this revision.

These short sliders are **bench samples, not pill containers**. First check that they reach their stops, resist gentle taps and remain seated when the empty receiver is tilted. Pull deliberately and compare both families. Repeat insertion/removal and check that the springs return without cracking or taking a visible set. A useful result permits printing the full scoops; an overly tight or loose result can be tuned with another small test instead of replacing the main tray.

![Small PETG-only test plate](renders/test_plate.png)

## Full parts after the retention test

The [complete two-scoop PETG project](slice-review/02_FULL_daily_and_overflow_PETG_NO_BRIM_MK3S.3mf) contains one full daily scoop and one full overflow drawer. Estimate: **3 h 6 min 6 s; 38.07 g PETG**, with the same no-brim, no-support settings. The daily sample retains its existing day-4 marking. This is not a plate containing all seven daily scoops.

Individual printable meshes are [daily scoop](exports/daily_scoop_PETG.stl) and [overflow drawer](exports/overflow_drawer_PETG.stl). Files marked `INSPECTION`, `rigid`, or `spring_inspection` are diagnostic geometry, not separate assembly parts. In particular, the closed inspection meshes show prescribed spring preload and must not replace the natural-shape print meshes.

The larger scoops are prepared for a subsequent physical test, not a claim that final retention is established. After that test, verify the full seven-supplement assortment and loaded pouring behavior.

## Retention changes

The detent's natural projection rises from **0.55 to 0.95 mm**. Its rounded, asymmetrical profile has a steeper withdrawal flank and a longer insertion ramp. The spring's nominal root thickness increases from **1.4 to 1.8 mm**, tapering to 1.5 mm near its rounded tip. The outer face remains 6 mm tall; the upper inner edge is beveled below the sloping relief roof. A wider anchor and 0.55 mm root corner radius support the spring. Spring height is bounded by the existing receiver roof.

The rigid stop shoulders have a wider root, a longer supported footprint and a slightly larger projection (0.68 mm). They limit inward travel. Pull-out retention comes from the spring detents, not those stops.

The P9 receiver pockets are still 0.45 mm deep. The new natural bump does not fit them uncompressed: **seated preload is intentional**. At the prescribed load station the closed displacement is approximately 0.253 mm daily / 0.148 mm overflow. Closed effective engagement past the running wall is about **0.41 mm for both**, compared with the old 0.25 / 0.15 mm nominal values. The free 0.95 mm projection must not be confused with usable closed engagement. These are measured geometric values, not a pull-force prediction.

The relief roof now rises at **45 degrees**, replacing the earlier flat bridge above the spring slots. The leaf's upper inner bevel leaves room for the larger prescribed bend. Actual mesh checks find no downward faces steeper than 45° above the first layer in either full scoop. The actual remaining gap from the designed relief to the cropped pill cavity exceeds 3.4 mm daily and 3.9 mm overflow. The pill-contact wall stays continuous.

![Integral spring highlighted for inspection](renders/spring_detail.png)

Amber highlights the integral spring only; it is printed in the same PETG as the entire scoop. The image is an underside cutaway of the actual mesh.

## Overflow shape carried forward

The P10 contour is preserved: the lowered pouring rim is **4 mm higher**, with a nominal low rim 6.2 mm above the floor, blended into the 13 mm side contour. The closure's inner profile matches the case's cove at both ends; the lateral seam remains 0.25 mm per side for sliding. Its outside face and upper rebate use the case datums. The lower rail and seat arrangement stays unchanged.

![Closed overflow fit, with prescribed spring preload](renders/closed_overflow.png)

## Source and deterministic checks

`config.json` exposes the spring, bump, relief and stop dimensions. `build.py` creates the natural PETG solids and explicit preloaded inspection poses. P8 supplies the established daily scoop shape; P10 supplies the revised overflow bowl and closure. P9 supplies the unchanged matched body and receiver sections. Those earlier files are preserved.

From the organizer root:

```sh
.venv/bin/python redesign-p11/build.py
.venv/bin/python redesign-p11/prepare.py
.venv/bin/python redesign-p11/check_geometry.py
.venv/bin/python redesign-p11/slice_review.py
.venv/bin/python redesign-p11/render.py
.venv/bin/python redesign-p11/evidence.py
```

`validation/geometry.json` checks source/export integrity, unchanged receiver hashes, connected printable parts, prescribed seated preload, lid clearance, positive stops, detent engagement, no free-leaf self-intersection at the prescribed maximum bend, remaining inner walls, and continuous prescribed insertion/removal paths. Intended stop contact at the first 0.02 mm is handled with exact convex-shoulder translation sweeps; the rest uses adaptive distance bounds. This establishes a geometric path, not the deformation a real spring will choose under contact.

`validation/slicer.json` audits both configured projects and their local G-code: PETG throughout, the intended temperatures, four perimeters, no supports or adhesion borders, two objects, bed bounds and the 8 mm³/s flow limit. Actual warnings/errors fail. The configured archive format follows [PrusaSlicer 2.9.6's importer/exporter](https://github.com/prusa3d/PrusaSlicer/blob/version_2.9.6/src/libslic3r/Format/3mf.cpp), including its semicolon-prefixed embedded settings. The projects are sliced without an external profile as a direct check that embedded PETG settings take effect.

`validation/release.json` ties those checks and the inspected render files to their hashes. Spring force, elastic strain, fatigue, creep, printed tolerances and loaded pill flow remain physical tests. No full main-tray print is needed for this retention trial.
