# P7 — pouring-tip catch and open rail cradle

**Only the pouring tip is raised. The side walls have their ordinary P5 contour and no proud rims.** A broad 1.2 mm rise at the very end of the spout seats in a shallow recess beneath the tray. The adjacent 20 mm wide, 4 mm long solid catch blocks a straight pull when the drawer is shut. It uses the full printed tip, without bending a thin latch arm.

![Actual section through the closed tip catch](renders/tip_catch_closed.png)

The drawer now rests on two solid rails. The underside between them is open, giving a **28 mm wide access opening** for supports. The rails stop at X=42 mm; the wider space behind them allows the pouring tip to dip during release. P6's widened side rims and closed-bottom bay are removed.

## Operation

1. Open the lid. The closed lid obstructs the release movement.
2. Lift the drawer front about **3 mm** (approximately 4°). The tip dips below the catch; no printed part needs to flex.
3. Maintain that angle while withdrawing the first **7.5 mm**, then lower the front and slide normally. The catch clears before the drawer is level again.
4. Pull out roughly 35 mm to catch overflow, or remove it completely for pouring. There is no separate stop at the open working position; support the drawer as it leaves the rails.
5. Reinstall by reversing the motion: insert with the front slightly raised, slide fully home, then lower the front so the pouring-tip lip seats behind the catch. The outer wall should be flush.

![Tip below the catch during release](renders/tip_catch_released.png)

![Full release section](renders/drawer_release_section.png)

The catch geometrically blocks straight withdrawal; the closed lid also blocks the release tilt. This is **not a tested holding-force or orientation rating**. Gentle taps, tilting, accidental lifting, wear and printed tolerances must be tried on the small fit print. With the lid open, coordinated lifting and pulling intentionally releases the drawer.

The bowl keeps its smooth rear cove, rounded ordinary rims and tapered nose. The raised tip is part of the bowl floor and spans the nose, rather than projecting beyond the sides. Its modest upturn must also be checked for pill hang-ups when pouring.

## Printability and support access

![Actual open underside and rail structure](renders/open_cradle_underside.png)

**The roof still needs support; this version does not rely on a 40 mm unsupported bridge.** The supplied profile uses organic supports through the open underside, with bases on the build plate for the case. The catch and exit lip are accessible from below. Remove the drawer before clearing the supports; the center opening and wider rear opening admit pliers/snips. Actual removal effort and finish remain untested.

The installed PrusaSlicer 2.9.6 emits an internal noncritical placeable-area cache message with organic supports. Its [release source](https://github.com/prusa3d/PrusaSlicer/blob/version_2.9.6/src/libslic3r/Support/TreeModelVolumes.cpp) falls back to calculating the geometry. The [recorded source review](validation/prusaslicer-organic-diagnostic.json) and slicing report retain and count those diagnostics. Other warnings/errors, toolpath conflicts, missing support coverage and out-of-bed paths fail the audit.

![Actual sliced case support paths: black case contours, blue supports](validation/01_body_BLACK_PLA_support_paths.png)

The drawer prints **flat on its floor**, so the raised pouring tip grows upward with solid material below it. Organic supports hold the top of the clearance slot in its outer wall. The drawer object has a 3MF override allowing supports to start on the slot floor; keep this override when reslicing. That slot is only 6.1 mm deep and is accessible from both the wall face and bowl side. The supplied bed positions reserve space for the tree branches; preserve those positions when reslicing.

Prusa documents [organic supports, support enforcers and build-plate support generation](https://help.prusa3d.com/article/support-material_1698). Their general guidance does not establish this prototype's physical printability. The audit checks the actual sliced paths, bed bounds, roots in the open cradle, and support coverage beneath the roof, catch and exit lip.

**Every profile has zero brim, zero skirt, zero raft and zero expanded support-base adhesion border.** No G-code is uploaded or printed by the scripts.

## Files

Start with the [two-part fit plate](fit-prints/01_tip_catch_and_rail_cradle_BLACK_PLA.3mf): just the actual case section and complete drawer. Use the [organic-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini). Remove the supports, deburr only loose material, then check seating, gentle taps, release, reinsertion, loaded handling and actual pouring before a full reprint.

| Production plate | Material and orientation | Profile |
| --- | --- | --- |
| [Body 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Black PLA, base down | [Organic supports](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) |
| [Seven scoops + drawer 3MF](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl) | Black PLA, all floors down | [Organic supports](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) |
| [Lid 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Clear SUNLU PLA, exterior down | [Clear profile](print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini) |

3MFs contain part positions and support enforcers; load the corresponding profile separately. STL files cannot include support instructions. If using STLs, allow supports from the model for the drawer slot, while keeping the case supports on the build plate. The daily scoops and lid need no support. The optional [clear hinge samples](fit-prints/02_hinge_CLEAR_PLA.3mf) are unchanged. Use a single 1.75 mm filament offcut for the 228 mm piano hinge; default bore 2.3 mm, finished axle span about 229.2 mm, starting cut about 235 mm. Support the open lid; no lid-open stop is included.

The daily scoops, lid, hinge samples and case envelope remain unchanged from P5/P6. The P7 body and overflow drawer are a matched pair. The case is 244 × 200.5 × 42.5 mm including its hinge; the closed lid extends the plan to about 244 × 206.5 mm. All plates target a Prusa MK3S+ 250 × 210 × 210 mm bed. The [clear PLA notes](../redesign/reference/transparent-pla-printing-notes.md) still apply; rendered transparency does not predict printed clarity.

## Editable source and checks

Edit [config.json](config.json), then regenerate with [design.py](design.py) and [organizer.scad](organizer.scad). Main parameters are `tip_rise`, `tip_start_x`, `tip_crest_start_x`, `catch_step_x`, `catch_bottom_z`, `catch_recess_z`, `rail_inner_y`, `rail_end_x`, `release_angle` and `release_travel`. The default seven-day configuration is qualified; other dimensions need renewed checks.

```sh
cd redesign-p7
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_revision.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Wait for exports to finish before preparing plates or checking them. Invalid closed-solid exports trigger a CGAL retry; no mesh repair hides failures. macOS native rendering needs the graphics session. The scripts never start a printer and discard slicing-audit G-code.

- [Geometry/motion report](validation/revision.json): unchanged ordinary wall width, raised tip, straight-pull blockage only at the tip, continuous release/first withdrawal/lowering/removal, open support access, full lid swing, seven scoop paths and plate bounds.
- [Enclosure report](validation/enclosure.json): exterior bands, flush outer wall, rear clearance, and named open cradle/release-slot areas below the fixed sorting floor. The assembly is not airtight.
- [Actual slicing report](validation/slicer.json): profiles/model hashes, zero adhesion borders, organic support paths, bed bounds, sampled coverage and support previews. Coverage samples measure the sliced support placement; they do not measure printed sag or release force.
- [Manifest](manifest.json), [plate layouts](layouts.json), [actual CAD render index](renders/manifest.json) and [final evidence index](validation/evidence.json): source, mesh, layout, report and image hashes. P3, P4, P5 and P6 are preserved.

P7 is unprinted. Printed retention, support removal, dimensional fit, loaded stability and supplement transfer are not yet established.
