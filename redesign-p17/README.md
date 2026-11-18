# P17 — restore the scoop appearance

November 3 feedback: the P16 rendering made the scoops look bulky and unlike the earlier design. The removable scoop meshes were unchanged, but P16 gave their fixed surrounds broad matching rounded tops. Together those surfaces read as a second swollen rim. That visual change was excessive.

This correction restores broad, flat divider tops with only a narrow 0.45 mm blend at their edges. It keeps the existing scoop bowl, taper and pouring nose exactly as before. The fixed surfaces still follow the rim heights and meet the entry profile, but no longer duplicate a whole rounded scoop rim across each divider. The full-height overflow face and retention geometry remain.

The review includes a whole, isolated scoop and a complete assembly; these make the preserved removable part easier to judge than the previous cutaway. The representative scoop retains its source's day-4 marking. This folder is a CAD review and contains no print job.

Source: `config.json`, `build.py`, with the P16 surface construction retained as an explicit dependency. Actual meshes are in `exports/`, renders in `renders/`, and independent geometry measurements in `validation/geometry.json`. Rebuild from the organizer folder with `.venv/bin/python redesign-p17/build.py`, then `check_geometry.py` and `render.py` in that folder.

Geometry checks verify the lower retention region against the preserved baseline, all seven seated scoops, the lid, overflow alignment, entry and rim matching, and withdrawal past the added body surfaces. Physical sweeping and printed finish remain untested for the revised body. Keep PLA for the body, PETG for integral spring parts, and no brim.
