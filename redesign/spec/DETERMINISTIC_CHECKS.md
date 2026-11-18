# Deterministic CAD checks — review definitions

Check definitions • October 25, 2026 • **These are acceptance definitions, not a result report.** The first prototype implements a subset; see `../scoop-organizer/redesign/validation` for actual coverage. C17 and P06 are not applicable after the user's explicit spout omission.

The purpose is to catch the failures visible in the mockups and the physical prototype: wrong scoop shape, fused parts, blocked removal, uncontrolled drops, fragile joints and unrealistic print layouts.

## How evidence must be produced

1. Freeze approved requirements, numeric limits, actual pill/bag measurements, supported parameter cases and tool versions.
2. Build separate production geometry artifacts with stable identities. Assembly and inspection scenes use those artifacts, not alternative approximations.
3. Measure actual exported geometry with an independent checker. Reading the CAD parameter back or echoing “removable=true” is not a geometric test.
4. Bind each result to input/source/configuration/export hashes, tool versions and raw evidence.
5. Report pass, fail, not_run or blocked. Unresolved values, absent geometry and unsupported measurement methods do not pass.
6. Specify numerical error/resolution, including tessellation error, for every geometric claim. Near-tolerance/ambiguous results are blocked for resolution rather than rounded into a pass.
7. Run real physical trials for force, flex, friction, pill movement, bag-film behavior, optical clarity and durability.

The JSON contract lists candidate numbers separately as **proposed**. They are not agreed dimensions or experimental results. A numeric value being present does not make it an approved acceptance limit; freeze the applicable limits in an approved revision before claiming acceptance. Historical part bounds are context, not automatic limits for the new assembly.

## Check catalogue

### C01 — Evidence belongs to this build

**Requirements:** R23, R24.

**Measure:** Hash the actual source files, configuration, reference specification, exported part files and print layouts. Record pinned CAD/mesher/slicer versions, command arguments, units and transforms. Resolve all dependent artifact hashes before running a downstream check. Use explicit pass/fail/not_run/blocked statuses; preserve raw logs.

**Pass condition:** A report can pass only with matching inputs and completed measurements. A stale hash, missing artifact, parse failure, unresolved required threshold or unexecuted check cannot pass.

**Inputs/limits to freeze:** source_backend_and_versions

**Limit:** This is provenance and result integrity, not proof of fit.

### C02 — Valid meshes and complete parts

**Requirements:** R06, R19.

**Measure:** Inspect the actual exported solids/triangles for closure, orientation, zero-area faces, self-intersections and disconnected fragments. Inventory one complete scoop per day, fixed body pieces, cover and any explicitly approved extras. Check each scoop has its own floor and sidewalls. Classify filament axle segments as nonprinted assembly items: they appear in the assembled BOM and collision model but do not require production STL components or a print bed.

**Pass condition:** Every production part is a valid solid with the expected declared connected-component count. Exactly N complete scoop objects exist for N days; no loose labels, fused scoops or undeclared hardware. The preferred simple seven-day printed BOM is body + 7 scoops + lid, with cut-filament axle segment(s) declared separately; extra parts are not silently ignored.

**Inputs/limits to freeze:** Declared part inventory and build configuration.

**Limit:** A single connected component alone does not prove a scoop is removable or that a surface has the selected shape.

### C03 — The same scoop is used everywhere

**Requirements:** R06, R07, R11, R23, R24.

**Measure:** Export production scoop parts first. Use those exact geometry artifacts with rigid transforms in seated, withdrawn, exploded, bag-gauge and print-layout scenes. Inverse-transform scene instances and compare surfaces to production geometry. Check the shared unlabeled scoop body against each day's export; a permitted label difference is confined to a declared dry grip region.

**Pass condition:** Production exports, assembly instances, trials and rendered scenes agree within the geometry error budget. No separate bowl approximation exists in a header/assembly scene. Masks cannot exclude the mouth, basin, guide junction or moving walls.

**Inputs/limits to freeze:** geometry_distance_tol_mm

**Limit:** An image hash pins a discussion reference; it cannot validate geometric similarity to an AI image. Numeric shape criteria need approval first.

### C04 — Continuous working area and plain outer walls

**Requirements:** R02, R16.

**Measure:** Probe/section the exported body over the approved working rectangle. Verify solid floor below it, planarity and no obstacles above it. Inspect side-wall sections and defined sweep-clearance regions for an additional trench or inner fence. Repeat across any assembled deck seams.

**Pass condition:** The minimum rectangle is uninterrupted, supported, level within tolerance and sweepable to the front entry band. Both side walls have the intended simple floor-to-wall blend; no decorative right gutter or unexplained side recess is present.

**Inputs/limits to freeze:** working_rectangle_mm, working_floor_flatness_tol_mm

