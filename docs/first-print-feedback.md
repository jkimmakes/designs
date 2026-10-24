# First full-print findings — 2026-10-24

The user printed the complete current tray assembly. The overall footprint and envelope are accepted and should be preserved during the fastening redesign.

The geometry and exported files are preserved unchanged by the Git tag `printed-v20-baseline`. This feedback is documentation only; it does not modify the CAD or STLs.

## Observed problems

The assembly requires glue for its components to stay together. Three interfaces were identified as the largest weak points:

| Interface | Observation | User's suggested direction |
| --- | --- | --- |
| Bag clips and their seats | Clips do not stay seated. | Add a ridge on the inside of the clip that keeps it seated. |
| Divider tips and tray platform | Divider walls do not stay in the shallow grooves, and the tips lift away from the platform. | Put holes in the flat platform so the divider tips can insert and remain against its surface. |
| Spout and stand | The spout can fall off; it has no effective retention in the printed assembly. | Add a tab or insertion feature that positively retains the spout. |

The existing digital checks established clearance and idealized geometric obstruction, but did not establish usable physical retention. Treat the reported print behavior as the evidence for the next design. Do not count the existing spout catches or divider ledges as working fastening solutions merely because those checks passed.

No measured dimensions, insertion forces, holding forces, actual filament brands or actual print settings were supplied with this feedback. The previous recommended settings are not a record of what the user printed.

## Constraints for the next iteration

- Preserve the accepted footprint and envelope, continuous sorting platform, seven funnels along one deposition edge, fore-aft bags, vertical clip insertion and floor-level corner return spout.
- Make the assembly hold together without glue or separate fasteners. Inspect the tray/stand interface as well as the three reported problem areas.
- Prefer simple, short and sturdy printed retention features, with rounded roots and eased edges. Avoid thin fingers, long inserted tabs, projecting mounting ears and separate pins, screws or nuts.
- Keep the spout inset with flush wall transitions. One-time installation is acceptable.
- Maintain the existing material split: rigid structure in PLA; flexible components in PETG. Keep parts printable on the Prusa MK3S+ and avoid adding production plates unnecessarily.
- Preserve easy bag insertion, smooth funnel necks, unobstructed pill paths and a surface suitable for sweeping extras back into the jar.
- Export small joint trials for the clip seat, divider/platform engagement and spout latch before requesting another complete print. Document how to insert each part and what physically prevents lift or withdrawal.

## Verification for the next prototype

Retain mesh, clearance, wall-alignment, bed-layout and slicing checks, but add checks for the actual new capture features. Provide section and assembly views that clearly show the ridge, hole, shoulder or undercut doing the retention. Printed trials must establish insertion, seating, resistance to removal and lack of cracking; digital checks alone do not establish holding force or flexibility.

Keep `main` and the baseline tag as the reference. Develop the next design on a separate branch and report any remaining need for physical measurement or testing.
