# Rounded-point overflow drawer — shape study

Native CAD mockup for review, separate from the checked P8 design. The broad receiving basin narrows symmetrically into a short, open, rounded pouring point. The existing outer drawer wall and organizer provide scale and context. Daily scoops are unchanged.

![Shape mockup](rounded-point-overflow-mockup.png)

The interior has a broad, nearly flat center with continuous curved sides and rear cove. Sidewalls descend toward the pouring end. The interior ridge across the previous nose is omitted in this study. Retention beneath the tip still needs engineering; the old P8 case is shown only as context, and its existing catch is not approved for the revised nose.

The concept stays within the previous 62 × 39.2 mm drawer plan envelope. The pouring point ends in a 6 mm wide, rounded lip. Sidewalls blend down into the floor before that point, so this is an open pouring surface rather than a narrow funnel throat. Pills can extend over its sides during pouring. Large-capsule transfer and pouring into a particular jar are not established; the jar opening remains unmeasured.

These are visual review files, not replacement print plates. No slicing, production release, printer upload or printing was performed. Fit, release, retention and flow require validation after the shape is agreed.

`mockup.py` generates the native bowl (checked as one closed solid), and `concept.scad` displays it together with the existing P8 drawer wall. This is a visual assembly, without a finalized union or printable drawer export. `render.py` renders native OpenSCAD views and lays out their geometry in a review sheet. Original P8 files are unchanged.
