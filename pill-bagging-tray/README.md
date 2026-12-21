# Seven-day scoop organizer

A pill/supplement sorting tray with seven removable scoop drawers, a left-side overflow drawer and an enclosing transparent lid. Sort on the broad recessed deck, sweep each day's assortment down a rounded entrance, then leave it in its drawer or remove the scoop to fill a small zip-top bag. A 1.75 mm filament axle runs across the rear piano hinge.

![Current P20 assembly](redesign-p20/renders/assembly.png)

The current prototype is **P20**. It preserves the accepted scoop shape, uses opposed PETG retention springs on the overflow drawer, joins the flat ramp separators to the fixed scoop dividers, and matches the overflow wall to the main well. Base geometry is 244 × 200.5 × 42.5 mm, within a Prusa MK3S+ bed. This is the seven-day configuration; count or envelope changes require rechecking the interfaces and bed layout.

## Files to print

Open the complete PrusaSlicer projects to retain orientation, material settings and the base's targeted support enforcer. They were sliced and audited on an MK3S+ with a 0.4 mm nozzle.

| Job | Material | Ready project | Estimate |
| --- | --- | --- | --- |
| Main base | Black PLA | [Base with adhesion improvements](redesign-p20/print-pla-adhesion/slice-review/P20_FULL_TRAY_BLACK_PLA_BRIM_65C_MK3S.3mf) | 29 h 48 min / 376 g |
| Seven numbered scoops and overflow drawer | PETG | [Full moving-parts bed](redesign-p20/print-petg/slice-review/P20_7_SCOOPS_AND_OVERFLOW_PETG_NO_BRIM_MK3S.3mf) | 11 h 39 min / 145 g |
| Enclosing lid | Transparent PLA | [Clear lid](redesign-p20/print-lid/slice-review/P20_MATCHING_LID_CLEAR_PLA_NO_BRIM_MK3S.3mf) | About 12 h / 123 g |

The base uses **a 3 mm outer brim and 65°C bed throughout**, a five-minute bed soak, and a slower first layer. Removable organic supports are restricted to the accessible underside of the overflow cradle. The PETG bed and clear lid use **no brim**; the lid needs no supports. Do not print the integral spring parts in PLA. G-code and local printer screenshots are kept out of this repository; review/re-slice the projects for your own machine.

Current STL exports:

- [Main base](redesign-p20/exports/body_PLA_REVIEW.stl), printed upright.
- [Numbered PETG parts](redesign-p20/print-petg/parts/) and [combined PETG bed](redesign-p20/print-petg/P20_7_SCOOPS_AND_OVERFLOW_PETG_NO_BRIM.stl).
- [Lid in print orientation](redesign-p8/production-preview/03_lid_CLEAR_PLA.stl), with its broad outer face against the bed. The P8 lid is unchanged and is the lid used by the P20 fit checks.

The current base filename retains its development suffix `REVIEW`; use the project above for its supports. Files named `seated`, `surround`, `INSPECTION`, or `REFERENCE_NOT_FOR_CURRENT_PRINT` are diagnostics, not replacement print beds. Earlier revisions and their source inputs remain available for the design history.

## Assembly and use

Let the prints cool. Remove the base brim and overflow supports, clear the slide paths, and seat the seven PETG scoops and the overflow drawer. Fit the lid's alternating barrels to the base and feed one piece of 1.75 mm filament through them: about 235 mm rough length, 229.2 mm between the finished axle heads. The model uses printed retention and a filament axle, with no glue or separate metal fasteners. Printed insertion force and long-term spring behavior still require physical assessment.

Use the recessed deck to sort and direct supplements into the individual scoops. Remove a scoop to load a bag or use it as the daily container. The left overflow drawer collects extras for return to the source container. Close the enclosing lid for storage; the seams and hinge are not an airtight seal.

## Editable design and validation

[P20 parameters and source](redesign-p20/) define the flat divider transitions and flush overflow wall. Earlier `redesign-p*` modules and their mesh inputs are retained because the current parametric source builds on them. [Design notes](design-notes/modular-drawer-interface.md) record accepted geometry and retention decisions. The earlier bag-funnel design is preserved in [the legacy README](README-legacy-v20.md).

Install the Python packages in `requirements-organizer.txt` into a virtual environment. CAD export additionally uses OpenSCAD; slicing uses PrusaSlicer. The checked-in scripts retain the Mac executable paths used during development, so adjust those for another installation. P20 geometry can be regenerated with `redesign-p20/build.py` and checked with `redesign-p20/check_geometry.py`; render with `redesign-p20/render.py`. The supplied source inputs must be kept alongside those modules. Saved manifests contain the development machine's provenance paths; regenerate them when rebuilding elsewhere.

Print preparation and actual-path checks live under:

- [Base](redesign-p20/print-pla-adhesion/): `prepare.py`, then `slice.py`.
- [PETG parts](redesign-p20/print-petg/): `prepare.py`, then `slice.py`.
- [Clear lid](redesign-p20/print-lid/): `prepare.py`.

These checks cover source/export hashes, closed meshes, seating and withdrawal, closed-lid clearance, actual extrusion bounds including the brim, cooling commands, and targeted support coverage. They do not measure printed flatness, insertion force, fatigue, pill flow or optical clarity.

## Print experience

The first full base attempt failed with MINTEMP BED and a curled lower/front edge. After a user-reported thermistor-cable adjustment and the adhesion changes, an identical base completed in 29:51:24. Two clear lids completed in about 11 h 53 min each. A second base was started November 18 with the same successful settings; its outcome is pending. [Settings, evidence and limitations](docs/prusa-printing-notes.md).

[Roy's Pill Sort Tray](https://www.printables.com/model/1013906-pill-sort-tray) inspired the broad working surface and sweeping workflow; this organizer uses fresh geometry.