**Limit:** Numerical surface checks do not establish as-printed warpage or cleanability.

### C05 — Recess height and inter-day guidance

**Requirements:** R04, R05.

**Measure:** Set the main working plane to z=0. Extract longitudinal sections for each guide and transverse sections across every neighboring pair. Measure guide-floor height, seated mouth height, the inter-day shoulder saddle, shoulder width and guide-band extent on actual geometry.

**Pass condition:** Every guide and seated mouth is below the main plane by its approved amount. Adjacent paths have the approved positive rounded barrier and substantial land; no lateral low shortcut bypasses the shoulder. The guides do not extend into the reserved rear work rectangle. Measure the shoulder's minimum actual land width against its approved minimum.

**Inputs/limits to freeze:** guide_recess_depth_min_mm, scoop_mouth_drop_min_mm, lateral_shoulder_rise_min_mm, working_rectangle_mm, entry_shoulder_width_min_mm

**Limit:** A geometric lateral barrier is not proof against accidental real-pill entry or cross-dispensing.

### C06 — Compact taper and left/right symmetry

**Requirements:** R07, R08, R20.

**Measure:** Measure actual plan-view widths and the terminal taper region of each scoop, excluding the grip. Compare the scoop with its mirrored geometry using a bidirectional surface-distance or validated solid-difference calculation. Check nose length, width ratio and absence of a neck or separate tongue. Measure maximum interior holding depth and usable-length/body-width ratio so a deep or overlong bowl cannot pass on taper alone.

**Pass condition:** Approved taper and compactness bounds hold. Maximum mirror mismatch is within tolerance. Any label exception is limited to the grip and cannot hide asymmetric bowl or mouth surfaces. Maximum holding depth and compact length bounds must also hold; unresolved depth is blocked.

**Inputs/limits to freeze:** mouth_to_body_width_ratio, max_nose_length_fraction, symmetry_max_deviation_mm, holding_depth_max_mm, usable_length_to_body_width_ratio

**Limit:** These are proposed numerical translations of the chosen shape; approval is needed before they become an acceptance oracle.

### C07 — Continuous contours and the tray-to-scoop handoff

**Requirements:** R04, R08, R15.

**Measure:** Measure the exported centerline and off-center longitudinal profiles, plus transverse floor-to-wall sections. Evaluate local radii, tangent changes, gaps and height mismatch at the transfer edge. Use analytic/BRep surface queries when available. For mesh-only data, use a documented fitted-profile method and error/resolution bound instead of treating adjacent triangle normals as exact curvature.

**Pass condition:** No bowl-to-tongue step, internal corner or abrupt separate shelf exceeds the approved continuity limits. Interior blends meet the radius/angle criteria. At every handoff section the gap and uphill mismatch are within limits, and fixed and moving solids stay distinct.

**Inputs/limits to freeze:** internal_radius_min_mm, tangent_join_max_angle_deg, handoff_gap_max_mm, handoff_upstep_max_mm, mesh_chord_tolerance_mm

**Limit:** Mesh-only results must be labeled approximate. Undersampling or unknown approximation error produces blocked/indeterminate, not an exact G1-continuity claim.

### C08 — Nose enters a measured bag-opening gauge

**Requirements:** R10, R15, R20.

**Measure:** Build an independent conservative rigid gauge from actual opened-bag measurements, including zipper lips and required insertion depth. Sweep the real scoop nose through the approach and insertion path, testing full exterior geometry and margins. Keep the grip outside the gauge.

**Pass condition:** The complete prescribed insertion sweep clears the gauge. Only the intended short mouth needs to enter. No hook, guide rail, shoulder or edge obstructs the path.

**Inputs/limits to freeze:** bag_entry_gauge, external_edge_radius_min_mm

**Limit:** A rigid gauge is a geometric proxy, not a simulation of flexible bag film, snagging, friction or one-handed ease.

### C09 — Pill probes, holding pocket and capacity

**Requirements:** R09, R10.

**Measure:** Use independently measured pill probes and an approved daily assortment. Check a collision-free geometric loading/pouring path for representative orientations. Measure the lowest available escape saddle from the scoop's holding area using the probe's configuration space. Verify at least one explicit collision-free placement witness for the full daily assortment below the allowed fill region.

**Pass condition:** The approved pill probes have a feasible geometric route, the escape rise meets its criterion, and the full assortment has a valid contained placement. Capacity is not passed from empty volume or a few decorative capsules alone.

**Inputs/limits to freeze:** pill_probes, daily_assortment, scoop_escape_rise_min_mm

**Limit:** Geometric feasibility/packing is not a gravity, rolling, friction or dynamic withdrawal simulation. Sticky supplements, powder and real dispensing require physical trials.

### C10 — Each whole scoop can actually withdraw

**Requirements:** R06, R14.

