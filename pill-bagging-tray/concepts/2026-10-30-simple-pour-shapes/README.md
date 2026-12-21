# Simpler overflow scoop — form comparison

Two native CAD form studies respond to the request for a spoon-like shape or pouring over a corner. Both have a continuous curved interior, a rounded rim, and a flat outside base. They are shown without the tall docking panel and exposed mechanism detail to isolate the requested form. These are standalone shape proposals, not assembled drawer replacements.

![Comparison](simple-pour-shapes.png)

The pointed shape narrows toward a short rounded aiming edge. The broad shape keeps a rounded rectangular plan and a low pouring corner. The latter is the preferred direction for large pills lying sideways, but controlled pouring still depends on the container opening and how the scoop is tilted. A point directs the stream; it does not establish passage for an inch-long capsule. Neither proposal is capsule-flow qualified.

`mockup.py` generates the closed single-component meshes. `concept.scad` and `render.py` generate actual geometry views. `shape-check.json` records basic solid integrity and dimensions only. Docking, retention, full case fit, detailed clearance, usable capacity and printability require further work. Previous models remain unchanged; no production plate or printer operation is part of this study.
