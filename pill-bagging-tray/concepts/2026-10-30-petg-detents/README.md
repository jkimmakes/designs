# Integral PETG spring detents — concept mockup

Two spring sections are recessed into the lower outside walls of the drawer. Each has a broad rounded root and a rounded bump that engages a shallow pocket in the PLA case. Amber in the illustrations highlights the spring sections; they are fused to the bowl and print as part of the same PETG component. The inner pill surface stays continuous and the pouring end retains 30 mm nominal usable width.

![Mechanism mockup](petg-detent-mockup.png)

The springs are approximately 1.4 mm thick and 6 mm high. A 0.8 mm inward relief leaves room for movement. The bump projects 0.8 mm beyond the nominal drawer wall, with 0.4 mm case running clearance. In the illustrated withdrawal pose the spring tip moves inward by 0.45 mm. At home, the case pocket leaves approximately 0.3 mm beyond the unflexed bump, letting it return to rest. The solid inner wall limits excessive inward movement. The previous rigid tip catch is removed in this case concept.

`mockup.py` builds the native bowl, reliefs, springs and matching case context. The spring/bowl union is one closed connected solid. Geometry checks establish zero interference in the closed state and in one 4 mm withdrawal pose with illustrated flex. The same withdrawal pose without flex intersects the case, demonstrating engagement. The removed reliefs stay outside the 30 mm-wide central pill channel.

This is a mechanism study, not a production release. The elastic shape is illustrative, not a finite-element solution. Full motion/contact, retention and pull force, fatigue, inner-wall thickness, complete drawer union, dimensional tolerance, slicing and printed performance remain to be verified. A small PETG/PLA detent sample should establish stiffness and clearance before full printing. No print files were sent to a printer; no brim, supports or printer settings were selected.

The previous P8 design and both earlier shape mockups remain unchanged. The full organizer's exterior envelope is retained in the context mesh; only the former catch and two local recesses change. `geometry-check.json` records the limited checks and source hashes. The highlighted STL meshes are inspection aids, not separate printable components.
