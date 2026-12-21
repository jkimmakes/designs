# P6 — rounded overflow rim nested beneath the tray

The small side runners and stop dogs from P5 are removed. The overflow drawer now has a **continuous rounded rim**, proud by **1.2 mm on each side**, that fits beneath broad, solid shelves in the underside of the tray. The rim is part of the bowl surface, thickening its nominal 2.4 mm wall to 3.6 mm across the rounded edge; it has a 45° underside blend and smoothly tapered ends. It requires no bending to install or remove.

This is an **unprinted prototype**. P3, P4 and P5 are preserved; only the P5 body, overflow drawer and matching bay sample change. The seven daily scoops, lid, full-width filament hinge and overall envelope remain unchanged from P5.

![Actual P6 overflow drawer, removed](renders/overflow_drawer_removed.png)

## How the joint works

The case has **5.2 mm wide solid shelves** beside its under-deck bay. They overlap the rounded rim, limiting upward movement while the floor below supports the drawer. The shelves are substantial portions of the tray, rather than projecting latch fingers. Their underside is Z=13.5 mm; the central bay ceiling remains Z=18.3 mm. Running clearance is intentional so the printed surfaces can slide.

![Closed transverse section: rounded rim beneath solid tray shelves](renders/nesting_lip_section.png)

![Extended transverse section through the same interface](renders/nesting_lip_extended_section.png)

The rim stays broad farther toward the pouring end, then blends down continuously into the narrow nose. The final 10 mm has no extra outward lip, preserving insertion into a small bag. The bowl keeps its 6 mm rear cove, smooth transverse contour, 2.4 mm floor and tapered rounded pouring end. Its tall outer wall remains part of the drawer and sits flush with the case when closed.

1. Open the lid. Its overlap retains the drawer during storage.
2. Pull the wall outward roughly **35 mm**, keeping the drawer level. This leaves about 27 mm beneath the case, with the rim overlapping the underside shelves. This is a working position, **not a mechanical stop**.
3. Sweep extras over the fixed rounded spillway into the exposed bowl.
4. Pull straight out to remove the drawer and pour from its tapered inner end. There is no lift-release step or positive open stop; support the drawer as it leaves the case.
5. Slide it straight back in until the wall is flush, then close the lid. Empty overflow before storage.

![Actual P6 open assembly](renders/assembly_open.png)

The closed lid prevents withdrawal. With the lid open the drawer is deliberately removable in one straight motion. The broad lip provides geometric support, not a snap lock or a tested load rating. Sliding fit, warping, support finish and loaded handling need a physical trial.

## Print files — no brim

All profiles use **zero brim, zero skirt and zero raft**. Targeted supports also have zero expanded first-layer support border. Nothing is uploaded or printed by these scripts.

| Plate | Material and orientation | Profile |
| --- | --- | --- |
| [Body 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Black PLA, base down | [Targeted-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) |
| [Seven scoops and drawer 3MF](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl) | Black PLA; scoops flat, drawer standing on its outer wall | [Targeted-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) |
| [Lid 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Clear SUNLU PLA, exterior face down | [Clear profile](print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini) |

The 3MFs carry separate parts, positions and support enforcers. Load the corresponding profile separately in PrusaSlicer. The body needs removable supports in the drawer bay, under the shelves and fixed exit lip. The standing drawer needs only the small support under its raised wall rebate. The widened rim grows gradually from the wall and needs no separate support. Daily scoops, lid and hinge samples need no support. STL files cannot carry support instructions; prefer the arranged 3MFs.

The [black fit plate](fit-prints/01_drawer_and_hinge_BLACK_PLA.3mf) includes a real bay section, complete drawer, one daily scoop and four fixed hinge samples. The [clear fit plate](fit-prints/02_hinge_CLEAR_PLA.3mf) has the matching moving hinge samples. To test this change economically, keep just the bay section and drawer from the black plate, with their support enforcers. Remove supports, then try sliding, lifting while extended, full removal, reinsertion and actual pouring before a full body reprint.

Use a **single 1.75 mm filament offcut** for the hinge. The finished span between retained ends is 229.2 mm; start with about 235 mm to allow forming the ends. Default bore is 2.3 mm, with 2.1–2.4 mm sample pairs. The 228 mm hinge has 15 alternating segments. The lid has no built-in open stop; support it during use.

The clear profile retains the earlier 0.3 mm layers, 1.2 mm panel, aligned solid paths and slow viewing-panel speeds. See the [transparent PLA notes](../redesign/reference/transparent-pla-printing-notes.md). Rendered transparency is illustrative.

## Source and deterministic checks

Edit [config.json](config.json), then regenerate with [design.py](design.py) and [organizer.scad](organizer.scad). The widened rim is lofted analytically with the bowl, rather than joined on as small tabs. Main rim parameters are `lip_proud`, `lip_start_x`, `lip_leadin`, `lip_fade_start_x`, `lip_end_x`, `drawer_rim_nose_length`, `pocket_shelf_z`, `pocket_shelf_inner_y` and `pocket_side_clearance`. `open_travel` controls the illustrated working position only.

The seven-day body remains 244 × 200.5 × 42.5 mm including its hinge; the closed lid increases the plan to approximately 244 × 206.5 mm. All arranged beds fit the MK3S+ 250 × 210 × 210 mm volume. The lid plate reaches Y=208.5 mm; preserve its position and zero adhesion borders. Daily scoop geometry remains identical to P4/P5: 88 mm long, nominally 13 mm deep. These are not the shorter physically printed P3 scoops.

```sh
cd redesign-p6
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_revision.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Finish exports before preparing layouts or checking them. OpenSCAD retries CGAL if Manifold export does not produce a valid closed STL; no mesh repair masks invalid solids. macOS native rendering requires the graphics session. Slicing audits use the installed PrusaSlicer and discard G-code.

- [Geometry and motion report](validation/revision.json): preserved baselines, unchanged daily scoops/lid/hinge, closed solids, rounded rim dimensions and shelf overlap, upward capture at working extension, continuous straight drawer removal against the full body, all daily scoop paths, full lid swing and bed bounds.
- [Enclosure report](validation/enclosure.json): named exterior bands, flush drawer wall, rear clearance, intentional running seams and narrow under-deck rim-entry ports. The bay is separated from the sorting chamber by a fixed floor; this is not an airtight enclosure.
- [Slicing report](validation/slicer.json): actual model/profile hashes, warnings, estimates, zero adhesion borders and support toolpaths confined to the bay and drawer rebate.
- [Manifest](manifest.json), [layouts](layouts.json), [actual CAD render index](renders/manifest.json) and [final evidence index](validation/evidence.json): source, mesh, layout, report and render hashes.

Printed fit, wear, strength, transparent PLA clarity, bag opening size and real supplement transfer remain unverified. Digital clearance checks do not establish physical reliability.
