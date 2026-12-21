# Modular removable parts and tunable retention

## November 17 — identical clear-lid repeat

The user requested another lid with transparent PLA still loaded, then explicitly confirmed the finished lid removed and bed clear. The prior lid completed in OctoPrint at 100%, 11:53:10. The exact same audited G-code was reused without geometry, temperature, clarity-setting or brim changes. OctoPrint verified the repeat started with the matching no-brim filename, 1.3KB / 1.2MB, and 150°C standby nozzle / 60°C bed targets. Expected duration is about 12 hours / 123.28 g. First-layer quality remains unobserved because the camera is unavailable. See [repeat print record](../print-jobs/2026-11-17/lid-preflight.json).

## November 15 — matched clear lid

The full matching lid was uploaded, selected and started November 15. OctoPrint verified the exact no-brim clear-PLA filename in Printing state, 1.3KB / 1.2MB, with 150°C nozzle standby and 60°C bed targets for the five-minute bed soak. Physical first-layer quality and eventual optical clarity remain unverified. The existing Raspberry Pi undervoltage notice persists; controller settings were not changed.

OctoPrint reports the November 14 brim/65°C PLA main tray completed at 100%, 29:51:24. The user loaded clear filament and stated readiness for the lid. Physical body flatness and assembly fit are not independently verified. The matching lid is the unchanged P8 full-enclosure design with fifteen alternating hinge segments and one full-width 1.75 mm filament axle; P20's closed-lid clearance check uses this exact lid.

The [clear lid job](../redesign-p20/print-lid/README.md) retains the saved SUNLU PLA trial: 0.30 mm layers, 210°C nozzle / 60°C bed, 100% aligned fill, 15–20 mm/s and fan off through the four viewing-panel layers. A five-minute bed soak and gentler first-layer acceleration are added. No brim/supports/skirt/raft/wipe tower; the full-body brim authorization did not change the user's default no-brim preference. Toolpath and bead-bound checks pass. Slicer estimate: 11 h 45 min / 123.28 g, plus heating and soak. See [the print record](../print-jobs/2026-11-15/lid-preflight.json) for upload/start status.

## November 14 — failed main tray; adhesion revision

**Later November 14:** after reporting a thermistor-cable adjustment, the user confirmed black PLA loaded and the bed clear and explicitly authorized this revised tray print. The audited brim/65°C file was uploaded, selected and started. OctoPrint reported the exact filename in Printing state, 1.4KB / 62.4MB; the saved screenshot shows 150°C nozzle standby and 65°C bed targets for the five-minute bed-soak startup. The existing Raspberry Pi undervoltage notice persists. Lasting sensor repair, first-layer quality and final fit remain unverified. See [startup record and proof](../print-jobs/2026-11-14/tray-preflight.json).

The user reported MINTEMP BED, removed the partial November 13 print, and found the entire lower/front edge had lifted and curled upward. Scoops are difficult to seat in that warped partial body. It is unknown whether warping preceded the heater shutdown; retain the existing geometry and fit until a flat body can be assessed. The user is inspecting the thermistor cable and explicitly authorized a brim and warmer bed, plus other reasonable adhesion improvements. This is an exception for this full PLA tray; it does not change the default no-brim preference for other jobs.

The separately prepared [adhesion revision](../redesign-p20/print-pla-adhesion/README.md) retains the exact P20 body and PETG compatibility. It uses a 65°C bed throughout, a five-minute bed soak with the nozzle held at 150°C, a 3 mm outer brim, a 15 mm/s first layer at 500 mm/s², and fan disabled for three layers with normal cooling reached at layer six. Existing overflow-only organic supports remain. No printer connection, heating, upload or start is part of this adjustment request. Confirm the hardware fault is resolved before another print.

The revised job is sliced and audited: 29 h 48 min / 375.52 g, about 0.69 g extra for the brim. First-layer review confirms continuous coverage across the lifted front edge, both lower corners, and bead bounds fully inside the bed. Geometry/arranged-body hashes match the prior job exactly. See the [November 14 preparation record](../print-jobs/2026-11-14/tray-preflight.json). Nothing was uploaded or started.

