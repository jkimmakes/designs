# Matching clear PLA lid for the P20 organizer

This is the unchanged P8 enclosure lid used in the P20 assembly checks, with the stronger near-continuous rear hinge. It is not the shorter P3 lid printed October 27. The closed-lid overlap check against the P20 body passes. The lid source and original print layout are verified against their saved hashes; no scaling or geometry change is made for this print.

The broad outer face prints against the bed. One connected part fits the 250 × 210 mm MK3S plate in the original audited orientation, with no brim, supports, skirt, raft or wipe tower. The existing first-layer elephant-foot compensation remains enabled. Assembly uses one 1.75 mm filament axle: roughly 235.2 mm before forming the end heads, 229.2 mm between finished heads. Actual hinge fit remains a physical check.

## Clear PLA settings

The saved SUNLU transparent PLA trial is retained: 210°C nozzle, 60°C bed throughout, 0.30 mm layers with a 0.4 mm nozzle, 0.50 mm nominal extrusion width, and 100% aligned rectilinear fill including the top and bottom. Long viewing-panel lines print at 15 mm/s on the first layer and 20 mm/s thereafter. The first four layers, through 1.2 mm, have the part fan off. Cooling returns for the structural walls and hinge, with the existing 30–50% normal fan and 100% bridge override. Nominal flow is 100%, without an uncalibrated over-extrusion multiplier.

The startup adds a five-minute soak after the bed reaches 60°C, with the nozzle at 150°C standby before heating to 210°C. First-layer acceleration is reduced to 500 mm/s². This keeps the transparent filament's saved bed temperature rather than carrying over the black tray's 65°C/brim exception.

SUNLU's [transparent PLA guidance](https://uk.store.sunlu.com/blogs/3d-printing-guide/neon-transparent-pla-print-settings-project-ideas) lists 200–210°C for lower speeds and a 50–60°C heated bed. [Prusa's transparent-print experiments](https://blog.prusa3d.com/3d-printed-lens-and-other-transparent-objects_31231/) discuss reducing internal voids with dense fill, but their material-specific flow/layer settings are not a calibration for this spool. The existing project [printing notes](../../redesign/reference/transparent-pla-printing-notes.md) remain applicable. Optical clarity, filament dryness and bed surface finish are physical variables; glass-like transparency is not guaranteed.

## Reproduce and verify

From the organizer directory, run `.venv/bin/python redesign-p20/print-lid/prepare.py`. The complete editable project is `slice-review/P20_MATCHING_LID_CLEAR_PLA_NO_BRIM_MK3S.3mf`. Its settings are embedded, and it is sliced without an external profile during verification.

`validation/slicer.json` records source/project/G-code hashes, material and temperature settings, startup order, no-brim/support settings, actual bead bounds and flow. It also checks the actual long infill lines on all four viewing-panel layers: parallel, solid-fill settings, correct speed and zero fan. `validation/viewing-panel-toolpaths.png` is the reviewed panel preview.

Slicer estimate: **11 h 45 min / 123.28 g**. Allow additional time for heating and the five-minute bed soak. The user reported clear PLA loaded and readiness to print on November 15. See [the print record](../../print-jobs/2026-11-15/lid-preflight.json) for current upload/start status.
