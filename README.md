# Pill sorting and bagging tray — wide tabs v20

**Printed baseline — fastening redesign needed.** The full assembly has been printed. On 2026-10-24, the user approved its overall footprint and envelope but reported that the assembly requires glue: bag clips do not stay seated, divider tips lift out of the grooves, and the spout is not reliably retained. The existing retention features below describe design intent; the first full print did not establish that they work.

The unchanged CAD and STL baseline is preserved in the Git tag `printed-v20-baseline`. See [first-print findings and next steps](docs/first-print-feedback.md). Fastening improvements will be developed separately while preserving the accepted footprint and envelope. Historical JSON reports describe digital checks performed before this physical feedback.

The spout's attachment tabs now have a **12 mm broad-face envelope and 4 mm main thickness**, increased from 7 mm and 3.35 mm on v19. The spout base is deeper so the wider tabs still start on solid material in the supplied print orientation. The attachment remains inset and flush, with integral catches and no separate fasteners.

![Spout in its supplied print orientation](renders/spout_print.png)

The matching stand has bevelled tab seats and straight-through catch openings with 45° roofs in its rim-down print orientation. Automatic-support checks found no support extrusion inside either tab seat or catch opening. The stand still uses supports on other contours.

![Wider tabs seated flush in the corner walls](renders/spout_detail.png)

The station retains the continuous rear working surface, seven funnels along one edge, fore-aft bags, vertical clips, retained divider insert, moderate support arches and floor-level diagonal pour spout. Pills enter the mounted bags directly as they are swept into the inlets.

## What changed

The tab face is approximately **71% wider**, and its main section approximately **19% thicker**. Its limits are 13.25 mm and 1.25 mm below the tray floor. The spout base deepens from 8 to 14 mm to support the wider tab roots. The wall recesses widen to match; the catches move slightly down to keep substantial backing behind the holes. The lower stand shoulder continues through both the tab profile and the deeper spout base so the outside faces stay flush. Both tab lower edges and matching receiver roofs retain full-depth 45° bevels; the enclosed latch openings retain pointed roofs for printing.

| Feature | Default geometry |
| --- | --- |
| Broad integral tab | 12 mm broad-face envelope, approximately 35 mm along the wall before the diagonal root trim; 4 mm main thickness, with eased edges |
| Supported catch | 8 mm wide × 3 mm high × 1 mm projection |
| Enclosed wall opening | 8.3 × 3.3 mm rectangular portion, plus a 4.15 mm pointed extension; straight through the wall |
| Rebate clearance | 0.20 mm nominal |
| Catch-hole clearance | 0.15 mm on each side |
| Minimum collar backing at upper opening | Approximately 2.92 mm behind the rebate; at least 2.42 mm behind the upper tab seat |
| Outer finish | Matching wall planes, rounded ends and 0.5 mm edge breaks; small assembly seams |

The intended mechanism is for the broad PETG side sections to flex slightly as the spout is pushed diagonally into the wall rebates, with short catches entering enclosed holes in the backing walls. The rebates and catches were designed to support the spout and obstruct outward movement and lift during **one-time installation**. The first full print did not provide reliable retention; this interface needs redesign.

![Section through the inset tab and wall opening](renders/latch_section.png)

Printability and geometric fit were checked digitally. **The full-print feedback reports inadequate physical retention.** Installation force, elastic recovery and holding strength have not been measured. The insertion model assumes 0.8 mm outward deflection of each broad tab; it does not predict stress or force. Use small joint trials for the next iteration before another full stand print.

## Print these three files

For a new station, print each file once at **100% scale**, in its supplied orientation. Use layer-by-layer printing and no skirt.