## November 13 — full black PLA main tray started

The user confirmed black PLA loaded and the bed clear. OctoPrint reported the previous seven-scoop/overflow PETG job complete at 100%, 11:39:50. The full matched P20 main tray was prepared, sliced, audited, uploaded and started in PLA. It remains the exact validated body, with no CAD geometry change. Slicer estimate: 29 h 6 min / 374.83 g. No brim, skirt, raft or wipe tower; removable bed-grown organic supports are restricted to the accessible overflow cradle. Actual support paths cover the real P20 roof and avoid the low braces. See [print record](../print-jobs/2026-11-13/tray-preflight.json) and [complete PLA project](../redesign-p20/print-pla/README.md).

Printing was verified against the exact PLA filename and 215 C nozzle / 60 C bed heating targets. The existing controller undervoltage notice persists; first-layer quality was not visually observed. The older unprinted standalone P15 PLA receiver is superseded by this full matched receiver/body; do not automatically print that redundant small sample. Full assembly fit and retention still need the user's physical check after this body finishes. The clear lid is a separate later print.

## November 12 — full PETG moving parts printed first

The user wants to retain the currently loaded PETG and print those parts before changing to PLA. Seven full numbered daily scoops and the complete P20 overflow drawer fit on one MK3S plate. The all-PETG job was sliced and audited, then uploaded and started after the user confirmed the plate installed and clear. Slicer estimate: 11 h 39 min / 145.46 g. No brim, skirt, raft, supports or wipe tower. OctoPrint verified Printing with 240 C nozzle / 85 C first-layer bed targets; its camera remains unavailable. See [print record](../print-jobs/2026-11-12/petg-preflight.json) and [PETG production project](../redesign-p20/print-petg/README.md).

The exact daily shape/retention is unchanged except original digits 1–7 in a small high grip region. The overflow uses the latest P20 full relaxed-spring part, not the seated inspection mesh. The user had accepted the existing retention as good enough, but the matching PLA receiver for the last opposed-spring sample remains unprinted. The prepared PLA receiver is deferred. Do not start PLA jobs with PETG loaded, or queue another job on the occupied bed.

## November 3 — blended separator joints and a flush overflow inner wall

[P20](../redesign-p20/README.md) extends P19's six flat separator shelves forward into the existing fixed scoop dividers, with monotone centerlines from the Y66 rim plateau into the Z25 deck. Shared section stations remove the old abrupt joint while preserving the exact daily scoop meshes. Flat ramp tops and the center pill handoff remain.

The overflow mismatch was on the **inside** of the wall: P10's central flare stood about 4.2 mm inward of the main well. The former end-only comparison did not detect it. P20 replaces that flare with a shared actual-well profile across the full closure width and checks the middle as well as both ends. The exterior face and lid rebate retain their datums. The under-deck pocket gains clearance for the new curved wall over its complete outward path; the lower bowl and opposed retention springs remain unchanged below global Z17.4. This is CAD review only; no new print is requested.

## November 3 — level divider shelves, no valley

The user wants the dividers flat, like the earlier layout. [P19](../redesign-p19/README.md) replaces P18's rising/falling ribs with level strips at the 25 mm deck height. The tops stay flat into the deck; the old narrow gutters alongside them are filled with smooth ramp banks. Only the front edge receives a small bevel. The central pill handoff, scoops and other interfaces remain unchanged. No print job is requested.

## November 3 — larger dividers confined to the down ramps

The user's annotated image highlights the fixed ramp separators, rather than the scoop rims. [P18](../redesign-p18/README.md) adds six taller rounded dividers only in that region: nominal 5 mm rise, 6 mm roots, 2.4 mm crests, and smooth front/rear blends. The removable P17 parts and all other body geometry are preserved. This is a CAD review, with no print job.

## November 3 — restore the slimmer scoop appearance

