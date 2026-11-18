# Scoop organizer — reinforced hinge prototype P3

This geometric prototype has a single fixed sorting deck, seven independently removable shallow scoops, rounded lowered entrances, and an enclosing lid on two cut-filament axles. The body and scoops are matte-black PLA; the lid is clear PLA. The corner return spout is omitted at the user's request.

**Print the two small fit jobs first.** The full-size jobs are previews for review and later printing after the trials. This design has not been physically tested. The legacy printed tray is preserved separately; this redesign is on `codex/scoop-organizer`.

![Actual exported CAD assembly](renders/assembly_open.png)

The third scoop is partly withdrawn; the sixth is completely outside its empty dock. These are actual exported part meshes. The translucent lid is a CAD display color, not a prediction of printed clarity. The 110° open pose illustrates clearance; an open-position stop/support remains to be designed and tested.

## Extended filament hinge

Each of the two hinge groups now spans **36.8 mm**, increased from 22.8 mm. The moving lid barrel is **14 mm long** (previously 8), and each fixed body barrel is **11 mm long** (previously 7). Barrel diameter is **9 mm**, increased from 8 mm. A **2 mm tangent root blend** rounds the connector-to-barrel transition on the lid, while the body barrels have continuous support down to the base.

![Actual extended hinge, partly opened](renders/hinge_open.png)

The close-up shows the clear lid material as opaque blue so the joint shape is visible; the geometry is clipped directly from the production exports.

Independent sections through all six barrel midplanes measure a minimum bore-to-exterior wall of about **3.01 mm**, compared with about 2.51 mm in the previous hinge samples. The [hinge report](validation/hinge.json) also checks the actual barrel lengths and the added root blend. These are geometric measurements, not a strength or durability rating; test the updated hinge samples with your filament. The longer groups still use two filament axles and the same three production print jobs.

## Enclosed storage

![Closed lid with all seven scoops seated](renders/assembly_closed.png)

The lid now includes a **2.4 mm thick front apron** covering every scoop opening and grip down to the base. Shallow side skirts overlap matching ledges in the body by **2.65 mm**. A continuous raised rear wall backs the hinge openings and reaches to **0.4 mm below the roof**. The full storage chamber is enclosed with ordinary printing clearances; it is not an airtight seal.

Lift the lid before withdrawing a scoop. With the lid closed, the front apron blocks forward movement; at the open pose, all seven full withdrawal paths clear it. Use the updated body and lid together: their side overlap is a matched interface. The seven scoop geometries are unchanged from P1.

[Front view](renders/enclosed_front.png) · [Rear view](renders/enclosed_rear.png) · [Longitudinal section](renders/enclosure_section.png) · [Section behind a hinge notch](renders/rear_enclosure_section.png)

The enclosure checker samples all six exterior faces independently (14,925 points), measures actual wall/lap sections, rejects the original open-front cover, and checks closed blocking/open removal for every scoop. This is geometric prototype evidence; printed fit, closure behavior and dust resistance have not been tested. The full lid still prints exterior face down, with its front apron growing vertically from the supported roof; no extra part or print job was added.

## Print first

| File | Contents | Material and orientation |
| --- | --- | --- |
| [Black fit plate — 3MF](fit-prints/01_dock_scoops_hinges_BLACK_PLA.3mf) · [STL](fit-prints/01_dock_scoops_hinges_BLACK_PLA.stl) | Three-day loading/dock segment, complete scoops 2–4, four fixed hinge samples | Black PLA, already arranged on the bed |
| [Clear hinge plate — 3MF](fit-prints/02_hinge_samples_CLEAR_PLA.3mf) · [STL](fit-prints/02_hinge_samples_CLEAR_PLA.stl) | Four matching moving hinge samples | Clear PLA, outer face down, already arranged |

Prefer the **model-only 3MF** files. They preserve separate objects and exact bed positions, with no embedded printer/material settings. If using the combined STL, split it into objects in PrusaSlicer while preserving their positions. Treating all four clear hinge samples as one disconnected object produced a `Loose extrusions` warning; each sample slices cleanly independently. The 3MF files preserve that intended object separation, and are the inputs to the recorded slicing checks.

The hinge pairs run left to right in ascending bore size: **1.9, 2.0, 2.1, 2.2 mm**. Keep each matching pair together. The hole includes a round clearance core and tangent 45° roofs for both print orientations. Select the fit using your actual filament, rather than assuming a nominal hole prints to size.

Suggested trial setup: established Prusa MK3S+ PLA profile, 0.4 mm nozzle, 0.2 mm layers, three perimeters, five top/bottom layers, 20% infill for black parts, and 2 mm brims. Clear samples were geometry-sliced at 100% infill; use the [saved transparency trials](reference/transparent-pla-printing-notes.md) to tune clarity separately. No machine-ready G-code is supplied.