| File | Contents | Bounds, mm | Starting setup |
| --- | --- | --- | --- |
| [01_sorting_tray_7_days_PLA.stl](stl/01_sorting_tray_7_days_PLA.stl) | Tray and seven integral funnels; one piece | 232 × 156 × 42 | PLA; working face down; 0.2 mm layers, 3 perimeters, 15% infill, 5 top/bottom layers; supports off |
| [02_retaining_stand_PLA.stl](stl/02_retaining_stand_PLA.stl) | Stand, rim, divider ledges and raised wall receivers; one piece | 244 × 168 × 133.2 | PLA; rim down; 0.2 mm layers, 3 perimeters, 20% infill, 5 top/bottom layers; snug supports from build plate at 40°; **Don't support bridges enabled**; 2 mm brim |
| [03_dividers_spout_and_7_clips_PETG.stl](stl/03_dividers_spout_and_7_clips_PETG.stl) | Divider frame, wide-tab spout and seven bag clips; nine pieces | 238 × 167.35 × 55.046 | PETG; supplied orientation; 0.2 mm layers, 3 perimeters, 100% rectilinear infill, 5 top/bottom layers; **supports off**; 5 mm brim |

Keep the PETG plate in its supplied arrangement, with layer-by-layer printing enabled. PrusaSlicer retains a **Low bed adhesion** advisory for the small spout footprint when supports are off. Use the 5 mm brim and test the small spout first. The separate automatic-support audit generates zero supports for this part. The layout and brim fit the MK3S+ bed; do not increase the brim beyond the available bed margin.

There are **three production jobs and 11 assembled pieces**. The stand's footprint with brim is approximately 248 × 172 mm; the PETG bed is approximately 248 × 177.35 mm. Both fit the 250 × 210 mm bed.

Use established MK3S+ material and sheet profiles. The supplied slicing reports are geometry checks; no machine-ready G-code is included. Clear brims and burrs before assembly. The raised joint does not require picking support material out of its mating surfaces.

![Divider, spout and seven clips on the PETG bed](renders/third_print.png)

**Use the v20 stand and spout together.** Earlier latch heights and receivers do not match. The v19 tray, divider and bag clips retain their geometry and can be reused. Individual exports: [wide-tab spout](individual-parts/wide_latch_spout_PETG.stl), [divider](individual-parts/divider_insert_PETG.stl), [seven clips](individual-parts/seven_clips_PETG.stl).

## Small corner trial

Print the [PLA corner receiver](optional-fit-test/spout_receiver_trial_PLA.stl) and a **separate PETG spout** first. The 63 × 63 × 39 mm receiver reproduces both actual wall seats and latch holes. A brace behind the joint holds the sample together. It prints rim-down, like the full stand.

Use 0.2 mm layers, 3 perimeters and 20% infill for the receiver, with a 2 mm brim, snug build-plate supports at 40° and **Don't support bridges enabled**. A small amount of support remains on other corner contours; the inspected seats and catch openings stay clear. Print the PETG spout outlet-down with supports off, 100% infill and a 5 mm brim.

Remove brims and burrs, align both tabs with their rebates and push diagonally inward. Confirm both catches engage, the upper seams close and the outside faces sit flush. Check resistance to upward and outward handling without whitening, cracking or permanent deformation. Stop if the joint binds. Adjust `latch_seat_clearance` or `latch_hole_clearance` in small steps if necessary; added clearance also reduces engagement.

Plan to leave the trial spout in the sample and use a fresh spout for the station. Record results in [the physical trial record](validation/physical-test.md).

![Spout fitted in the corner trial](renders/spout_fit_sample.png)

For bag grip, the [PLA funnel sample](optional-fit-test/narrow_funnel_fit_sample.stl) and [single PETG clip](optional-fit-test/single_petg_clip.stl) remain available. Both print without supports; use a 2 mm brim on the clip. Test actual bag insertion, grip and repeated removal.

## Original assembly and use intent

These steps document the baseline workflow. The current clips, dividers and spout do not reliably stay assembled as printed; see the physical findings above.

