# Pill organizer redesign — requirements for review

Requirements direction accepted • Updated October 25, 2026 • Filament-axle hinge selected. First CAD prototype: `../README.md`; consult its reports for actual check coverage and remaining work.

The design is a **continuous sorting tray feeding seven separate removable daily scoops**, with covered home storage and optional transfer from a scoop into a zip-top bag. This document replaces the drifting assembly mockups as the review baseline. The user accepted the overall requirements direction and specified the filament-axle hinge. Unmeasured dimensions and untested fit values remain explicit candidate inputs.

## Which references mean what

- The [gently tapered standalone Option B scoop](../reference/concept-b-gently-tapered-scoop.png) is the selected qualitative scoop-shape reference.
- Its [continuous-contour predecessor](../reference/concept-b-compact-continuous-scoop.png) clarifies the smooth internal surface.
- The [user's metal ingredient scoop photo](../reference/user-reference-metal-ingredient-scoop.png) illustrates an open shovel-like end; its long handle and metal construction are not requirements.
- Full-assembly AI boards are layout discussions only. Their deep bowls, fused contours, inconsistent noses and missing seams do **not** supersede the selected scoop.
- These images contain no authoritative dimensions. Shape must be translated into approved measurable criteria before code.

## Requirements

“Conversation” means directly grounded in the user's requests. The user found the collected direction reasonable on October 25, 2026; “from user” marks the subsequent filament-axle addition. “Carry forward” identifies an older function needing confirmation in the new architecture. “Review process” is the control proposed to prevent further drift.

### R01 — Two uses, one organizer

Status: conversation.

Prepare daily assortments, keep them in a covered organizer at home, and optionally remove a day's scoop to pour it into a small zip-top bag. Default seven days; support 7–30 days through a configurable station, additional modules, or repeated batches.

Verification: C16, P01, P02.

### R02 — One large continuous working surface

Status: conversation.

Keep a broad, level rear sorting floor where one supplement type can be dumped once and swept to all seven days. Loading happens along one edge. Guide contours stay in the front entry band; do not divide the entire working area into seven lanes. If the floor prints in sections, its assembled seams must be flush and captive.

Verification: C04, C16, P01.

### R03 — The working floor cannot tip up

Status: conversation.

The fixed platform must stay seated during sorting and scoop removal. Prefer an integral body/deck; if separate pieces are necessary, mechanically capture the deck without glue. Do not repeat the printed prototype's loose platform.

Verification: C12, P03.

### R04 — Recessed entrances and lower scoops

Status: conversation.

Each fixed rounded loading entrance and its seated scoop are lower than the surrounding main tray plane. Provide a smooth downhill path into the scoop, with no abrupt step or raised vertical curb. Define and measure the actual height differences.

Verification: C05, C07, P01.

### R05 — Smooth contour walls guide a selected day

Status: conversation.

Broad, smoothly rounded shoulders between the lowered entrances provide resistance to sideways motion and help guide a sweep into one selected scoop. They are substantial parts of the fixed deck, not fragile divider fins. Tune the contours to reduce accidental dispensing; geometry alone does not establish actual pill behavior.

Verification: C05, C13, P01.

### R06 — Each complete daily scoop is independently removable

Status: conversation.

There is exactly one separate scoop per day. Its whole floor, sidewalls, holding area, open nose and grip move together. It slides forward out of its dock without moving neighboring scoops or dismantling the platform. Fixed guides must not bridge or fuse to it. An empty dock is a cradle, not a second hidden day container.

Verification: C02, C03, C10, P03.

### R07 — Preserve the selected standalone scoop shape

Status: conversation.

Use the compact gently tapered Option B standalone scoop as the qualitative reference. Keep a short broad grip, shallow holding area and short open rounded pouring end. Taper modestly toward the mouth. Do not substitute a rectangular bowl, long tongue, pinched neck, skinny nozzle or long ingredient-scoop handle.

Verification: C03, C06, C18, P02.

### R08 — A continuous, symmetric scoop interior

Status: conversation.

The holding area blends continuously into the pouring edge, with generous floor-to-wall rounding. No distinct bowl-to-tongue step, hard internal crease, separate shelf or abrupt hump. Left and right contours match. Front-to-back differences for the grip and pouring mouth are intentional.

Verification: C06, C07, P01, P02.

### R09 — Pills remain in a level withdrawn scoop

Status: conversation.

Retain a shallow dish or gentle rise toward the open end so normal level withdrawal does not spill pills. Do not make a completely flat shovel, and do not solve retention by returning to a deep bowl. Capacity and retention must be checked with the intended daily assortment.

Verification: C09, P01, P03.

### R10 — Easy bag entry and pouring

Status: conversation.

The rounded open nose can enter an actual small EZY DOSE zip-top bag far enough to clear the zipper while the grip remains outside. Exterior surfaces must be smooth, without rails, hooks or protrusions that catch the film. Pills leave through the open nose rather than over a sidewall.

Verification: C08, C09, P02.

### R11 — Visible, inspectable daily contents

Status: conversation.

Keep daily scoops open at the top for inspection during sorting, and aim for useful visibility through the closed transparent cover. Preserve a readable identity for each day, including when a scoop is removed. Label style is a design detail; do not cut fragment traps into the pill path.

Verification: C03, C11, C18, P01, P04.

### R12 — Covered permanent storage

Status: conversation.

Provide one transparent rear-hinged lid covering all daily contents for the organizer's permanent home. The closed lid must enclose the entire storage chamber, including the scoop fronts and the hinge area. Use a full front apron, overlapping side edges and a rear backing wall; lift the lid before withdrawing scoops. Allow printed fit clearances without claiming an airtight seal. It rotates on a cut-filament axle through printed hinge knuckles and opens without obstructing the working area. Hole fit, knuckle dimensions, opening angle and axle retention are trial-controlled details. Do not infer airtightness, light protection or storage suitability from a render.

Verification: C11, P04, C19, P07.

### R13 — Simple sturdy printed geometry

Status: conversation.

Use substantial walls and well-rounded roots. Avoid thin fins, long snap arms, tiny projecting clips, long inserted tabs and slender support legs. If elevation is needed, favor a continuous body or broad wall supports. Strength must be checked physically as well as by geometry.

Verification: C13, C15, P03, P05, C19, P07.

### R14 — Assembly holds together without glue

Status: conversation.

No glue or metal screws/nuts are required. Prefer simple, short, well-supported printed joints where joints are necessary. Fixed structural parts and the cover attachment must remain seated in use; daily scoops remain intentionally removable. The old clip, divider and spout retention failures are lessons, not mechanisms to copy. A cut length of filament is the user-selected hinge axle; include it in the assembly inventory rather than designing a thin printed axle.

Verification: C10, C11, C12, C13, P03, P05, C19, P07.

### R15 — Rounded edges and aligned interfaces

Status: conversation.

Ease exposed edges, the scoop mouth and grip, and any return-spout outlet. Keep adjoining visible walls flush apart from deliberate assembly clearances. Smooth pill-contact transitions must not conceal fused moving parts. No fragile feather edges or unexplained ledges.

Verification: C07, C08, C13, C17, P02, P05.

### R16 — Plain sweepable outer walls

Status: conversation.

Remove the nonfunctional right-side gutter, decorative inner fence and sculpted channel. Use simple rounded floor-to-wall transitions. Avoid unnecessary recesses where tablets or fragments could lodge. The seven intentional front loading recesses are distinct from the removed side channel.

Verification: C04, C18, P05.

### R17 — Use the available materials

Status: conversation.

Opaque structure and scoops: matte-black PLA. Cover: owned SUNLU transparent PLA. PETG is reserved for parts that actually require flexibility; it is not required for every part. Keep the saved transparency experiments as starting points, not a guaranteed slicer recipe.

Verification: C14, C15, P04, P05.

### R18 — Print on the Prusa MK3S+

Status: conversation.

Every supplied production job fits the 250 × 210 × 210 mm volume in its documented orientation, including brim and support envelopes. Minimize supports, especially in pill paths and mating features. Do not silently scale a part to fit.

Verification: C14, C15, C16.

### R19 — Keep part count and print jobs low

Status: conversation.

Avoid a return to eight production plates. Prefer one fixed body, seven complete scoops and one cover, with cut-filament hinge axle segment(s) listed as nonprinted assembly items. Any other joint pieces must be justified. Distinguish physical part count, nonprinted items and print-job count. A three-job body/scoop-set/clear-cover plan remains a proposal, subject to actual packing; the filament axle does not add a print job.

Verification: C02, C14, C15, C19.

### R20 — Parametric code and modularity

Status: conversation.

Expose day count, scoop dimensions/capacity, bag-entry dimensions, working area, guide depth/shoulders, clearances, wall/edge radii and cover geometry as named parameters. Adapt to other bag sizes and day counts without manual remodels. A 30-day configuration is not required to be one oversized print.

Verification: C06, C08, C14, C16.

### R21 — Respect the accepted footprint

Status: conversation.

Keep the new organizer comparable to the footprint/envelope the user accepted after printing. Historical tray and stand bounds are references, not a proof of the complete assembly envelope. Record the new closed, open-lid and scoop-withdrawal envelopes separately; agree limits before implementation.

Verification: C14, C16, C18.

### R22 — Returning excess pills to the jar

Status: omitted by explicit user request, October 25, 2026.

The user selected “Leave it out” for the corner excess-return spout. Omit it from the scoop organizer. C17 and P06 are not applicable to this revision; keep their definitions as historical context.

Verification: C17, P05, P06.

### R23 — Deliver actual editable and printable artifacts

Status: conversation.

After requirements approval: editable parametric source, separate part STLs, explicitly arranged seven-day print jobs, parameter/assembly/use documentation, and views rendered from that same CAD. Supply small interface/flow trials before another complete print. AI images remain discussion aids, not evidence that CAD fits or moves.

Verification: C01, C03, C14, C18, P01, P02, P03.

### R24 — One approved specification controls the implementation

Status: review process.

This review draft and approved numeric criteria must control the code. Assembly views may not override the chosen standalone scoop. Track changes to geometry and requirements, and report checks as passed, failed, not run or blocked. Missing data and physical tests cannot be recorded as passing.

Verification: C01, C03, C16, C18, P01, P02, P03, P04, P05, P06, C19, P07.

### R25 — Filament axle for the lid hinge

Status: from user.

Use cut filament through aligned holes in interleaved body/lid hinge knuckles as the rotational axle. Start with nominal 1.75 mm filament as an adjustable assumption, then use the actual measured diameter and a tested hole allowance. Give rotating knuckles a clearance fit, substantial rounded roots and an accessible axle insertion path. Deliberately retain the axle against walking out without glue or metal hardware. Select the retention method and number of axle segments during hinge trials; do not silently use a nominal 1.75 mm printed hole or treat a friction fit as proven capture. Extend the bearing knuckles and provide substantial rounded attachment roots; retain the simple cut-filament axle and glue-free assembly.

Verification: C11, C13, C15, C19, P07.

## Fixed and moving parts

| Part | Stays fixed during sorting? | Intended role |
| --- | --- | --- |
| Main floor, plain outer walls and rounded loading guides | Yes | One continuous work area and seven lowered guided entrances |
| Each day's complete scoop | No | Holds one day's pills; slides forward and can leave the station entirely |
| Cover | Rotates open on the rear filament axle | Covers daily contents in home storage |
| Cut-filament axle segment(s) | Retained in the hinge | Separate nonprinted assembly items; allow the lid to rotate |
| Corner excess-return spout | Omitted | Explicit user decision October 25, 2026 |

A smooth pill path does not mean a fused joint. A visible assembly seam and a real clearance are required where a fixed guide hands off to a removable scoop. Drawer front caps alone are not the removable trays.

## Decisions and measurements before geometry is frozen

### D01 — Scoop proportions

**Needed:** Approve numeric boundaries for the selected compact scoop: mouth taper, short nose length, holding depth and internal radii.

**Starting proposal:** Start with mouth width 75–85% of the widest holding area, nose length no more than 25% of usable scoop length, and internal radii at least 3 mm. These are proposed translations of the visual choice, not user-approved dimensions. Also freeze an explicit maximum holding depth; without it, a deep bowl could pass taper-only checks. A usable-length/body-width range of 1.2–1.9 is a further compactness proposal.

### D02 — Guidance and handoff

**Needed:** Choose the guide recess depth, shoulder height/barrier, maximum handoff gap and permissible upward mismatch.

**Starting proposal:** Start trials at 3 mm entrance depression, at least 2 mm lateral shoulder rise, at most 0.5 mm transfer gap and at most 0.2 mm upward mismatch; tune with real pills. No new raised crosswise dam is assumed. Start with at least 4 mm of substantial rounded shoulder width between entries.

### D03 — Supplements and capacity

**Needed:** Measure representative smallest tablet, largest capsule/tablet, and a full high-volume day's assortment. Capture dimensions, counts and approximate mass.

**User input:** Seven pills per day: two large, three medium, two small. Largest approximately 25 × 10 mm. Medium/small dimensions and thickness/mass remain unmeasured. A static witness using declared proxies does not replace the physical assortment trial.

**Starting proposal:** Use those actual shapes as independent geometric probes and the actual mixed assortment in the physical trial; volume alone cannot establish fit or transfer.

### D04 — Actual bag opening

**Needed:** Measure or trial the usable opened bag mouth and the required insertion depth past the zipper.

**Starting proposal:** Define a conservative rigid entry gauge from those measurements. Previous assumptions of 59 mm usable flat zipper width or nominal bag size do not establish a new scoop's fit.

### D05 — Footprint and working area

**Needed:** Agree the new closed body limits and minimum uninterrupted working rectangle. Decide whether the earlier height is only an upper reference.

**Starting proposal:** Use the old stand part's 244 × 168 mm footprint as a starting target and the old tray's 232 × 156 mm bounds as context. The old stand height was 133.2 mm; the new design can be lower. The old corner spout may extend beyond these part bounds.

### D06 — Cover mechanism

**Selected:** The user selected a cut-filament axle through printed hinge holes on 2026-10-25; rear-hinged shared cover retained.

**Remaining details:** Finalize bore allowance, knuckle geometry, axle insertion/access, retention and the open position. The choice between a rear hinge and lift-off lid is resolved in favor of the filament-axle hinge.

**Implementation direction:** Use interleaved rear hinge knuckles, with clearance in rotating lid bores and separately defined axle retention on the fixed side. Two short rear hinge groups are a candidate layout. Test representative black-PLA body and clear-PLA lid knuckles with real filament before freezing hole sizes. No glue, metal pin or thin printed axle is required.

### D07 — Jar-return spout

**Resolved:** User explicitly selected “Leave it out.” R22 is omitted in this revision.

No spout or side gutter is required.

### D08 — Printing and batch strategy

**Needed:** Agree the production-job budget and behavior for counts beyond a seven-day unit.

**Starting proposal:** Target three jobs: black fixed body, a set of black scoops, clear lid. For 14/30 days, use repeated batches or defined modules; do not widen one piece beyond the bed. Any additional job or part needs a stated reason.

### D09 — CAD and numerical policy

**Needed:** Choose the scripted CAD backend, approved tolerances and the precision of continuity/collision claims.

**Starting proposal:** Use a backend that supports the required curves, deterministic exports and inspection sections. Existing OpenSCAD is legacy context, not a mandate. Check exact surfaces when available; label mesh-only approximations and numerical limits explicitly.

The most consequential inputs are the actual pill sizes/daily assortment, actual bag opening, minimum working area and allowed closed envelope. Taper, recess depth and radii can then be reviewed against these rather than guessed from images.

## Historical dimensions and failure evidence

The preserved printed-v20 geometry reports a **232 × 156 × 42 mm tray part** and **244 × 168 × 133.2 mm stand part**. These are individual-part bounds, not a measured full-assembly envelope including the projecting corner spout. The user liked the printed footprint, but reported loose fixed parts, clips, dividers and spout, and later a platform that could tilt.

The legacy report is available at tag printed-v20-baseline, commit c256ff79f31bb944295556cf3a284b0fbecc8f47 in the [local repository](/Users/hyjkim/git/pkb/projects/pill-bagging-tray/repository). The [first-print findings](/Users/hyjkim/git/pkb/projects/pill-bagging-tray/repository/docs/first-print-feedback.md) take precedence over old “pass” flags as evidence of physical performance.

## Earlier mechanisms superseded by this direction

- Mounted bags, bag clips and seven bag-filling necks are replaced by removable daily scoops. Their exact clip/socket designs are not requirements for this redesign.
- Separate divider-insert retention is unnecessary if the rounded guide shoulders are integral. If a separate guide insert is proposed, it inherits the glue-free capture requirement.
- A shared dispensing gate/funnel is not the current workflow.
- Tall bag-clearance legs and exact arch shapes are not required for a desktop scoop organizer. Preserve the general preference for broad continuous support.
- The decorative right-side channel was explicitly removed.
- The earlier jar-return function was explicitly omitted by the user on October 25, 2026.

## Next implementation stage

The overall requirements direction and filament-axle mechanism have been accepted. Resolve the outstanding measurements, define the supported parameter cases and use explicit trial defaults for fit-sensitive geometry. Then implement one complete scoop, a representative multi-day loading/dock segment and the small filament-hinge coupon, with the corresponding deterministic checks. Render that actual geometry and print the small trials before building/exporting another complete station.

The [check definitions](DETERMINISTIC_CHECKS.md) distinguish geometric evidence from physical behavior. The [machine-readable review contract](acceptance-contract.json) carries the same requirement/check IDs and proposed values. The [transparent PLA notes](../reference/transparent-pla-printing-notes.md) remain saved for the lid trials.