The user disliked P16's bulky appearance and wants the earlier scoop shape. The moving meshes were preserved, but matching the whole fixed divider to the rounded rim made a second rounded surround. [P17](../redesign-p17/README.md) replaces that broad roundover with flat divider tops and a narrow 0.45 mm edge blend. It retains the entry and rim heights, the original removable scoop meshes, retention, and full-height overflow facade. Whole-scoop and assembled views replace reliance on the misleading cutaway. This remains a CAD review, with no print job.

## November 2 — match the fixed surface to the removable scoops

The user accepts retention for now. Their next priority is a flush overflow closure and a continuous tray contour at both the scoop entries and side rims. [P16](../redesign-p16/README.md) preserves the P14 daily and P15 overflow moving meshes and rebuilds the fixed upper dividers and entry ramps around their profiles. It retains narrow running seams and the scoop roundovers. The lower daily catch region and overflow bay remain unchanged.

The P15 short retention samples had different cropped top heights: fixed Z19 versus moving Z15.4 when seated. P16 uses full-height interface previews and checks the finished overflow face against the case, including the lid rebate and interior cove. No new print is requested by this feedback.

## November 2 — daily improved; overflow needs opposed springs

The user reports that P14 improved the normal daily tray, but the overflow still wobbles. Preserve P14 for the daily trays. [P15](../redesign-p15/README.md) changes only the overflow: two integral PETG springs, 0.2 mm running clearance per side, about 0.2 mm vertical travel, a tapered receiver entrance for the wider closure, and thick blind catch pockets on both sides. A smooth local inner-wall reinforcement keeps more than 2.5 mm toward the pill cavity behind the second relief.

The user authorized the next print with the bed clear and explicitly deferred PLA until after work. The current job is one compact PETG overflow sample, approximately 50 minutes / 9.81 g. The matched PLA receiver is prepared separately, approximately 53 minutes / 10.01 g, and must wait until the user loads PLA. No brim or supports in either job. Use the matched P15 receiver to evaluate the new opposed catches; the old receiver has only one pocket. Physical results remain pending.

The PETG-only P15 print was started November 2 and verified in OctoPrint with the correct heating targets. See `../print-jobs/2026-11-02/p15-preflight.json`. The PLA receiver remains unuploaded and unstarted.

## November 1 — confirmed front-to-back play

The printed P12 PLA receivers and PETG sliders retain the parts, but the user confirmed front-to-back wiggle. The CAD permits about 1.61 mm of unloaded outward travel daily and 1.75 mm overflow before catch contact. P13's unprinted vertical/lateral locating-fit trial addresses a different direction and is superseded for this feedback.

[P14](../redesign-p14/README.md) extends the leading catch flank on the PETG part so it remains lightly bent at the closed stop. It retains the printed P12 PLA receivers and original rigid scoops, stops, spring root, relief, peak projection and rear entry ramp. It does not include the P13 guide changes. Geometry and slicing checks pass. The two short PETG samples were uploaded and started November 1 after the user confirmed PETG loaded and the bed clear: approximately 85 minutes and 17.30 g, with no brim or supports. See `../print-jobs/2026-11-01/p14-preflight.json`. Printed pull force, relaxation and physical rattle still need testing.

## October 31 printed feedback

**Material decision now made:** the user accepts either arrangement and is concerned about failure of a separate spring mount. P11 therefore uses one-piece PETG moving parts with integral springs. P11 preserves the P10 overflow contour and the P9 receiver geometry. Two small PETG-only sliders reuse the existing PLA receiver samples, before any full scoop reprint. See [P11 source and test plan](../redesign-p11/README.md). No new print was started by this design revision.

The P9 all-PLA test provided no useful retention. Printing the moving spring parts in PLA was a material-assignment mistake; the user directed the already-running print to finish. Preserve the intended split: PLA receivers, PETG flexible parts, and no brim. Do not repeat the old four-part all-PLA job as the next retention test.

The actual low nominal bump engagement (0.25 mm daily, 0.15 mm overflow) must be revised along with the spring section. The receiver pockets should remain fixed where practical. A larger bump may require intentional seated preload, which must be checked explicitly; do not reuse the old relaxed-seating assertion. The rigid shoulders only limit inward insertion and cannot substitute for a pull-out detent.

