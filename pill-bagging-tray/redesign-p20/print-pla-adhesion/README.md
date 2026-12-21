# P20 PLA tray — adhesion revision, November 14

Prepared for a reprint after the user checks the bed thermistor. **This revised file was uploaded and started November 14 after the user reported a cable adjustment and explicitly authorized retrying with black PLA and the bed clear.** The exact filename, Printing state, and 150°C standby / 65°C bed targets were verified; actual first-layer quality and lasting sensor repair remain unverified. The November 13 print failed with a user-reported MINTEMP BED error and was removed. Its entire lower/front edge had lifted, making scoop insertion difficult. The timing of the lifting relative to the heater shutdown is unknown, so the failed part cannot establish whether the nominal scoop clearance is too tight.

The exact validated P20 body and its placement are preserved: 244 × 200.5 × 42.5 mm, shifted by [3, 4.75, 0] on the 250 × 210 mm MK3S bed. Existing PETG scoops, retention pockets, overflow interface, and lid datums are unchanged. No scaling or clearance changes. `prepare.py` checks the source mesh against the P20 manifest and geometry-check hashes.

Slicer estimate: **29 h 48 min / 375.52 g**. The brim adds about **0.69 g** versus the failed job. The slower first layer accounts for most of the added print time. Normal warmup time is additional; the explicit five-minute dwell is present in the startup G-code.

The released G-code and its preparation record are in [the November 14 print job](../../print-jobs/2026-11-14/README.md). Status: **uploaded and started November 14**, with startup proof in that print-job folder. Actual paths passed review: six full-length front brim passes, all extrusion beads inside the bed, and unchanged overflow support coverage. Installed PrusaSlicer 2.9.7 was used.

## Adhesion settings

| Setting | November 13 | This revision |
| --- | --- | --- |
| Bed, first and subsequent layers | 60°C | 65°C throughout |
| Bed soak after reaching temperature | None | 5 minutes before homing/mesh levelling |
| Nozzle during the bed soak | — | 150°C standby, then 215°C before homing |
| Outer brim | None | 3 mm; zero configured separation |
| First-layer perimeter/infill speed | 20 mm/s | 15 mm/s |
| First-layer acceleration | 800 mm/s² | 500 mm/s² |
| Fan disabled initially | 1 layer | 3 layers |
| Normal fan reached | Layer 4 | Layer 6 |

The zero brim separation is applied with the existing 0.2 mm elephant-foot compensation; that compensation remains enabled. Only a narrow brim fits the nearly full-bed body. The actual extrusion beads, not only centerlines, must pass the bed-bound check before this job is released. The audit also requires several continuous brim passes along the full front edge and coverage at both lower corners.

These are trial adhesion settings, not a guarantee against warping. 65°C is a modest increase over Prusa's standard 60°C PLA bed recommendation. Cooling still reaches the normal 100% setting and bridges retain 100% fan. No broad reduction in PLA cooling, enclosure, altered Live Z, increased extrusion flow, or higher nozzle temperature is introduced.

Other settings remain 0.20 mm layers, 0.4 mm nozzle, 215°C first / 210°C later nozzle, four perimeters and 15% gyroid. The original removable, bed-grown organic supports are restricted to the accessible overflow cradle. No skirt, raft or wipe tower. The usual MK3S front-apron purge line remains.

## Reproduce and inspect

From the scoop-organizer project directory:

```sh
.venv/bin/python redesign-p20/print-pla-adhesion/prepare.py
.venv/bin/python redesign-p20/print-pla-adhesion/slice.py
```

Open `slice-review/P20_FULL_TRAY_BLACK_PLA_BRIM_65C_MK3S.3mf` for the complete editable slicer project. The settings are embedded; verification slices that project without a separate external profile. `validation/slicer.json` records temperatures, cooling commands on the first six layers, startup sequence, actual bead bounds, brim paths, speed, flow, and support coverage against the real P20 underside. Inspect `validation/first-layer-brim.png` and `validation/overflow-support-paths.png` as well.

## Before the next print

Resolve and verify the recurring bed thermistor fault first. A warmer bed setting or brim cannot keep the part adhered after a heater shutdown. Clean the cool steel sheet using the appropriate procedure for its surface, keep fingerprints off the print area, and avoid a direct window/AC draft. Smooth or satin PEI is preferable for PLA. Confirm a consistent first layer across the whole front edge; do not force the PETG scoops into a visibly warped receiver.

After the print has fully cooled, remove the brim and the overflow supports, then check the scoop channels before judging insertion force. Printed flatness and fit remain physical checks.

References: [Prusa PLA guidance](https://help.prusa3d.com/article/pla_2062), [brim settings](https://help.prusa3d.com/article/skirt-and-brim_133969), [initial fan cooling](https://help.prusa3d.com/article/cooling_127569), [warping](https://help.prusa3d.com/article/warping_2011), and [MINTEMP BED](https://help.prusa3d.com/article/mintemp-error-and-mintemp-bed_2169).
