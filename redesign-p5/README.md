# P5 — integrated overflow drawer and piano hinge

The left overflow bowl and case wall are **one removable print**. Pull the drawer out to open the wall and catch extras, then lift and remove the whole drawer to pour. Its rounded bowl, curved rear transition and tapered pouring nose use the same surface construction as the daily scoops. The rear hinge now alternates body/lid segments across nearly the full case width on one filament axle.

P4 and the printed P3 reference are preserved separately. P5 is an **unprinted prototype**; digital clearance and slicing checks do not establish real printed fit or pill flow.

![Actual P5 assembly with overflow drawer open](renders/assembly_open.png)

## Drawer and pouring workflow

![Actual removable drawer](renders/overflow_drawer_removed.png)

The drawer has a **6 mm radius** floor-to-back-wall curve, smooth transverse bowl contours, tangent rounded rims, a chamfered lower edge and a short rounded pouring lip. Its open nose tapers to **65% of the bowl width**. The tall flat end is the case wall, retained as part of the drawer rather than a separate lift-out gate.

1. Open the lid. Its side overlap holds the drawer closed during storage.
2. Pinch the raised top of the left wall and pull it outward **39 mm** to the drawer's stops. Solid runners locate the drawer; short broad shoulders stop level withdrawal. There are no flexible latch arms, pins, screws or glue.
3. Sweep extras down the fixed, gently sloped spillway. Its rounded lip reaches the exterior face through a clearance slot in the wall, so pills leave the case above the exposed bowl.
4. Lift the drawer about **1.3 mm** at its stops and continue pulling it out. Keep it approximately level while loaded. Point its tapered inner nose into the jar or bag and tilt to pour.
5. To reinstall, reverse the lift-and-slide motion, lower the runners into their tracks and push the wall flush. Empty overflow before storage rather than trapping a heap under the deck.

![Cross-section with drawer open](renders/drawer_section_open.png)

The body has a solid **3 mm floor beneath the drawer bay**. The bowl's floor and sidewalls are nominally **2.4 mm**. The wall's slot has broad side pillars, and the runners grow directly from the bowl walls. Actual fit, loaded removal, wear and transfer behavior still need a physical trial. Small runner-entry ports serve the separate under-deck bay; this is not an airtight enclosure.

## Nearly continuous hinge

![Alternating full-width hinge segments](renders/piano_hinge.png)

The hinge spans **228 mm** across the 244 mm case: **eight fixed segments and seven lid segments**, each about **14.64 mm** long, separated by **0.6 mm** running gaps. Barrel diameter is **11 mm** and the lid roots retain their 2.5 mm blend. The filament has continuous support along about 219.6 mm of that span.

Use **one 1.75 mm filament offcut**, not the illustrated axle STL. The finished distance between the inside faces of the retained ends is **229.2 mm**; start with about **235 mm** raw filament to allow forming the ends. Keep axial play when forming the ends, and test the technique on the coupons first. Default bore size is **2.3 mm**. The four sample pairs run left to right at **2.1, 2.2, 2.3 and 2.4 mm**. Match each black fixed sample to the corresponding clear moving sample.

The lid swing remains checked from 0–110°. The open pose is for inspection; no lid-open support or stop is included. Support the lid during use. The near-continuous hinge is a geometry change, not a tested strength rating.

## Printing — zero brim

**Use the arranged 3MF files in PrusaSlicer. Every profile has brim, skirt and raft set to zero.** The targeted-support profile also disables expanded first-layer support borders. The 3MF files preserve separate parts, bed positions and Prusa support-enforcer metadata; printer and material profiles are supplied separately below.

