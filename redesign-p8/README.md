# P8 — solid overflow wall and deeper scoop

The overflow drawer now has a **solid outer wall**, without P7's through-slot. Its side walls rise to the same **13 mm nominal bowl depth** as the seven daily scoops, up from 6.4 mm. They blend smoothly down toward the pouring nose and into the rear cove so the taller bowl still fits and releases beneath the tray.

![Actual revised drawer](renders/overflow_drawer_removed.png)

The old slot existed because the fixed spillway projected through the drawer wall. The rounded spillway now ends **9.2 mm inside the case**. A broad, 45° inner flare on the solid wall overlaps the spillway when closed, with a running gap. It lifts away during release. This closes the wall without adding a separate gate, a hole or a horizontal slot bridge.

![Actual closed wall and inward spillway section](renders/drawer_section_closed.png)

The case roof above the bowl is relieved to Z=20.9 mm. The main sorting floor above it remains at least 2.5 mm thick; the sloping spillway has its own 2.4 mm backing. The exterior case envelope, seven daily scoops, lid and filament hinge remain unchanged from P7. The P8 body and overflow drawer are a matched pair.

## Using the drawer

1. Open the lid. It obstructs the release motion when closed.
2. Lift the drawer front approximately **2 mm**, tilting it about 2.8°. This lowers the raised pouring tip beneath its solid catch.
3. Keep that tilt during the first 7.5 mm of withdrawal, then lower the front and slide normally.
4. Pull roughly 35 mm to expose the receiving bowl, sweep extras over the inward spillway, and remove the drawer to pour. Support it during full removal; the working extension has no separate hard stop.
5. Reverse the motion to reinstall, lowering the front at the end so the tip seats behind the catch and the outer wall sits flush. Empty overflow before closing for storage.

The pouring-tip catch remains integral and broad, with no flexible latch arm or separate fastener. Its width is adjusted to clear the deeper bowl's curved interior. The side walls have no proud flanges. The new wall's inner flare grows at 45° for printing and is backed by the full solid wall.

![Actual receiving bowl with drawer extended](renders/drawer_section_open.png)

CAD checks verify straight-pull retention and the full release/removal path. The inward spillway is also checked with a slightly oversized 25 × 10 mm capsule probe in one prescribed orientation, rolling over the rounded edge and falling into the open bowl. This is a clearance check, **not a physical transfer simulation**. Arbitrary orientations, bounce, friction, settling, retention forces and real handling remain untested.

## Print files — zero brim

The drawer prints **flat on its floor without supports**. Filling the old hole removes its long wall-slot bridge and the support enforcer it required. The seven daily scoops also print without supports.

The case still uses organic supports beneath its bay roof, catch and inward exit lip. Its two rails leave a **28 mm open underside**, with a wider opening behind the rails, for access with pliers/snips. Actual support removal and surface finish need a physical trial. Preserve the arranged positions and support enforcers.

![Actual sliced case support paths](validation/01_body_BLACK_PLA_support_paths.png)

**Every supplied profile has zero brim, zero skirt, zero raft and zero expanded support-base border.** No slicing script uploads G-code or starts a printer.

Start with the [two-part fit plate](fit-prints/01_tip_catch_and_rail_cradle_BLACK_PLA.3mf), containing the actual bay section and complete drawer. Use the [organic-support profile](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini); its enforcer applies only to the case section. Check sliding, closure, gentle taps, tilted handling, support removal and loaded pouring before a full reprint.

| Production plate | Material and orientation | Profile |
| --- | --- | --- |
| [Body 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Black PLA, base down | [Organic supports](print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini) |
| [Seven scoops + drawer 3MF](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl) | Black PLA, floors down, no supports | [Black PLA](print-settings/MK3S_BLACK_PLA_NO_BRIM.ini) |
| [Lid 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Clear SUNLU PLA, exterior down | [Clear PLA](print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini) |

3MFs carry positions and support enforcers; load the corresponding profile separately. STLs cannot carry support instructions. All plates fit the MK3S+ 250 × 210 × 210 mm volume. The unchanged lid plate reaches Y=208.5 mm; keep its zero adhesion borders.

The installed PrusaSlicer 2.9.6 emits a noncritical organic-support precomputation-cache diagnostic. The [source review](validation/prusaslicer-organic-diagnostic.json) and slicing report retain its count. Other errors/warnings, missing support coverage, conflicting paths and out-of-bed paths fail the audit. See [Prusa's support documentation](https://help.prusa3d.com/article/support-material_1698) for organic supports and enforcers.

The [clear hinge samples](fit-prints/02_hinge_CLEAR_PLA.3mf) and [transparent PLA notes](../redesign/reference/transparent-pla-printing-notes.md) remain applicable. The 228 mm piano hinge uses one 1.75 mm filament offcut; default bore 2.3 mm, finished axle span about 229.2 mm, initial cut about 235 mm. Support the open lid; no lid-open stop is provided.

## Source and deterministic checks

Edit [config.json](config.json), then regenerate with [design.py](design.py) and [organizer.scad](organizer.scad). New wall/depth parameters include `drawer_depth`, `rear_rim_depth`, `rear_rim_full_x`, `drawer_rim_nose_length`, `wall_inner_x`, `wall_inner_start_z`, `wall_inner_top_z` and `exit_tip_x`. The nose plan taper remains separate from its rim-height taper so it can still enter a small bag.

```sh
cd redesign-p8
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_revision.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python check_flow.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Wait for exports to finish before preparing or checking them. Invalid closed-solid exports trigger a CGAL retry; no mesh repair hides failures. Native macOS renders need the graphics session. Audit G-code is discarded.

- [Geometry/motion](validation/revision.json): solid wall columns through the former slot, matched 13 mm depth, higher rims, inward exit, continuous release/removal, tip retention, all daily scoop paths, full lid swing and bed bounds.
- [Enclosure](validation/enclosure.json): exterior wall alignment, named open underside, rear clearance and exterior coverage. This is not airtight.
- [Capsule path](validation/flow.json): one conservative capsule orientation and continuous path into the bowl, ending above the floor. Physical flow is not established.
- [Slicing](validation/slicer.json): exact inputs/profiles, no supports on the drawer/scoops, zero adhesion borders, bed bounds and measured case support coverage.
- [Manifest](manifest.json), [layouts](layouts.json), [CAD render index](renders/manifest.json) and [final evidence index](validation/evidence.json): source/export/layout/report/image hashes and preserved P3–P7 versions.

P8 is unprinted. Physical fit, retention, pill transfer and support removal still require a trial.