**Measure:** For every day, hold the other scoops seated and the cover in its intended open state. Compute collision/clearance over the entire forward insertion/removal sweep of the actual exported scoop. Prefer a swept solid/Minkowski-segment test for straight motion, or continuous collision detection. If adaptive pose sampling is used, require a conservative distance/motion bound between samples. Check fully extracted separation and reversibility.

**Pass condition:** All N scoops withdraw independently without intersecting fixed guides, body, lid or neighbors, and reach a fully detached pose with their complete floors and walls. Intended supporting contacts are named and localized; there is no blanket collision exception for a dock. No unbounded finite set of poses can establish a continuous pass.

**Inputs/limits to freeze:** running_clearance_per_side_mm, geometry_distance_tol_mm, cover_mechanism

**Limit:** This proves idealized geometric motion only. Printed sliding force, flex, retention and wear remain physical tests.

### C11 — Cover fit, opening and visibility

**Requirements:** R11, R12, R14, R25.

**Measure:** Use the selected cover mechanism's actual geometry. Sweep its full opening/removal path, check closed seating against loaded fill envelopes, and check clearance for forward scoop removal with the cover open. Project viewing regions/lines of sight over all days. Inventory any lid retention/hinge pieces. Include the actual filament axle segment(s), common hinge axis and knuckle geometry in every opening pose; use C19 for shaft/bore insertion and retention geometry.

**Pass condition:** The cover seats, covers all daily contents and clears the working and removal zones when open. No collision occurs through its declared motion. Viewing geometry is unobstructed and extra hinge parts are declared. The lid rotates about the filament axis without axle/knuckle interference, and its intended open position is supported without requiring a hand on the lid.

**Inputs/limits to freeze:** cover_mechanism, daily_assortment, closed_body_limits_mm, hinge_open_angle_deg

**Limit:** No CAD ray/visibility check proves printed PLA transparency, airtightness or suitability for a particular supplement.

### C12 — The fixed platform is supported and captured

**Requirements:** R03, R14.

**Measure:** Check the body's actual connected structure and support/contact regions. If the deck is separate, test upward/tilt escape paths and identify material overlaps that mechanically block unintended movement; verify the complete installation path and capture sequence. Model rigid support stability under declared loading assumptions.

**Pass condition:** The working floor cannot freely lift or pivot out in the nominal assembled geometry. Every separate fixed joint has a named physical capture and an installation path, without glue/metal hardware. A friction-only claim is not geometric capture.

**Inputs/limits to freeze:** daily_assortment

**Limit:** Digital capture/contact does not establish holding force, stiffness, real flex or resistance to printed warpage.

### C13 — Sturdy sections and eased edges

**Requirements:** R05, R13, R14, R15, R25.

**Measure:** Measure local wall/floor thickness and load-bearing root sections from exported geometry, including slot corners, guide shoulders, nose edges, cover joints and any spout interface. Inspect all approved joint roots and slender projections, not just selected favorable slices. Compare to edge/radius limits and report worst locations.

**Pass condition:** Approved regional minima are met; there are no disconnected whiskers, fragile fins or unapproved thin/long snap arms. Thickness exceptions, such as a transparent viewing panel, must be localized and explicitly approved rather than exempting a whole part.

**Inputs/limits to freeze:** structural_wall_min_mm, scoop_floor_min_mm, retention_root_min_mm, external_edge_radius_min_mm

**Limit:** Thickness/radius alone do not establish strength, layer adhesion, fatigue, creep or acceptable assembly force.

### C14 — Print bounds, layouts and job budget

**Requirements:** R17, R18, R19, R20, R21, R23.

**Measure:** Measure each oriented part and each complete arranged job, including brims/supports and start/edge exclusions from its pinned slicer configuration. Check spatial separation, material assignment, exact quantities and the declared total production-job count. Measure closed body, open-cover and withdrawal envelopes separately. Inventory cut-filament axle segment(s) separately from printed pieces: record their count and derived cut lengths without assigning them an extra print plate.

**Pass condition:** All jobs fit 250 × 210 × 210 mm at 100% scale, preserve required spacing and contain the correct parts. The seven-day job budget and closed-body limits meet the approved values. A bounding box for one STL is not enough to pass a packed bed with brim.

**Inputs/limits to freeze:** printer_volume_mm, print_spacing_min_mm, production_jobs_target, closed_body_limits_mm

**Limit:** The historical tray/stand part bounds do not certify the complete old or new assembly envelope.

### C15 — Slicing and practical print orientation

**Requirements:** R13, R17, R18, R19, R25.

**Measure:** Slice every production/trial job with pinned profiles and inspect layer footprints, unsupported starts, thin-wall omissions, islands and support locations. Compare layer support/reach with the approved bridge/overhang policy. Record warnings explicitly and require accessible removal if any supports are allowed.