The user is choosing between a PLA shell with a captured PETG spring insert and an integral PETG moving part. A simple PLA-on-PETG height change is not the chosen structural solution. P10 currently contains only an overflow contour review (+4 mm low corner and matched case-wall contour), with P9 reference springs explicitly unchanged and no print release. See [P10 notes](../redesign-p10/README.md).

Decision direction, 2026-10-30: design the next main tray with a stable receiver interface for both the seven daily scoops and the overflow drawer. Tune retention and bowl/pouring geometry on replaceable PETG parts. The PLA body should not need changing for each spring or scoop-shape experiment.

This is a proposed interface, pending a small printed receiver/spring test. It is not a claim that the current shape studies or previously printed body already implement it.

## Keep fixed after the interface test

- Bay opening, supported sliding envelope, rails and seating height.
- A rigid closed-position stop independent of the spring, plus the outer closure face.
- Two matching detent pockets, measured from the closed stop. Use local coordinates along insertion, across the bay, and above the support surface for both part families.
- A clear volume around the springs for flexing and release.
- The pill receiving area beneath the fixed handoff/spillway, including spill containment when closed and during filling.
- Closed-lid clearance, complete insertion/removal path, and support for the loaded drawer while extended.

The daily scoops and overflow drawer are separate size families. They share the retention principle; the overflow drawer need not physically fit a daily bay. Different overflow bowl shapes must remain inside its allowed sliding volume and keep its receiving area, closure and docking features. A standalone spoon-shaped form is not automatically a compatible replacement.

## Put the tuning on the removable PETG part

Retain a continuous inner pill-contact wall. Recess the spring into the outside lower wall, with a rounded root and an inward travel stop. Its rounded bump relaxes into the fixed receiver pocket at home. The body guides the bump inward during withdrawal.

Start with fixed bump geometry and tune leaf thickness or free length for light, medium and firm variants. Change these one at a time. Label the variants and swap them among bays so printing tolerances can be distinguished from retention strength. Do not infer pull force from the variant name or CAD alone.

Nominal values from the P8 source: 33.5 mm daily pitch, 29.6 mm scoop width, 0.3 mm running clearance per side. The body web between adjacent running bays is therefore 3.3 mm. Two opposing 0.45 mm receiver recesses leave 2.4 mm nominal material. This arithmetic is a design limit, not a complete wall-thickness check on the exported geometry. The previous overflow-only concept's 0.7 mm pockets must not simply be copied into every daily web.

A candidate common bump projection of 0.55 mm would require nominal inward movement of 0.25 mm in a daily bay and 0.15 mm in the overflow bay (0.4 mm running clearance). With a 0.45 mm pocket, this leaves 0.20 mm and 0.30 mm nominal space beyond the bump when seated. Printed fit and tolerance could consume these gaps; verify relaxation physically before freezing the interface. More available spring travel must be reserved than the nominal movement requires.

## Validation and print sequence

1. Print a short PLA receiver section containing the actual minimum web and two adjacent pockets, plus PETG spring samples. No full tray print is needed for this test.
2. Establish usable clearances and a light/medium/firm spring range. Confirm that the spring returns to rest, the stops prevent damaging deflection, and the pocket prints and releases cleanly.
3. Freeze that tested interface. Update the body once with those receiver pockets and reserved motion volumes.
4. Make the seven daily scoops with a mix of retention variants, and the overflow drawer with the chosen pouring shape. Tune or replace these smaller parts after use.

Before any production export, check the actual meshes for minimum remaining body web and inner scoop wall; relaxed closed seating; insertion/removal including spring deflection; loaded support and tip stability; lid clearance; pill handoff into every permitted receiving shape; and capsule clearance at the pouring opening. The diagonal overflow lip currently has a separate 30.6 mm projected low span study, without a complete matched drawer or flow test.

Compatibility applies within the tested interface and allowed volume. A later request for a larger external envelope or a moved spillway can still require a body revision. Existing printed bodies without the pockets are not implicitly retrofitted by changing the removable parts alone.
