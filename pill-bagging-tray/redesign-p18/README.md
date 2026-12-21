# P18 — larger dividers between the down ramps

The November 3 annotated image requests larger separators in the fixed down-ramp section. This revision adds six integrated dividers between the seven ramps. The P17 removable daily scoops, their surrounding rims, retention, overflow drawer and exterior remain unchanged.

Each divider rises nominally **5 mm above the ramp**, with a **6 mm base** and **2.4 mm flat crest**. Cosine-shaped shoulders round the sides into the ramp. The front blends in over 4.5 mm; the rear blends back into the sorting deck over 6 mm. The ends sink into the existing surface rather than forming projecting tips. Roots overlap solid material in the existing body. The clear space between adjacent bases is **27.5 mm**, compared with the user's approximately 25 mm largest pill. The existing narrower scoop nose is unchanged.

The editable `config.json` exposes the height, base/top widths, blend lengths and root overlap under `ramp_dividers`. `build.py` adds the dividers to the preserved P17 body. It imports the earlier surface construction only to form the rounded ribs; it does not rebuild the existing body. The input hashes are recorded in `manifest.json`.

`exports/body_PLA_REVIEW.stl` is the updated full body. The moving-part and overflow inspection meshes in `exports/` are exact copies of P17. Assembly and two close views of the ramps are in `renders/`. This is a CAD review, with no slicing, upload or print job.

Rebuild from the organizer folder using `.venv/bin/python redesign-p18/build.py`, then `check_geometry.py`, `check_ramps.py` and `render.py` in this directory. The geometry report retains the seated fit, lid clearance, entry/side-rim heights, overflow alignment and withdrawal-clearance checks. The additional ramp report verifies six dividers, additive-only changes inside the requested region, solid support beneath every root, measured height and lane width. Physical pill sweeping and printing this body remain untested.

Keep PLA for the body, PETG for integral spring parts, and no brim.
