# P20 print settings and observed results

The seven-scoop organizer uses a Prusa MK3S+ with a 0.4 mm nozzle. Use PLA for the rigid base, PETG for the scoops and overflow drawer with integral springs, and transparent PLA for the enclosing lid.

## Wide black-PLA base

The first full base attempt failed with MINTEMP BED and a curled lower/front edge. Scoops were difficult to insert into the warped receiver. The time of lifting relative to the heater shutdown was not observed.

After a user-reported thermistor-cable adjustment, an identical-geometry retry completed in OctoPrint at 100%, 29:51:24. The successful job used the following adhesion changes together; they were not tested independently.

| Setting | Failed attempt | Completed retry |
| --- | --- | --- |
| Bed temperature throughout | 60°C | 65°C |
| Bed soak before homing/levelling | None | 5 minutes at target; nozzle at 150°C standby |
| Outer brim | None | 3 mm, zero configured separation |
| First-layer speed | 20 mm/s | 15 mm/s |
| First-layer acceleration | 800 mm/s² | 500 mm/s² |
| Fan off initially | 1 layer | 3 layers |
| Normal cooling reached | Layer 4 | Layer 6 |

Other settings: 0.20 mm layers, four perimeters, 15% gyroid, 215°C first / 210°C later nozzle, existing elephant-foot compensation, and removable organic supports restricted to the overflow cradle. No skirt, raft or wipe tower. The brim adds about 0.69 g to the estimated 375.52 g total.

The base is 244 × 200.5 mm. A wider ordinary brim does not fit the available bed margin. Actual bead extents, including the 3 mm brim, were checked within the 250 × 210 mm bed; six passes cover the entire front edge and both corners. The minimum X margin is 0.539 mm. Do not shrink the model to fit a wider brim, since that changes its interfaces.

The [editable base project](../redesign-p20/print-pla-adhesion/slice-review/P20_FULL_TRAY_BLACK_PLA_BRIM_65C_MK3S.3mf), [profile](../redesign-p20/print-pla-adhesion/print-settings/MK3S_BLACK_PLA_TARGETED_SUPPORTS_BRIM_65C.ini) and [path audit](../redesign-p20/print-pla-adhesion/validation/slicer.json) preserve the actual setup. A repeat was started November 18 with black PLA and a clear bed; it is not recorded as completed yet.

## Clear lid

The full enclosing lid uses 210°C nozzle / 60°C bed, 0.30 mm layers, nominal 0.50 mm lines, 100% aligned rectilinear fill, nominal 100% flow and 15–20 mm/s printing. The fan is off for the first four viewing-panel layers; reduced normal cooling returns for the walls and hinge. The five-minute bed soak is retained. No brim, supports, skirt, raft or wipe tower.

Two identical lid jobs completed in OctoPrint at 11:53:10 and 11:53:50. Actual clarity, first-layer finish and hinge fit were not measured remotely. [Editable lid project](../redesign-p20/print-lid/slice-review/P20_MATCHING_LID_CLEAR_PLA_NO_BRIM_MK3S.3mf).

## Limits of these results

Completion does not measure flatness or prove permanent sensor repair. The exact cable adjustment was not documented. A warmer-bed setting and brim do not repair a thermistor fault; follow [Prusa's MINTEMP BED diagnostic guidance](https://help.prusa3d.com/article/mintemp-error-and-mintemp-bed_2169) if it returns. Do not disable thermal protection. Prusa also provides [general warping guidance](https://help.prusa3d.com/article/warping_2011).

Assess fit after the body cools and brim/support debris is removed. The nominal scoop dimensions were preserved instead of being loosened to fit a distorted body. The brim exception is for this wide base; the default preference for other parts remains no brim unless requested.