**Pass condition:** No omitted functional walls or floating features. Mating and pill-contact regions are support-free under the approved policy, or an explicitly approved accessible cleanup procedure is validated physically. Unknown/new warnings fail review; benign exceptions have names and reasons.

**Inputs/limits to freeze:** source_backend_and_versions

**Limit:** An overhang angle or successful slicer exit code alone does not prove reliable printing. Transparent-lid settings need separate sample tests.

### C16 — Parameter and boundary cases

**Requirements:** R01, R02, R18, R20, R21, R24.

**Measure:** Freeze expected behavior for 1, 2 and 7 days, alternate approved bag-entry sizes and relevant pill profiles. Add 14/30-day batch/module cases after the strategy is selected. Check zero/negative/fractional day counts, impossible clearances and oversized shapes are rejected with clear errors. Rerun applicable geometry and layout checks for each case.

**Pass condition:** Every declared supported case meets the same applicable checks. An oversized request becomes a defined printable module plan or a named error, never silent scaling/truncation or a passing out-of-bed part. Conditional skips state their trigger.

**Inputs/limits to freeze:** module_strategy, bag_entry_gauge, pill_probes

**Limit:** Successful default exports alone do not establish parametric behavior. Larger counts need a frozen expected outcome before implementation.

### C17 — Corner return, only after its scope is resolved

**Requirements:** R15, R22.

**Measure:** If enabled, check a floor-level entry, approximately 45° exterior direction, smooth tapered pouring shape, rounded outlet, flush wall joins and collision-free jar access. If separate, verify its capture/installation with C12/C13. If disabled by an explicit requirement revision, verify no unwanted gutter/stub remains.

**Pass condition:** Scope is explicitly resolved. Enabled geometry meets approved entry/angle/edge/interface criteria and has no uphill curb; disabled geometry has no leftover channel. An unresolved decision is blocked, not silently not-applicable.

**Inputs/limits to freeze:** jar_return_enabled, external_edge_radius_min_mm, handoff_upstep_max_mm

**Limit:** Jar mouth fit, full transfer and actual holding strength require a physical trial; the old attachment design is not automatically reused.

### C18 — Inspection views come from the actual CAD

**Requirements:** R07, R11, R16, R21, R23, R24.

**Measure:** Render actual production exports in fixed documented poses: all seated, one half withdrawn, one fully removed with empty dock, standalone scoop, top view, longitudinal/transverse sections, print orientation and bag-gauge insertion. Bind every scene to the same artifact manifest and part transforms as C03. Show clear seams between fixed and moving solids. Include an end-on hinge-axis view and a section through the rotating bore, axle and any axial retainer.

**Pass condition:** Views depict the same geometry that passes the checks and will be exported. No AI substitution or separate assembly approximation is used as verification. Visual inspection confirms the intended part boundaries and chosen shape before a full print.

**Inputs/limits to freeze:** source_backend_and_versions

**Limit:** Deterministic scene provenance is automated; whether a view communicates the design clearly still needs human review.

### C19 — Filament hinge axle, aligned bores and insertion

**Requirements:** R12, R13, R14, R19, R24, R25.

**Measure:** Inspect actual hinge bore sections, not only a nominal diameter parameter. Construct the maximum-diameter straight filament envelope from the measured shaft range. Measure common-axis alignment, minimum inscribed clearance along every rotating bore, knuckle axial gaps, surrounding root thickness and the accessible full axle-insertion path. Include every declared axle segment and its derived cut length. For noncircular/self-supporting printed holes, use the inscribed round-shaft clearance. Check the selected axial retention geometry separately from free rotation. Any intentional fixed-side interference zone must be localized and quantified, with physical fit/force left to P07; it cannot be hidden in a blanket collision exception.

**Pass condition:** Bore alignment, rotating diametral clearance and end-face gaps meet the approved limits; the shaft can follow its intended insertion path through all free-clearance sections; C11 verifies full lid rotation and C13 verifies substantial roots. A declared end-retention method and complete axle inventory are required. If retention is friction-only, report that classification and require P07 rather than claiming positive geometric capture. Missing shaft measurements or an unresolved retention method block acceptance, even if the CAD contains a hole.

**Inputs/limits to freeze:** filament_axle_diameter_range_mm, hinge_rotating_bore_diametral_clearance_mm, hinge_axis_alignment_tol_mm, hinge_knuckle_axial_gap_mm, hinge_group_count, hinge_axle_retention_method, hinge_open_angle_deg, geometry_distance_tol_mm

**Limit:** Ideal straight-shaft geometry does not establish real filament straightness, printed hole size, friction, wear, opening force or resistance to axle migration. Test the actual printed orientations/materials with P07.

## Initial parameter casesundefined
