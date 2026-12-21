# P13 — locating fit with P12 retention preserved

**Superseded for the reported issue:** the user subsequently confirmed front-to-back play. Use the P14 axial-play trial for that issue. P13 was never printed or uploaded; its vertical and lateral fit changes are not included in P14.

Printed feedback: the P12 PETG samples stay in their PLA receivers but wiggle. The precise direction of the physical wiggle is still awaiting clarification. This revision addresses the measured nominal vertical free travel and the rear lateral guide clearance. It does not revise the catch position or claim to remove the separately identified front-to-back dead travel.

**Nothing in P13 has been printed or uploaded.** This is a small matched PETG trial for the existing P12 receiver sections. The full parts are inspection exports, pending the fit trial.

## Changes

The two solid seating shoulders become taller, with a 0.2 mm top chamfer. Their broad roots remain 3.6 mm deep and their plan corners remain rounded. They seat in the existing receiver's entry pockets and limit lifting.

Two broad, rounded guide pads are integrated into each removable part above the spring relief, ahead of its catch pocket. Each pad is 6 mm long, has a 1.2 mm root overlap into the existing wall, and uses a 45-degree lower transition. Their outside extensions are 0.15 mm daily and 0.25 mm overflow. They reduce lateral clearance at this second locating station without narrowing the whole sliding surface.

| Nominal fit | P12 | P13 |
|---|---:|---:|
| Daily total vertical translation | 0.671 mm | 0.170 mm |
| Overflow total vertical translation | 0.771 mm | 0.170 mm |
| Daily rear guide clearance, each side | 0.30 mm | 0.15 mm |
| Overflow rear guide clearance, each side | 0.40 mm | 0.15 mm |

These are CAD measurements, not measured printed tolerances. Reduced translation and guide gaps do not establish a complete rocking envelope or guarantee a snug physical fit.

The installed pose is 0.2 mm below the earlier nominal coordinate origin: the existing shoulder pocket floors locate the printed parts there. The new shoulders use that bearing position. The retention spring, bump, relief and closed-position shoulder length/projection are preserved. The P12 PLA receivers remain unchanged.

Orange areas in `renders/*_fit_changes.png` show added material. Black areas show shared geometry. The pictured parts are the short fit samples.

## Files and validation

- `config.json` and `build.py`: editable parameters and geometry.
- `exports/daily_slider_PETG.stl` and `exports/overflow_slider_PETG.stl`: the two short trial parts.
- `exports/*_full_PETG.stl`: corresponding full parts for inspection, not yet approved by a physical fit trial.
- `exports/*_seated_INSPECTION.stl`: assembly-coordinate copies, not print layouts.
- `fit-prints/02_P13_MATCHING_SLIDERS_ONLY_PETG_NO_BRIM.3mf`: arranged model-only plate.
- `slice-review/02_P13_MATCHING_SLIDERS_ONLY_PETG_NO_BRIM_MK3S.3mf`: complete sliced project with embedded PETG settings, plus matching G-code.
- `validation/geometry.json`: source/export integrity; closed, connected meshes; the unchanged spring/bump; zero receiver/lid interference in the seated full assembly; reduced vertical travel; actual guide-pad extents; and a continuous prescribed withdrawal path.
- `validation/slicer_petg.json`: actual material, temperatures, bed bounds and flow, no brim/supports, two PETG-only objects, and verified embedded project settings.

The withdrawal certificate uses a path 0.08 mm above the bearing floor, inside the measured vertical clearance, with imposed spring bending. It establishes a clear geometric route; it does not simulate contact forces, printed surface roughness, PETG creep or fatigue. Both sample print orientations pass the same check for no downward faces steeper than 45 degrees above the first layer.

Regenerate with the project Python environment, in order: `build.py`, `check_geometry.py`, `prepare_petg.py`, `slice_petg.py`, then `render.py`. Earlier revisions and the printed P12 receiver files are preserved.

## Physical trial

Compare each P13 sample with its P12 counterpart in the same receiver. Check seating, lift, sideways rocking and deliberate withdrawal separately. A sample should reach its closed stop without forceful insertion. Surface finish and printer variation can consume the reduced clearance, so stop if it binds. The next print, if requested, is PETG only, with no brim or supports; no PLA receiver reprint is needed for this trial.
