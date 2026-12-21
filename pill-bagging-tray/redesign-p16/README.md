# P16 — matching tray and removable-part surfaces

**Appearance superseded by [P17](../redesign-p17/README.md):** the user disliked the broad duplicate rounded surrounds. P17 preserves the moving scoop geometry and mating heights, with flat divider tops and a narrow edge blend.

November 2: the user accepts the retention for now and wants the overflow closure flush with the case. They also confirmed that both the entry ramps and fixed side dividers should follow the existing daily scoop contours. This revision changes the fixed body. It preserves the P14 daily scoop and P15 overflow moving meshes, including their bowl shapes and retention features.

This is a full-size CAD review. No G-code, upload or print is part of this revision.

## Surface changes

The fixed daily dividers follow the scoop's rim edge, rounded crown and rear taper. They fill the former open spaces alongside the tapered nose while retaining a 0.3 mm gap measured across the bay. Their tops drop with the scoop instead of ending in the previous tall ledge. Their lower portions remain solid extensions of the existing base and webs. At the rounded plan corner the shortest diagonal gap is smaller than the across-bay dimension; the withdrawal check records a conservative clearance bound.

Each entry ramp begins at the actual scoop nose cross-section and rises smoothly to the sorting deck. The shallow sorting basin and its raised threshold remain. The existing scoop nose's small roundover remains, so the joint still has a narrow rounded valley and clearance seam; it is not a perfectly uninterrupted molded surface.

The fixed surfaces use the section stations of the actual exported scoop mesh. Near the rounded plan corner, the exported scoop differs from an ideal circle by up to about 0.04 mm. Following the actual mesh avoids another mismatch between the existing scoop and its surround. The front grips retain their swept withdrawal clearance, since the wider part of a scoop must pass through that opening.

The full overflow face already shares the case's outside plane, lid rebate and 35 mm wall top. Its interior cove matches the neighboring case wall. The compact P15 retention sample cropped the moving part at 12 mm above its 3.4 mm seat, but the fixed receiver at 19 mm, leaving the fixed sample **3.6 mm taller**. The new review shows the full-height closure and surround together. The overflow keeps its 0.25 mm lateral seam and existing lower sliding clearance.

## Files and inspection

- `config.json` and `build.py`: editable dimensions and fixed-surface construction.
- `exports/body_PLA_REVIEW.stl`: revised complete body, in assembly orientation.
- `exports/daily_scoop_PETG_REVIEW.stl`: unchanged representative P14 daily scoop, local drawer coordinates. It retains the source's day-4 marking; seven labeled production scoops have not been generated here.
- `exports/overflow_drawer_PETG_REVIEW.stl`: unchanged full P15 overflow, local drawer coordinates.
- `exports/*seated_REVIEW.stl`: original imposed spring-contact inspection poses for assembly checks.
- `exports/*surround*REVIEW.stl` and `daily_entry_scoop_REVIEW.stl`: full-height sections for inspecting interfaces. These are visual review sections, not arranged print plates.
- `renders/assembly.png`, `entry.png`, `entry_reverse.png`, `overflow.png`, `removable.png`: actual-mesh views from several angles.
- `validation/geometry.json`: measured mesh checks and explicit scope.

Regenerate from the organizer folder using `.venv/bin/python redesign-p16/build.py`, followed by `check_geometry.py` and `render.py` in the same directory. The build uses the preserved P8 surface/config source, P14 daily mesh and P15 body/overflow mesh. `manifest.json` records the input and output hashes.

## Checks

The checker validates closed connected solids; identical moving-part hashes; unchanged body bounds and lower retention geometry; all seven seated scoops and the overflow clear of the body and lid; actual height matching at the entries and side rims; full-height overflow outside/inside seam profiles; and complete rigid withdrawal past the newly added fixed material. The old tray is a negative control for the former large height mismatches.

Withdrawal certification applies to the added surface material. The original spring interfaces are preserved and remain governed by the earlier retention checks and physical results. The checks do not predict pill flow, printed finish or pull force. Full production slicing still needs its normal bed, material and support review. Body material remains PLA; integral spring parts remain PETG. Preserve the user's no-brim preference.
