# P15 — two-sided overflow retention and a tighter receiver

November 2 printed feedback: the P14 daily tray feels better; the overflow remains wobbly, primarily front to back (subsequently confirmed by the user). This revision changes **only the overflow**. It adds two opposed integral PETG springs and a matching PLA receiver with tighter guiding clearances. The P14 daily moving parts and all seven daily receiver interfaces are preserved.

The current job is **one short PETG overflow sample**. Its new PLA receiver is a separate later print, after the user returns from work and loads PLA. Both projects are prepared, but the PLA job must remain deferred. Physical fit, pull force and relaxation remain untested.

**Print status:** the PETG-only sample was uploaded and started November 2, with the user-confirmed clear bed. OctoPrint reported Printing with 240°C nozzle / 85°C bed heating targets. See `../print-jobs/2026-11-02/p15-preflight.json` and its screenshot. The PLA receiver has not been uploaded or started.

## Geometry

- Two mirrored springs, each with the P14 rounded root and 2 mm root thickness, tapering to 1.5 mm at the tip; six mm outer face height.
- Running clearance along the bowl: **0.2 mm each side**, reduced from 0.4 mm. The catch projection is 1.4 mm, preserving 1.2 mm nominal engagement after running clearance, while retaining approximately the same maximum modeled sliding bend as P14.
- Leading flank starts at local U=24.4 before the existing -4 mm overflow offset. Both springs are lightly bent when seated, biasing toward the closed stop and opposing lateral displacement.
- Broad seating shoulders have a 0.55 mm projection, 6.5 mm vertical height, rounded plan corners and a 0.2 mm top chamfer. The model permits about **0.20 mm total vertical travel** and **0.20 mm total lateral travel at the front shoulders**, measured midway through that vertical range.
- The wider front closure retains its existing envelope. The receiver's new lining transitions smoothly from the original entrance width to the tighter bowl clearance over U=12–16 mm. The lining is backed by at least a one mm overlap into the existing wall.
- Both receiver catches use blind, 45-degree-roofed pockets with **4.7 mm of backing** and **4.2 mm of header material** in the compact sample.
- The second spring would otherwise leave only about 2.11 mm of separation toward the pill cavity. A smooth, inward-only reinforcement of up to 0.6 mm keeps the original outside fit and bottom contour. Measured separation is **3.47 mm and 2.59 mm** on the two sides. The far pouring tip after U=41 is preserved. This reinforcement adds about 160 mm³ to the full source bowl.

The old receiver has only one overflow catch pocket. Use the new P15 receiver to evaluate the opposed springs and tighter fit. The short sample is a crop of the corresponding full moving part; the receiver is a crop of the corresponding full body.

## Separate material jobs

| Job | Material | Estimate | Contents |
|---|---|---|---|
| `01_P15_OVERFLOW_TWO_SPRINGS_ONLY_PETG_NO_BRIM` | PETG | **49 min 41 s, 9.81 g** | One overflow moving sample |
| `02_P15_OVERFLOW_RECEIVER_ONLY_PLA_FOR_LATER_NO_BRIM` | PLA, later | **53 min 23 s, 10.01 g** | One matching receiver |

Model-only arranged plates are in `fit-prints/`. Complete projects with `_MK3S` suffix and their G-code are in `slice-review/`. Material is explicit in every print filename. Brim, skirt, raft, supports and wipe tower are disabled in both jobs.

PETG: installed official Generic PETG settings, 240°C nozzle, 85°C first-layer bed / 90°C later. PLA: installed official Generic PLA settings, 215°C first-layer nozzle / 210°C later, 60°C bed. Both use the known MK3S printer profile, 0.4 mm nozzle, 0.20 mm layers, four perimeters and 15% gyroid. Normal MK3S front-apron purge lines are retained.

`exports/overflow_bilateral_slider_PETG.stl` is the standalone PETG trial part. `exports/overflow_receiver_PLA_FOR_LATER.stl` retains assembly coordinates; use the arranged plate for printing it. All files containing `INSPECTION` and the full `body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl` are review geometry, not current production print releases.

## Checks and limits

`validation/geometry.json` checks source/export integrity, closed connected solids, unchanged daily receiver geometry and seven daily closed poses, unchanged body bounds, preserved pouring tip, inner pill-wall separation on both sides, mirrored spring geometry, thick receiver frames, closed fit against the complete body and lid, lateral and vertical clearances, opposed seated spring contact, increasing required spring bending on outward motion, free spring travel and a continuous prescribed withdrawal route. Both trial orientations contain no downward faces steeper than 45 degrees above the first layer.

Centered seated bend is about 0.324 mm per spring; prescribed sliding bend is about 1.409 mm. Both springs remain engaged at the tested nominal lateral extremes. The motion route uses an imposed bend and an intermediate height within the available vertical clearance. These checks do not simulate contact force, roughness, PETG creep, fatigue or the printer's actual tolerances.

`validation/slicer_petg.json` and `validation/slicer_pla.json` check the actual G-code material, object count and names, temperatures, bed bounds, flow, no brim/supports, and embedded project settings by slicing without an external profile. Multi-angle inspection renders are in `renders/`.

Regenerate with the project Python environment: `build.py`, `check_geometry.py`, `prepare.py`, `slice_petg.py`, `slice_pla.py`, then `render.py`. Earlier revisions remain unchanged.

## Physical trial after both prints

Check that the sample seats fully, both catches engage, and the remaining front/back and sideways/upward movement are acceptable. Compare it to P14 in the appropriate matching receivers. Confirm deliberate withdrawal, return of both springs, and fit after repeated use and after sitting closed. Stop if it binds rather than forcing it. Adopt the interface in a full drawer/body only after this compact trial.
