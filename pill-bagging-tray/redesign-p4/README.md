# Scoop organizer P4 — printed-prototype feedback

P4 addresses the seven issues found while using the printed P3 organizer. The original printed design and its print jobs remain in `../redesign/` and `../print-jobs/`; [the baseline hashes](printed-p3-baseline.json) protect those reference files. This is a new, unprinted matched body/lid/scoop set.

![Actual P4 exported assembly](renders/assembly_open.png)

The third scoop is partly withdrawn and the sixth is completely removed. All views use the exported CAD meshes. Blue transparency illustrates the lid only; it does not predict clear PLA's appearance. The lid's 110° pose illustrates movement clearance, with no open-position stop or support added in this revision.

## Changes from the printed prototype

| Physical feedback | P4 change |
| --- | --- |
| Lid catches on the rear wall | Move the hinge axis 6 mm farther back, set the raised rear backing 5 mm inward from the body edge, and increase its roof clearance from 0.4 to **1.4 mm**. Side/lap running gaps are **0.6 mm**; the full swing is checked independently. |
| Pills roll into the scoops | Recess the fixed working floor **1.6 mm**, with a smooth **7 mm** uphill transition to the dispensing edge. The deck is integral with the body. |
| Scoops too short and shallow | Increase overall length from **68 to 88 mm** and nominal depth from **8 to 13 mm**, preserving the width and tapered pouring end. |
| Sharp inside floor/wall corners | Add **6 mm radius** side and rear coves, including rounded rear corners. The removable overflow cap shares the same surface. |
| Wide lid difficult to lift | Add rounded external finger/fingernail recesses on **both sides** beneath the lid edge. The center grip remains. |
| Hinge feels weak | Use **three hinge groups**, **11 mm diameter** barrels, 12 mm fixed / 16 mm moving barrel lengths, a 2.5 mm lid-root blend, and **one continuous 1.75 mm filament axle**. |
| Need an overflow outlet | Add a **left-hand lift-out wall section**, 40 mm wide along the wall, and a separate docked catch tray. Two short broad dovetails locate the cap without flexible arms or fasteners. |

![P3 scoop at left; P4 scoop at right](renders/scoop_size_comparison.png)

The scoops retain their continuous curved interiors, rounded rims, modestly tapered noses, chamfered lower edges and dry numbered grips. The holding-region mesh measurement is about **10.9 mL**, versus 3.56 mL in P3. That comparison excludes the grip and final 22 mm pouring transition, and fills only to the nominal rim minus 0.8 mm. It is a defined comparative metric, not a measurement of how the actual pills will settle. The user's seven-pill loadout still needs a loaded withdrawal and bag-transfer trial.

![Section through the scoop, loading slope, recessed working floor and rear cove](renders/recess_section.png)

## Overflow operation

![Left overflow opening with cap raised](renders/overflow_exploded.png)

1. Open the lid and seat the catch tray beside the left rear wall. Its two broad, short keys enter exterior locating pockets while the tray rests on the table.
2. Lift the wall cap vertically by its upper edge. Its base and curved inner wall lift together, exposing the entire outlet below the working-floor level.
3. Sweep extras sideways through the opening. The catch-tray entrance is 0.4 mm below the outlet floor, so there is no uphill edge there.
4. Slide the cap back down and remove the catch tray for emptying. The closed lid prevents full cap removal; the cap is not a snap latch and can have some vertical play.

The cap has 0.2 mm nominal fit clearance. Its interior contour matches the adjoining wall, with a small assembly seam. The catch tray's keys locate it but do **not** positively latch it to the case. Keep both pieces supported on a level surface while sweeping. Cap fit, docking friction and actual spill behavior need physical testing. No glue or separate fasteners are required by the design.

## Print files — no brim

**Brim, skirt, raft and supports are disabled in the recorded slicing audit.** Use the model-only 3MF files to preserve separate objects, orientations and bed positions. These files do not embed printer/material settings; explicitly select the correct profile and keep brim at **0 mm** when reslicing. STL equivalents are provided beside each 3MF. If using a combined STL, split it into objects while preserving their positions.

