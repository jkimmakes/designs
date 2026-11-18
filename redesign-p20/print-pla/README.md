# Full P20 PLA main tray

**November 14 outcome:** the user reported MINTEMP BED, removed the failed print, and observed the entire lower/front edge curled upward with difficult scoop insertion. Warping may have preceded or followed the heater shutdown; this does not establish a nominal fit defect. Preserve this folder as the original no-brim job. The separately prepared [adhesion revision](../print-pla-adhesion/README.md) adds the now-requested brim and warmer bed; do not repeat this original file as the default next print.

This plate contains the entire P20 body in its normal upright orientation, centered on the MK3S bed. Use black PLA. It matches the seven full P20 PETG daily scoops and full overflow drawer printed first.

Estimated 29 h 6 min / 374.83 g. 0.20 mm layers, four perimeters, 15% gyroid, 215 C first layer / 210 C later nozzle, 60 C bed. No brim, skirt, raft or wipe tower. Removable organic supports grow from the bed through the open overflow cradle; global automatic supports are disabled.

`prepare.py` preserves the validated body, arranges it at [3,4.75,0] and adds a support-enforcer volume only under the overflow roof. `slice.py` embeds the PLA/support settings in the complete 3MF and audits the resulting G-code without a separate external profile. It checks object identity, material, temperatures, no-brim settings, extrusion bounds, volumetric flow and actual support placement against the P20 body, including its low cradle braces.

Open `slice-review/P20_FULL_TRAY_BLACK_PLA_NO_BRIM_MK3S.3mf` for the complete project. The support-path preview is `validation/overflow-support-paths.png`. Current print status and start proof are in `../../print-jobs/2026-11-13/tray-preflight.json`.

After printing, remove the tree supports through the open underside and drawer opening, then check the slide path before forcing a drawer into place. Printed fit and support removal remain physical checks.