1. Slide the three scoops into the front of the trial dock, numbered grips facing you. The open tapered noses face the fixed loading slopes. There are no loose platform or divider inserts.
2. Use the trial's rear strip to sweep individual pills down a selected rounded entrance. The neighboring shoulders should help resist an unintended sideways transfer. This economical crop tests the entry/handoff; it does not reproduce the full rear sorting workspace or covered storage.
3. Try the complete seven-pill assortment and withdraw a scoop approximately level. Check for pills caught at the 0.3 mm handoff seam, unintended transfers, binding, or spillage.
4. Insert only the short open nose into an actual bag and tilt to pour. The bag-opening dimensions are still provisional; test actual bags.
5. Assemble a matching hinge sample pair using a straight filament offcut. Test insertion and rotation. The proposed permanent retention is a gently formed head at each end; test that on the samples before applying it to a full lid. Avoid deforming the knuckle or tightening the heads against it.

For each full hinge, the finished distance between the inner head faces is **38 mm**; start with about **44 mm raw filament** to allow forming the ends. Two segments are needed. `exports/axles.stl` is an assembly reference only: **use filament, do not print those thin rods**. End forming and axle retention are untested.

Record the successful bore, actual filament diameter, loaded withdrawals, bag transfers, and any interference. These observations control the next revision; the digital checks do not establish physical retention or wear.

## Current dimensions and parameters

Edit [config.json](config.json), then rebuild. Dimensions are in millimeters.

| Parameter | P3 value | Purpose |
| --- | --- | --- |
| `days` | 7 | CAD supports 1–7 per module; arranged jobs and detailed motion checks currently target 7 |
| `day_pitch` | 33.5 | Spacing of daily docks |
| `depth` | 168 | Main body depth before rear hinge extension |
| `deck_z` / `wall_top` | 17 / 27 | Sorting floor and outer wall height |
| `scoop.width` / `length` | 29.6 / 68 | Complete scoop envelope including 12 mm dry grip |
| `scoop.depth` | 8 | Candidate shallow contour; measured floor-to-rim crest is about 8.8 |
| `scoop.mouth_ratio` | 0.8 | Modest taper toward the open pouring end |
| `scoop.floor_t` / `wall_t` | 2.4 / 2.4 | Nominal minimum floor and sidewall construction |
| `scoop.running_clearance` | 0.3 per side | Dock fit allowance |
| `guide.start_gap` / `handoff_downstep` | 0.3 / 0.2 | Horizontal seam and downward step at the scoop nose |
| `lid.panel_t` | 1.2 | Candidate clear panel thickness |
| `lid.rim_t` | 6.65 | Vertical rim height, despite the abbreviated key name |
| `enclosure.skirt_t` | 2.4 | Front apron and side-skirt thickness |
| `enclosure.body_side_t` | 5.5 | Leaves a 2.4 mm body wall inside the overlap ledge |
| `enclosure.side_overlap` | 3 nominal | 2.65 mm actual overlap after fit clearance |
| `enclosure.front_bottom_z` | 0.35 | Apron overlaps the 3 mm thick base |
| `enclosure.roof_clearance` | 0.4 | Clearance over the rear backing wall |
| `hinge.bore_d` / `shaft_d` | 2.1 / 1.75 | Candidate clearance core and nominal filament diameter |
| `hinge.outer_r` / `gap` | 4.5 / 0.4 | Knuckle radius and axial running gap |
| `hinge.body_knuckle_l` / `lid_knuckle_l` | 11 / 14 | Fixed and moving barrel lengths |
| `hinge.root_r` | 2 | Tangent blend where the lid connector joins the barrel |

The fixed body is approximately **244 × 173.5 × 33.5 mm**, including the rear hinges. The uninterrupted plane sampled by the checker is **220 × 58 mm**. The deck, entry contours, dock webs, base, and outer walls export as one connected solid, so the deck cannot lift independently.

Actual closed, open-lid and scoop-withdrawal envelopes are measured separately from the exported meshes in `validation/evidence.json`.

![Actual shallow removable scoop](renders/scoop.png)

The scoop uses a cosine rear transition, a quartic transverse cup, a smoothly rising short nose, and tangent rounded rim surfaces. Outer lower edges have a 45° print chamfer. All seven labels are engraved only in the dry grips; their pill-contact geometry is identical.

## Capacity target

The user specified **two large, three medium and two small pills per day**, with the largest approximately **25 × 10 mm**. Medium/small dimensions are still unknown. The static packing check uses 18 × 8 mm medium and 10 × 5 mm small capsule proxies, with diameter also used as thickness. It produces an interference-free seven-pill arrangement and about **13.5 mm closed-lid clearance**. The large and medium pills occupy two groups along the scoop; the two small pills nest above the gap between the large ones. The scoop was lengthened 6 mm after inspecting an unnecessarily tall first packing arrangement; the overall body footprint and rear working plane stayed unchanged.

