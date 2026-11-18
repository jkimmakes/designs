# P10 — printed feedback and overflow contour review

**Superseded for retention by [P11](../redesign-p11/README.md):** the material choice is now one-piece PETG moving parts. P10 remains the preserved overflow-contour review; its old reference springs are not the revised printable design.

This folder preserves the feedback from the October 30 P9 print and the next overflow contour study. **It is not a print release.** No G-code is provided or uploaded. The P9 springs remain in the review mesh only to check the existing envelope; they have not been relabeled as improved retention.

## What the physical print established

User feedback, October 31, 2026:

- The existing detents and springs provide no useful retention. The engagement and spring sections appear undersized.
- The overflow scoop capacity is reasonable; preserve its footprint.
- Raise the lowered pouring-corner contour by 3–5 mm to retain pills better.
- The overflow closure should form a smooth interface with the surrounding case wall.
- Explore PETG lower spring parts with a PLA upper shell to match the visible finish.

The all-PLA P9 print was a material-assignment mistake. The intended material split was PLA receivers and PETG flexible parts. The print was allowed to finish at the user's direction. It is useful physical fit feedback, but does not establish PETG force or fatigue performance. A further print must explicitly distinguish the actual loaded material from each part's assigned material. Preserve the user's **no-brim** requirement.

## Geometry changed for this review

The nominal low rim is now 6.2 mm above the 2.4 mm bowl floor, up from 2.2 mm. The 4 mm increase blends into the unchanged 13 mm side contour. It preserves the rounded, diagonal pouring corner and the existing 62 × 39.2 mm bowl footprint.

The closure face's interior now blends into the case's 6 mm cove at both ends. The previous straight inner flare projected up to about 4.19 mm beyond the neighbor's contour. The new measured maximum residual across 110 seam-section samples is 0.030 mm. The outside face and upper rebate share the case datums; the visible lateral running seam is reduced from 0.35 mm to 0.25 mm per side. This remains a necessary sliding clearance, not a zero-gap or sealed interface. The existing lower rail/seat geometry is retained.

![Closed contour review](renders/closed.png)

![Raised pouring corner](renders/removed.png)

## Retention and materials: decision still open

The existing 0.55 mm bump exceeds nominal clearance by just 0.25 mm in the daily bay and 0.15 mm in the overflow bay. The rigid shoulders are closed-position stops: increasing those shoulders alone cannot provide pull-out retention. A stronger spring needs meaningful detent engagement and enough relief for its entire deflection, while retaining the pill-contact wall.

The fixed P9 receiver pockets should stay unchanged where practical, so tuning happens on small replaceable parts. Candidate dimensions in `config.json` are **unimplemented starting points**, not established force targets. In particular, a 0.95 mm projection would exceed the closed pocket envelope and require intentional spring preload; it cannot simply replace the old bump and be treated as a relaxed fit. A new design must check the preloaded shape, mounting, insertion path, remaining walls, roof clearance and actual PETG pull feel.

Material choices presented to the user:

1. PLA visible shell with a hidden, mechanically captured, replaceable PETG spring insert. This matches the PLA finish and reduces material used to tune springs, at the cost of an extra part and a mounting interface.
2. One-piece PETG scoop and spring. This keeps assembly simple; its visible finish will be PETG.

A plain height-based PETG-to-PLA layer change is not a dependable structural joint. [Prusa documents PLA/PETG as a poorly bonding pair used for separable supports](https://pro.prusa3d.com/guides/multi-material-printing/). A mixed-material structural part would need mechanical interlocking. Separate captured parts avoid depending on adhesion and avoid repeated material changes on the MK3S+.

## Checks and reproducibility

From the organizer root:

```sh
.venv/bin/python redesign-p10/build_review.py
.venv/bin/python redesign-p10/check_review.py
.venv/bin/python redesign-p10/render_review.py
```

`validation/contour-review.json` records closed positive connected solids; zero closed-position body/lid overlap; measured outer and inner seam profiles; an explicit negative control against the old mismatched flare; the actual loft's corner-height increase; and twelve sampled removal positions with the old P9 springs compressed 0.2 mm. These are contour checks only. They do not establish a continuous release path, spring force, fatigue, printing support requirements or loaded pouring reliability for a new retention design. Renders import the actual exported meshes.

The two source files preserve the established P9 interface functions as dependencies. The P8 and P9 exports are unchanged. No full tray or receiver reprint has been requested by this contour review.