1. Place the PLA stand on the table and lower the tray into its bevelled rim seat.
2. Align the spout's tabs with the wall rebates and push diagonally inward until seated. Check both catches and flush outside faces.
3. Tuck the divider's front edge beneath the long front ledge at an angle. Squeeze the side-arm ends inward, lower the short locator feet into the floor grooves and release beneath the side ledges.
4. With a clip removed, open a bag and slide it straight up over a smooth funnel neck by about 12 mm. Orient its long width front-to-back.
5. Lower the clip vertically with its paddle outside the film. The short key enters a dry blind socket above the bag mouth; the rounded lower pad grips the bag against the neck.
6. Mount all seven bags. Dump one pill type onto the rear floor and sweep the desired count into each numbered inlet. Inspect the clear bags as you work.
7. Hold the original jar below the diagonal spout and sweep extras through its floor-level entry. Inspect and empty the working area before adding the next pill type.
8. Support each filled bag, lift its clip, lower the bag and seal it.

![Continuous working surface and one deposition edge](renders/working_surface.png)

The divider stays beneath retaining ledges. Its deliberate release uses approximately 2.7 mm inward squeeze at each side-arm end, 20° rear lift and 2 mm rearward movement to clear the front ledge. The rim rises 3 mm above the insert, with nominal 1.25 mm ledge overlap and 0.3 mm vertical clearance.

The return channel is 34 mm long, drops 2 mm and narrows to a nominal 14 mm outlet. Its entry is at tray-floor height; the upper wall contours match the surrounding rim. The outlet has 0.6 mm chamfers. Leave the spout attached for routine use and inspect it in place.

The main bag neck is 34.8 × 22.8 mm outside with a 30 × 18 mm passage. Nominal bags are 63.5 × 76.2 mm; the model assumes 59 mm usable zipper width and 24 mm loaded thickness across the row. Measure actual bags and test flow with inert pill-sized objects. Digital checks do not simulate flexible film or pill flow. Inspect passages, seams, sockets and grooves for retained fragments or powder before reuse.

## Editable parameters

Edit [scad/pill_bagging_tray.scad](scad/pill_bagging_tray.scad) in OpenSCAD. Dimensions are millimetres; regenerate STLs after edits.

| Parameters | Defaults | Purpose |
| --- | --- | --- |
| `days` | 7 | Bags per station, 1–7; repeat batches or stations for 7–30 days |
| `bag_width`, `bag_height`, `bag_pitch` | 63.5, 76.2, 32 | Bag dimensions and spacing; height adjusts the stand |
| `zipper_usable_width`, `bag_filled_thickness` | 59, 24 | Bag fit allowances to test physically |
| `bag_insertion`, `bag_bottom_clearance` | 12, 16 | Neck overlap and table clearance |
| `deck_depth`, `floor_t` | 156, 3.2 | Working floor |
| `mouth_w`, `mouth_d`, `throat_w`, `throat_d` | 48, 26, 30, 18 | Funnel inlet and throat |
| `funnel_drop`, `spout_length`, `tip_chamfer` | 26, 16, 0.25 | Funnel taper, neck height and outlet finish |
| `divider_h`, `divider_t`, `divider_foot_w`, `divider_foot_depth` | 8, 4, 3, 0.8 | Divider walls and short locator feet |
| `rim_h`, `rim_flare`, `rim_chamfer` | 11, 1, 0.4 | Raised rim and crest |
| `latch_hole_reach`, `latch_cheek_inside` | 10.5, 3.35 | Through-hole cutter reach and tab inner face |
| `latch_cheek_start`, `latch_cheek_end` | 109, 144 | Tab envelope along the wall, before root trim |
| `latch_cheek_bottom`, `latch_cheek_top` | −13.25, −1.25 | Wider tab heights relative to tray floor |
| `latch_seat_clearance`, `latch_hole_clearance` | 0.20, 0.15 | Rebate and catch-hole fit |
| `latch_boss_width`, `latch_boss_height`, `latch_boss_projection` | 8, 3, 1 | Short supported catch |
| `latch_center_y_offset`, `latch_center_drop` | 48, 3.2 | Catch position from rear wall and below floor |
| `return_spout_length`, `return_spout_drop`, `return_spout_outlet` | 34, 2, 14 | Pour channel |
| `return_spout_wall`, `return_spout_base` | 3.2, 14 | Spout wall and floor depth |
| `side_arch_end_margin`, `side_arch_shoulder`, `side_arch_rise` | 34, 41, 39 | Broad side arches |
| `pour_notch_depth`, `pour_notch_taper` | 60, 24 | Jar access under the spout |
| `clip_width`, `clip_arm_t`, `clip_key_t`, `clip_head_t` | 12, 3, 3, 3 | Bag clip sections |