| Production plate | Material and orientation | Profile | Slicer estimate |
| --- | --- | --- | --- |
| [01 Body — 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Black PLA, base down | [Bay-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) | 31 h 25 min / 392 g |
| [02 Seven scoops + drawer — 3MF](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl) | Black PLA; scoops flat down, drawer **standing on its wall face** | [Targeted-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) | 11 h 1 min / 128 g |
| [03 Lid — 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Clear SUNLU PLA, exterior face down | [Clear PLA](print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini) | 11 h 45 min / 123 g |

The drawer's print orientation matters: its wall face rests on the plate, placing the floor-clearance slot on the bed. Broad chamfered runner lead-ins support their growth. A small removable support holds its raised wall rebate during the first few millimeters. Keep the supplied orientation and its support enforcer when reslicing. All seven scoops and the drawer share one bed; the scoops themselves need no supports.

**The body uses removable supports only inside the drawer bay, including beneath the fixed exit lip.** Its 32 mm ceiling span was flagged in a support-free slicing trial. The supplied 3MF includes enforcer volumes, and the targeted-support profile disables automatic supports elsewhere. Enforcers are slicer instructions, not printable parts. Keep them attached to their objects when opening the file, and load the corresponding profile. Remove the body supports through the drawer opening and the drawer's small rebate support before assembly. The [Prusa bridging guide](https://help.prusa3d.com/article/poor-bridging_1802) discusses shorter spans, cooling and targeted support for bridges.

If using STLs instead of the 3MF files, add support enforcers manually in the body bay and under the standing drawer's raised rebate; STLs cannot carry those instructions. Combined STL plates should be split into objects while preserving their positions. No machine-ready G-code is supplied or uploaded by the build/audit scripts.

The optional [black fit plate](fit-prints/01_drawer_and_hinge_BLACK_PLA.3mf) contains the overflow bay sample, the complete drawer, one P4 daily scoop and four fixed hinge samples. Use the bay-support profile. The [clear fit plate](fit-prints/02_hinge_CLEAR_PLA.3mf) contains four matching moving hinge samples, with the exterior faces down. For a smaller first trial, keep just the overflow sample and drawer on the black plate; retain the sample's support enforcer. The clear hinge pairs can be tried separately.

Black profiles use the established MK3S+ 0.4 mm nozzle / 0.2 mm PLA setup. The clear profile retains the earlier SUNLU settings: 0.3 mm layers, a 1.2 mm viewing panel, aligned solid paths, slow viewing-panel speeds, reduced cooling and no brim. See the existing [transparent PLA notes](../redesign/reference/transparent-pla-printing-notes.md). CAD transparency is illustrative and does not predict printed clarity.

## Envelope and compatibility

The body remains **244 × 200.5 mm** in plan, including the rear hinge, and grows **3 mm taller than P4** to **42.5 mm**. The closed body/lid envelope is approximately **244 × 206.5 × 42.55 mm**, excluding the opened drawer. All arranged plates fit the MK3S+ 250 × 210 × 210 mm volume. The lid plate reaches Y=208.5 mm, so retain its position and zero adhesion borders.

The seven daily scoop meshes are identical to **P4**, including their **88 mm length and 13 mm nominal depth**. Their seating level is 3 mm higher in the new body. The earlier physically printed P3 scoops were shorter; do not assume those interchange with this design. Use the matched P5 body and lid together.

The sorting deck keeps its **1.6 mm recess**, smooth 7 mm uphill threshold and **6 mm side/rear coves**. The revised rear lid/backing geometry retains its 1.4 mm nominal roof gap and 0.6 mm side/hinge running gaps. The ordinary running seams are not an air seal.

## Parameters and editable source

Edit [config.json](config.json), then regenerate using [design.py](design.py) and [organizer.scad](organizer.scad). The scoop/guide masters are generated analytically in [surfaces.py](surfaces.py); the drawer reuses the transverse bowl/rim construction with a circular rear cove. Raw STL imports are reproducible outputs, not manually sculpted master parts.

Key overflow parameters are `drawer_length`, `drawer_width`, `drawer_depth`, `rear_cove_r`, `drawer_mouth_ratio`, `drawer_nose_rise`, `open_travel`, `release_lift`, and the rail/stop clearances. `hinge.max_segments`, `target_segment_l`, `gap`, `edge_margin` and `bore_d` control the piano hinge. `days` remains parametric; the generator rejects a module too narrow for its drawer bay. Arranged plates and detailed qualification target the seven-day defaults only.

From the repository root, with Python dependencies installed in `.venv` and OpenSCAD on PATH:

```sh
cd redesign-p5
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_revision.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Finish generation before preparing layouts or validating them. A CGAL fallback is used when an OpenSCAD Manifold binary-STL export fails closed-solid validation; no mesh repair masks the failure. Native PNG rendering on macOS needs the graphics session. Slicing uses the standard macOS PrusaSlicer installation. The audit discards generated G-code and does not print.

## Verification and first physical trial

- [Geometry/motion report](validation/revision.json): preserved P3/P4 files, connected closed solids, unchanged P4 daily scoops, enclosed bay sections, rounded bowl/spout, continuous drawer opening/lift/removal, stop contact, lid capture, barrel sections, straight axle, moving hinge coupons, all seven scoop paths, full lid swing and plate bounds.
- [Enclosure report](validation/enclosure.json): separate exterior-face occupancy samples, named under-deck runner ports and running seams, outer wall alignment, rear roof gap and a deliberately missing lid that must fail front coverage.
- [Slicing report](validation/slicer.json): actual input/profile hashes, warnings, time/material estimates, zero brim/skirts/raft, and measured support toolpaths confined to the drawer bay and the standing drawer's raised rebate. The scoops, hinge samples and lid use no supports.
- [Manifest](manifest.json), [layouts](layouts.json), [native render index](renders/manifest.json) and [final evidence index](validation/evidence.json): source/export/report hashes, component counts and provenance.

Before a full reprint, test the bay sample and drawer with real PLA, remove its supports, then check sliding, stop engagement, loaded lift/removal, spillway drop and pouring into the actual jar/bag. Test the chosen hinge pair with actual filament before forming retained ends. Printed friction, warping, bridge/support finish, optical clarity, fatigue and real loaded pill flow remain unverified.
