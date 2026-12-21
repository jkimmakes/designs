# P9 — one daily scoop, one overflow drawer, and their actual receiver sections

This is a four-part **PLA fit and handling test**, rather than another full-tray print. The plate contains one complete daily scoop (day 4), the complete diagonal-pour overflow drawer, a full daily bay with its handoff ramp, and the front 38 mm of the overflow receiver. Both receiver samples are cut directly from `exports/body.stl`, the matched P9 body containing the same stops and detent pockets in all seven daily bays.

![Actual four-part bed](renders/plate.png)

## Print this plate

Use [the arranged four-part 3MF](fit-prints/01_P9_daily_overflow_PLA_FIT_NO_BRIM.3mf) with [the PLA fit profile](print-settings/MK3S_PLA_FIT_NO_BRIM.ini). The arranged STL is provided as a geometry reference; it cannot carry the support assignment and per-object bridge directions contained in the 3MF.

- MK3S+ / 0.4 mm nozzle / PLA / 0.20 mm layers.
- Three perimeters, five top and bottom layers, 15% gyroid infill.
- 215°C first layer, 210°C later, 60°C bed.
- **No brim, skirt, raft or expanded support-base border.**
- Removable organic supports apply **only beneath the overflow receiver roof**, grown from the bed. The other three parts have no supports.
- Daily scoop bridge direction: X across its narrow spring relief. Overflow drawer bridge direction: Y across its narrow spring relief. Preserve the arranged orientations and 3MF object settings.

The executable print job and its estimate, hashes, bounds, material and adhesion checks are recorded in [the print preflight](../print-jobs/2026-10-30/preflight.json). The earlier full body and all seven scoops are not included in this job.

## What changed mechanically

The removable parts have integral recessed spring detents, with 1.4 mm leaves, broad roots and rounded bumps. They are part of the scoop, not separate clips requiring assembly. Broad fixed shoulders seat against stops in the receiver, independently of spring force. The earlier rigid lift-to-release overflow tip catch is removed.

Daily receiver pockets are 0.45 mm deep. The nominal 3.3 mm web between running bays retains 2.4 mm between opposing pockets; checks measure this on the actual body. The overflow detents sit 4 mm nearer the drawer front than in the first spring mockup, keeping the relief away from the bowl's lowered pouring corner and preserving a thicker inner wall. This offset is shared by the overflow drawer and its matching case pockets.

The overflow bowl lowers both adjacent walls toward a single corner facing 45° to its edges. Its rear floor blends into the closure wall with a contoured cove. Its tall outer face closes the case opening when seated.

![Actual overflow drawer](renders/overflow_removed.png)

## Use the samples

1. Remove supports from the overflow receiver underside, then clear any strings from the narrow spring reliefs. Leave the rounded detent bumps intact.
2. Slide the daily scoop into its matching long receiver and the overflow drawer into the shorter receiver. They should reach their rigid stops and seat flush, with the springs relaxed in their pockets.
3. Check sliding, a deliberate straight pull, resistance to gentle taps and orientation changes, and fit with your actual pill assortment. Try pouring overflow over the lowered corner into the source jar.
4. Check transfer over each preserved handoff edge. Support the drawers during removal; these samples do not have a hard extension stop.

**The overflow receiver is deliberately shortened.** The drawer nose projects through its open rear when closed. This saves plastic while retaining the real entry, rails, stops and retention pockets. Full-length roof clearance is checked against the complete P9 body in CAD; the cropped sample does not physically test that entire roof. The daily receiver retains the full scoop length and loading ramp, but just a short strip of the working deck.

These PLA parts establish dimensions and handling. PLA spring feel and repeated-use performance do not establish the final PETG result. Reprint just the removable parts in PETG to tune light, medium and firm retention after this fit test; the receiver geometry can remain fixed if it passes.

## Source and checks

`config.json` describes the proposed interface; `build.py` creates the matched body, scoops and exact receiver crops. The established P8 source body and daily scoop are the geometric baseline; regenerate them first if their dimensions change. `overflow_shape.py` is the editable diagonal bowl loft. `prepare.py` arranges the four objects and the single support enforcer; `slice_fit.py` creates and audits the PLA G-code. `render.py` imports the actual exported meshes.

[Geometry checks](validation/geometry.json) cover closed solids, actual remaining webs, relaxed seating, positive stops, lid clearance, prescribed spring deflection/removal paths and one crosswise capsule path over the overflow entry. Those are geometric checks, not elastic force calculations, fatigue tests, settling simulations or a guarantee of pouring performance. The PrusaSlicer 2.9.6 organic-support cache diagnostics are matched to the previously reviewed release messages; actual warnings and other errors fail slicing.

The complete body export is the source for receiver crops, **not a production print recommendation**. The interface remains provisional until this physical test. Previous P3–P8 versions and earlier mockups are preserved. No full-tray reprint is requested by this test.
