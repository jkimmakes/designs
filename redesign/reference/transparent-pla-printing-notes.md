# Transparent PLA lid: printing notes

Recorded October 25, 2026 for the pill-bagging-tray project.

## Material and intent

Owned material: SUNLU transparent PLA, [Amazon ASIN B07ZNG4L9P](https://www.amazon.com/dp/B07ZNG4L9P). The goal is enough visibility to inspect filled day scoops through a cover. Optical clarity shown in concept images is a design target, not a measured printing result.

The user's [reference video](https://www.youtube.com/watch?v=u6_MopcjhBw) describes PETG settings. General ideas may inform experiments, but its temperatures, flow and cooling are not a validated SUNLU PLA profile. Follow the actual spool's limits.

## Findings to retain

- Keep the viewing area thin and geometrically simple. Put stiffness in a substantial perimeter rim and hinge regions, rather than making the entire window thick. SUNLU says thickness, perimeter count and infill affect transparency.
- SUNLU recommends drying at 50 °C for moisture symptoms such as popping, bubbles or uneven extrusion. Use controlled drying appropriate to the spool. Fillamentum's separate clear PLA guide suggests approximately four hours at 50 °C; this duration is not a SUNLU-specific validated setting.
- Do not assume the finest layer height is the clearest. Fillamentum suggests 0.2–0.3 mm layers for clarity in its PLA, while Prusa's older dense-print experiments used 0.05 mm layers. Those methods and materials differ; compare samples.
- Try slow, consistent extrusion and tune nozzle temperature within the spool's stated range. Calibrate flow rather than importing another material's over-extrusion multiplier.
- For a flat viewing panel, try fully solid rectilinear toolpaths without internal voids or a sparse infill lattice. Inspect the actual slicer preview, including top and bottom patterns. This is a proposed approach to minimizing scattering interfaces, not a universal rule for all transparent objects.
- Keep supports and decorative ribs off viewing faces. A smooth bed face and careful mechanical finishing may help surface clarity. No coating or solvent process has been selected for this supplement organizer.
- Evaluate cooling separately on flat window samples before applying changes to structural rims, hinges or overhangs.

## Proposed sample sequence

These trials have not been printed or validated.

1. On the existing Prusa MK3S+ setup, print 30 × 30 mm solid window samples at 0.8, 1.2 and 1.6 mm thickness. Hold other settings fixed.
2. With a 0.4 mm nozzle, compare 0.2 and 0.28 mm layers at a chosen thickness that slices sensibly at both heights.
3. Test slow, consistent speeds, then small temperature steps within spool limits, then cooling and calibrated flow. Change one variable at a time.
4. Check the samples over actual supplements and day numbers at the intended lid-to-content distance in ordinary room lighting.
5. Choose a viewing panel thickness with a sturdy rim after checking visibility, handling and flatness. The thinnest sample is not automatically suitable for the complete lid.

## Sources

- [SUNLU: Neon and Transparent PLA](https://uk.store.sunlu.com/blogs/3d-printing-guide/neon-transparent-pla-print-settings-project-ideas)
- [Fillamentum: PLA Crystal Clear printing guide, updated August 2024](https://fillamentum.com/wp-content/uploads/2025/08/3D_PRINTING_GUIDE_PLA_CRYSTAL_CLEAR_8_2024.pdf) — settings are for Fillamentum's material.
- [Prusa: 3D printed lenses and other cool transparent objects](https://blog.prusa3d.com/3d-printed-lens-and-other-transparent-objects_31231/) — settings are material specific.

## Current concept preferences

Opaque body and scoop drawers: matte black, matching the user's available filament. Shared cover: transparent PLA. Preserve one broad continuous sorting floor and seven directly visible day scoops. Provide rounded downhill entrances from the sorting floor into the scoop mouths. Each bowl should be centered and symmetric left to right, with one smooth floor and a low open mouth opposite the numbered grip.