| Production bed | Material / orientation | Slicer estimate |
| --- | --- | --- |
| [01 Body — 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Black PLA, base down | 26 h 54 min, 340 g |
| [02 Seven scoops + overflow cap + catch tray — 3MF](production-preview/02_seven_scoops_and_overflow_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_and_overflow_BLACK_PLA.stl) | Black PLA, flat bases down; all nine parts share one bed | 11 h 11 min, 134 g |
| [03 Lid — 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Clear SUNLU PLA, exterior face down | 10 h 51 min, 114 g |

All three layouts fit the MK3S+ **250 × 210 mm** bed. The lid reaches Y=208.5 mm in its arranged position, so do not auto-arrange it or add adhesion borders. The body remains 244 mm wide; its depth increases to accommodate the longer scoops and rearward hinge.

The optional [black fit plate](fit-prints/01_dock_hinge_overflow_BLACK_PLA.3mf) contains a three-day dock section, three complete scoops, four fixed hinge samples, and all overflow fit parts (about 18 h 9 min, 216 g). The matching [clear hinge sample plate](fit-prints/02_hinge_samples_CLEAR_PLA.3mf) takes about 1 h 30 min / 15 g. The black plate is a comprehensive trial, not a tiny coupon print. For a smaller initial check, select only its hinge samples, overflow body sample and cap in PrusaSlicer before slicing.

Hinge sample pairs run left to right with **2.1 / 2.2 / 2.3 / 2.4 mm** bores. Match black and clear samples of the same size. Full-size defaults use **2.3 mm**. Fit them with the actual filament before making another full set. The bore combines a circular core with 45° roofs for the body's upright and lid's inverted print orientations.

Black-part audit settings reuse the previous no-brim MK3S+ profile: 0.4 mm nozzle, 0.2 mm layers, three perimeters, five top/bottom layers and 20% gyroid. The clear-lid audit reuses the saved SUNLU PLA profile: 0.3 mm layers, 1.2 mm viewing panel, 100% aligned rectilinear paths, 0.5 mm line widths, slow 15–20 mm/s viewing-panel speeds, 210/60 °C and reduced cooling. See the existing [transparent PLA notes](../redesign/reference/transparent-pla-printing-notes.md) for the earlier research and tuning caveats. Optical results depend on the filament and printer; the render is not a clarity test.

Estimates come from PrusaSlicer 2.9.6 with the existing printer profiles. The audit discarded its generated G-code and did not upload or start a job.

## Assembly and physical checks

1. Check the cap and hinge coupons first. The long axle should slide through without forcing the barrels apart. Choose a bore that rotates freely using the actual filament; update the configuration and rebuild if a different size is needed.
2. Seat all seven scoops with numbered grips at the front and tapered noses facing the fixed loading slopes. The fixed body has no loose sorting platform or divider inserts.
3. Fit the overflow cap from above. It should descend completely, with its floor curve and upper wall flush with the neighboring surfaces.
4. Align the closed lid's three moving barrels with the body's six fixed barrels. Feed a straight **1.75 mm filament** offcut across all three groups. Start at about **235 mm** raw length; the target finished distance **between the inner faces of the retained ends is 229.2 mm**. Leave axial play rather than clamping the knuckles between the heads.
5. The proposed axle retention is formed filament heads at both ends. Test the head-forming method on offcuts and hinge samples before applying it to the organizer; do not distort the printed bearings. [axles.stl](exports/axles.stl) is an assembly illustration, **not a part to print**.
6. Check the entire opening/closing motion, especially the raised rear wall, and verify both side grips can lift the lid. The lid needs support while open because no stop is provided.
7. Load each real day's assortment, sweep over the shallow threshold into one scoop, withdraw it approximately level, then insert only the short nose into the actual bag and tip to transfer. Test the larger scoop before printing seven if capacity is still uncertain.
8. Exercise the left overflow outlet with a small load, keeping the catch tray firmly against the side. Inspect the cap seams and re-seat it before closing the lid.

The lid covers the front scoop openings and overlaps the side ledges and raised rear backing. This is enclosed storage with ordinary running seams, not an airtight seal. Storage suitability for each supplement remains subject to its own packaging instructions.

## Dimensions and parameters

Edit [config.json](config.json), then regenerate. Dimensions are millimeters.

| Parameter | P4 default |
| --- | --- |
| `days`, `day_pitch` | 7, 33.5 |
| Body envelope including hinges | 244 × 200.5 × 39.5 |
| Closed body/lid envelope, excluding overflow tray | About 244 × 206.5 × 39.55 |
| `depth`, `deck_z`, `wall_top` | 188, 22, 32 |
| `working_basin.recess`, `cove_r` | 1.6, 6 |
| `scoop.width`, `length`, `depth` | 29.6, 88, 13 |
| `scoop.floor_t`, `wall_t`, `running_clearance` | 2.4, 2.4, 0.3 per side |
| `guide.end_y`, `handoff_downstep` | 114, 0.2 |
| `lid.panel_t`, `seat_clearance` | 1.2, 0.6 |
| `enclosure.body_side_t`, `roof_clearance` | 6.1, 1.4 |
| `hinge.outer_r`, `bore_d`, `group_count` | 5.5, 2.3, 3 |
| `hinge.body_knuckle_l`, `lid_knuckle_l`, `gap` | 12, 16, 0.6 |
| `hinge.axis_y_offset`, `axis_z` | 7, 34 |
| `overflow.side`, `opening_length`, `fit_clearance` | left, 40, 0.2 |
| Catch-tray body, excluding locating keys | 44 × 48 × 25 |

The body/lid are a matched P4 pair. Do not assume the printed P3 lid, body or scoops interchange with these deeper parts. Detailed fit/layout checks qualify the seven-day default only. The source retains a 1–7 count parameter, but rejects configurations whose enlarged hinge groups overlap or leave thin webs (including the default-width three/four-day variants). Other counts are **not qualified in P4**; retain the seven-day defaults for this prototype. Use repeated seven-day modules for larger batches.

## Source, regeneration and evidence

Editable source is [organizer.scad](organizer.scad), [config.json](config.json), [design.py](design.py) and [surfaces.py](surfaces.py). Python generates the analytic scoop/loading-slope meshes and parameter file; OpenSCAD creates the body, lid, hinge and overflow parts. The supplied SCAD opens with its bundled imports. Generated raw STL surfaces are outputs of code, rather than manually edited masters.

From the repository root, with Python dependencies installed in `.venv` and OpenSCAD on PATH:

```sh
cd redesign-p4
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_revision.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Run generation to completion before preparing layouts or validating them. OpenSCAD's CGAL fallback is used when a Manifold binary-STL export fails closed-solid validation; no mesh repair masks the failure. Rendering on macOS needs access to the graphics session. Slicing uses the existing macOS PrusaSlicer installation and saved profiles under `../print-jobs/`.

- [Revision measurements and motion checks](validation/revision.json): preserved P3 hashes; closed connected solids; measured scoop changes; identical pill-contact geometry for all labels; recessed floor and coves; side grips; continuous scoop withdrawal and lid swing; hinge sections/straight axle; overflow insertion/removal paths; plate bounds and spacing.
- [Enclosure checks](validation/enclosure.json): sampled exterior occupancy with separate exterior bands; bounded front-corner lap seams; measured rear roof gap; overflow-cap contour matching; an intentionally missing lid must fail the front-coverage check.
- [Slicer audit](validation/slicer.json): actual five-plate slicing, exact input/profile hashes, warnings, time/material estimates, zero brim/supports. No printing is performed by the audit.
- [Export manifest](manifest.json), [layouts](layouts.json) and [render manifest](renders/manifest.json): dimensions, component counts, source/mesh hashes, exact bed positions and native CAD views.
- [Final evidence index](validation/evidence.json): verifies all report, source, mesh, profile and render hashes, preserved P3 files and local README links.

The full-assembly lid swing is checked continuously from 0–110° using adaptive distance bounds, rather than only a few poses. An additional **0.8 mm** combined tolerance allowance is checked over the raised rear backing **between the side walls**. This extra allowance does not apply to the 0.6 mm hinge/side running gaps; those are included in the nominal full-assembly check.

Digital checks do not establish printed forces, fatigue strength, warping, optical clarity, long-term storage performance, actual loaded pill flow or real bag fit. A physical P4 fit test is still required. The assumed bag opening for the final 10 mm of the nose remains 32 × 12 mm, pending actual bag measurement.
