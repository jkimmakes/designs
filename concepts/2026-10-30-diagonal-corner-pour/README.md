# Corrected diagonal corner-pour shape

The previous form mainly lowered the front edge and did not clearly implement the claimed diagonal pour. This revision lowers the +X,+Y corner on **both adjacent walls**, with the other three corners remaining higher. Smooth blends lead into a broad low lip facing 45 degrees to the drawer edges.

![Actual geometry and illustrated tilt](diagonal-corner-pour.png)

The low inner lip spans approximately 30.6 mm perpendicular to the diagonal direction. Its nominal height is 2.2 mm above the central floor; the other three corner rims are nominally 13 mm high. The inner surface remains continuous. The plan footprint stays 62 × 39.2 mm with rounded corners.

The right panel rotates the same mesh by 35 degrees about an axis perpendicular to the diagonal, making the selected corner descend. The jar is a generic illustrative 40 mm opening, not a measured user container. The blue arrow in the top view is an annotation, not a groove or physical component.

`mockup.py` generates the closed standalone mesh; `check_shape.py` checks corner identity, the low lip span, and the tilt direction. `render.py` uses native CAD geometry for both views. These checks do not establish pill flow, jar fit, capacity, complete drawer fit, retention, or printing. Docking and retention are omitted in this shape-only study. All previous versions are preserved, and no printer actions were performed.
