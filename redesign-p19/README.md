# P19 — flat dividers, no valley

The dividers between the down ramps are level shelves at the sorting deck's 25 mm height. They no longer follow the ramp slope or rise and fall along their length. The seven ramps descend between them, like the earlier flat-divider layout.

Each shelf has a 6 mm flat top and a small 0.4 mm bevel at its front edge. The rear meets the deck at full height, with no notch or trough at the joint. The ramp banks rise smoothly from their flat centers to the shelves, filling the old narrow side gutters. The flat central pill handoff and the removable scoops, retention, lid and overflow drawer remain unchanged.

Editable dimensions are under `flat_dividers` in `config.json`. `build.py` replaces the fixed guide surface on the preserved P17 body, removing P18's rising/falling rounded ribs and filling the low grooves beside them. `exports/body_PLA_REVIEW.stl` is the new full body; the other exports are unchanged moving-part and overflow review meshes. The build records its dependencies and output hashes in `manifest.json`.

`check_geometry.py` measures flatness on the actual exported shelves, checks their joint with the deck and verifies that the ramp banks rise monotonically without side gutters. The P18 profile is a negative control. It also checks closed solids, unchanged moving parts and body envelope, changes confined to the fixed guide region, the central pill handoff, buried roots, seated fit, lid clearance and separation from the full outward scoop path. Physical sweeping remains untested. No print job is included.

Regenerate from the organizer folder using `.venv/bin/python redesign-p19/build.py`, then `check_geometry.py` and `render.py` in this folder. Body material remains PLA, integral spring parts PETG, with no brim.