`latch_install_flex` affects only idealized inspection poses. It does not alter the production spout or establish physical flexibility.

Production outputs: `part="tray"`, `part="rigid_plate"`, `part="inserts_plate"`. Individual/trial outputs: `comb`, `clips`, `clip`, `pour_spout`, `fit_sample`, `spout_fit_sample`. Use `assembly` or `cutaway` for inspection. The supplied bed layout is for seven days; recheck layout, fit and slicing after parameter changes.

## Regeneration and checks

With Python 3, OpenSCAD and PrusaSlicer installed:

```sh
python3 scripts/build.py
python3 scripts/check_fit.py
python3 scripts/check_retention.py
python3 scripts/check_receivers.py
python3 scripts/check_robust_sections.py
python3 scripts/check_surfaces.py
python3 scripts/check_edges.py
python3 scripts/check_printability.py
python3 scripts/check_slicing.py
python3 scripts/render.py
```

The scripts use Python's standard library. `OPENSCAD` and `PRUSASLICER` select executables. This Mac uses the working Intel OpenSCAD CLI under Rosetta; `OPENSCAD_NATIVE=1` overrides that choice.

All nine exported meshes pass strict closed, oriented mesh checks, expected component counts and MK3S+ bounds. Checks cover clip/bag paths, divider retention, mating clearances, print-bed spacing, parameter mesh exports, latch capture, idealized insertion and flush wall contours. The idealized bend diagnostic removes exact zero-area export facets before a connectivity check; production STLs undergo no such cleanup. No FEA, force, fatigue or flow test is claimed.

The printability audit samples real STL cross-sections at 0.2 mm spacing through the tab region. It checks the wider tabs against the preceding layer footprint, allowing at most 0.23 mm sampled reach. The measured result is recorded in the printability report. A separate slice with automatic supports enabled, including bridge supports, generates **zero support extrusion for the spout**. With bridges left unsupported, neither stand receiver nor corner-trial receiver contains support extrusion in the inspected seat/hole regions. Other stand contours still use supports.

All three production beds and three optional samples are sliced in their documented settings. The PETG bed's adhesion advisory is retained in the report; other warnings fail the check. Renders include the print orientations, seated joint, both outside angles, receiver, section and assembly steps. Reports retain source and mesh hashes.

Reports: [meshes](validation/meshes.json), [fit](validation/fit.json), [retention](validation/retention.json), [section audit](validation/robust-sections.json), [receivers](validation/receivers.json), [surfaces](validation/surfaces.json), [edges](validation/edges.json), [printability](validation/printability.json), [slicing](validation/slicer.json), [visual review](validation/render-review.json), [v19 part reuse](validation/reuse-v19.json).

## Inspiration

[Roy's Pill Sort Tray](https://www.printables.com/model/1013906-pill-sort-tray) inspired the broad working surface and sweeping workflow; this model uses fresh geometry. The dispenser references were excluded as requested. Nominal bag dimensions came from the [EZY DOSE manufacturer page](https://shop.apothecaryproducts.com/products/ezy-dose-pill-pouches); usable opening and loaded dimensions remain assumptions.

Design notes originally revised 2026-10-21. First full-print feedback recorded 2026-10-24; measured retention tests remain pending.