![Static seven-pill packing witness](renders/capacity.png)

This arrangement is a conditional geometric witness. It does not simulate pouring, random settling, stability, or spill resistance. The large pills protrude above the shallow rim; the actual assortment must pass loaded withdrawal and bag-transfer trials before the scoop depth is frozen.

## Full-size preview jobs

| File | Contents |
| --- | --- |
| [Body — 3MF](production-preview/01_body_BLACK_PLA.3mf) · [STL](production-preview/01_body_BLACK_PLA.stl) | Integral fixed seven-day body, base down |
| [Seven scoops — 3MF](production-preview/02_seven_scoops_BLACK_PLA.3mf) · [STL](production-preview/02_seven_scoops_BLACK_PLA.stl) | Seven numbered complete scoops, flat bottoms down |
| [Lid — 3MF](production-preview/03_lid_CLEAR_PLA.3mf) · [STL](production-preview/03_lid_CLEAR_PLA.stl) | Full cover, exterior face down |

The target is three production jobs plus two filament offcuts. Every arranged job and its 2 mm brim fits the 250 × 210 mm bed. Individual unarranged parts are in `exports/`; use the arranged files above for printing. For 14–30 days, repeat modules or filling batches; 30 days is 7+7+7+7+2. Counts above seven are rejected instead of producing an oversized part. Positive one/two-day exports have a smaller verification scope, recorded in `validation/parameters.json`.

## Editable source and rebuild

The source is [design.py](design.py) plus [config.json](config.json). Python generates the curved scoop/loading surfaces analytically, then [organizer.scad](organizer.scad) performs OpenSCAD CSG assembly and separate part export. The generated raw STL surfaces are reproducible outputs of that source, rather than manually sculpted master meshes. OpenSCAD can open the supplied SCAD and its bundled imports directly. Parameter edits should be made in JSON and regenerated.

Use Python 3.12+ and OpenSCAD with the Manifold backend; this build used OpenSCAD 2026.09.30 and PrusaSlicer 2.9.6. Python dependencies are pinned in [requirements.txt](requirements.txt).

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r redesign/requirements.txt
cd redesign
../.venv/bin/python design.py
../.venv/bin/python prepare.py
../.venv/bin/python check_geometry.py
../.venv/bin/python check_capacity.py
../.venv/bin/python check_enclosure.py
../.venv/bin/python check_hinge.py
../.venv/bin/python check_parameters.py
../.venv/bin/python slice_jobs.py
../.venv/bin/python render.py
../.venv/bin/python evidence.py
```

Run these commands sequentially. `prepare.py`, inspection scenes, capacity witness and detailed motion checks currently require the seven-day defaults. `design.py` can export other supported module counts; use a separate directory to avoid mixing configurations. The scripts locate OpenSCAD on PATH; `slice_jobs.py` currently uses the standard macOS PrusaSlicer installation path. macOS OpenSCAD rendering needs a working graphics session. A CGAL export fallback is used if the Manifold binary STL fails closed-solid validation; no automatic mesh repair masks an export failure.

## Verification and remaining work

Reports retain individual results and assumptions:

- [geometry.json](validation/geometry.json): export hashes, closed solids, separate parts, common scoop geometry, mirrored surface tolerance, working plane, guide levels, conservative continuous scoop sweeps and lid rotation, axle clearance, provisional bag gauge, bed/brim spacing, and invalid counts. A deliberately inserted mid-path obstacle must be detected.
- [capacity.json](validation/capacity.json): the conditional static packing witness and all proxy sizes/poses.
- [enclosure.json](validation/enclosure.json): six-face coverage samples, front/side/rear sections, the negative P1 case, and closed blocking/open withdrawal for all scoops.
- [hinge.json](validation/hinge.json): actual fixed/moving barrel lengths, local midplane wall measurements, comparison with the prior samples, and root-blend export probes.
- [parameters.json](validation/parameters.json): positive-count export cases 1/2/7; nondefault motion/layout qualification remains pending.
- [slicer.json](validation/slicer.json): actual generic PrusaSlicer results, warnings and exact arranged-mesh hashes. Sliced G-code is discarded.
- [evidence.json](validation/evidence.json), [manifest.json](manifest.json), and [render manifest](renders/manifest.json): source, export, layout, report and native-view provenance.

The complete [requirements](spec/REQUIREMENTS.md), [check definitions](spec/DETERMINISTIC_CHECKS.md), and [contract](spec/acceptance-contract.json) are included. These contain broader acceptance criteria than this first prototype implements. Physical tests have **not run**. Actual medium/small dimensions, bag fit, flow, useful grip/retention, hinge end retention, and clear-lid visibility remain unverified. An open-lid support/stop, independent global contour-radius/thickness audits, full pill-route checks and the remaining inspection views are still required. The lid is a cover, with no air-seal claim.
