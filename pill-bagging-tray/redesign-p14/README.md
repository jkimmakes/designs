# P14 — take up front-to-back play

The user confirmed that both printed P12 samples **stay retained but move front to back**. P12 permits 1.608 mm of unloaded outward movement in the daily receiver and 1.753 mm in the overflow receiver before the catch starts resisting. P14 targets that axial gap.

**November 2 physical feedback:** the daily tray feels better; the overflow remains wobbly. Preserve the daily version. P15 prepares the overflow with two opposed springs and tighter clearances in a new matching PLA receiver; the PETG sample is printed separately before the later PLA job.

**The two P14 PETG test samples were uploaded and started November 1**, after the user confirmed PETG loaded and the bed clear. See `../print-jobs/2026-11-01/p14-preflight.json` for verified status and screenshot evidence. Printed fit results are pending. Reuse the printed P12 PLA receivers. P13's taller shoulders and rear guide pads addressed other directions of motion and are not included here.

## Design change

The leading flank of each PETG catch extends toward the opening, so it contacts the front edge of the existing receiver window while fully seated. A small amount of spring bending remains in the seated position, biasing the removable part toward its rigid closed-position stop.

The daily flank starts at local U=24 instead of 27 mm; the overflow flank starts at 23 instead of 27 mm, before its existing -4 mm family offset. The peak location and projection, rear entry ramp, root, leaf thickness, relief, rigid scoop geometry and stops retain the P12 construction. The daily and overflow roots remain 2 mm thick, tapering to 1.5 mm at the tip, with the existing rounded transitions. No separate fastener or spring insert is added.

Extending this flank keeps the maximum modeled sliding bend near P12's value while taking up the closed gap. It also changes the release ramp, so actual pull force and feel require a physical test. The elastic compliance itself will still allow some movement under applied force.

| Nominal geometry check | Daily | Overflow |
|---|---:|---:|
| P12 free outward travel before catch contact | 1.608 mm | 1.753 mm |
| P14 centered seated bend at the load station | 0.323 mm | 0.460 mm |
| Seated bend across tested nominal side offsets | 0.208–0.438 mm | 0.184–0.736 mm |
| P14 prescribed sliding bend | 1.409 mm | 1.409 mm |
| Minimum sampled closed catch engagement | 0.861 mm | 0.687 mm |

The new design has no unloaded axial gap in the tested nominal seated positions: outward movement at 0.02, 0.05, 0.10, 0.25, 0.50 and 1 mm requires increasing spring bending. These are geometric checks, not measured forces or printed tolerances. An interference witness at the greatest nominal lateral separation also checks that an undeformed flank cannot float freely in the window over the nominal seated height range. A complete coupled rocking/contact-force simulation is not provided.

The comparison image in `renders/axial_contact_comparison.png` is made from actual mesh sections. The revised spring is shown in an imposed bent seated pose. Unstrained print meshes intentionally overlap the receiver at the leading flank until the PETG spring bends during insertion.

## Prepared PETG trial

Use the two short samples, rather than reprinting the full organizer:

- `exports/daily_slider_PETG.stl`
- `exports/overflow_slider_PETG.stl`
- Arranged model plate: `fit-prints/02_P14_AXIAL_PLAY_ONLY_PETG_NO_BRIM.3mf`
- Complete project: `slice-review/02_P14_AXIAL_PLAY_ONLY_PETG_NO_BRIM_MK3S.3mf`
- Matching G-code is beside the complete project.

The complete project contains verified embedded settings: MK3S/MK3S+, 0.4 mm nozzle, 0.20 mm layers, four perimeters, 15% gyroid, installed official Generic PETG filament profile, 240°C nozzle, 85°C first-layer bed and 90°C afterward. Brim, skirt, raft, supports and wipe tower are disabled. Estimate: **1 hour 25 minutes, 17.30 g** for both samples.

The full parts and closed-pose exports contain `INSPECTION` in their names. They are reference geometry, not the current trial plate. The printed P12 PLA receiver STLs remain unchanged.

## Deterministic checks

`validation/geometry.json` verifies input/export hashes; closed, connected positive solids; the original rigid geometry and stops; contact at the seated flank; increasing required bend on initial outward motion across nominal side offsets; catch engagement; all seven compatible daily body/lid closed positions plus the overflow position; no spring/body self-overlap at the prescribed sliding bend; and no downward faces steeper than 45 degrees above the first layer. The remaining free leaf/body gap at that bend is about 0.161 mm, close to the P12 value. Inner pill-wall geometry is unchanged.

The continuous withdrawal certificate uses imposed spring bending and starts with 0.08 mm extra inward bend to create a small clearance at the contact. It checks a clear geometric route, including the rigid stops; it does not predict how the surfaces will drive the spring, contact force, roughness, wear, creep or fatigue. Rebuilding the unchanged P12 rigid construction differs from its float32 STL by less than 0.0001 mm³; this rounding difference is recorded explicitly.

`validation/slicer_petg.json` verifies actual G-code material, temperatures, flow and bed bounds, two PETG-only objects, no brim/supports, and embedded settings by slicing the delivered project without an external profile.

Regenerate with the project Python environment in this order: `build.py`, `check_geometry.py`, `prepare_petg.py`, `slice_petg.py`, `diagram.py`. Parameters are in `config.json`; baseline geometry remains in P12.

## Physical check

Compare P12 and P14 in the same receivers. Confirm full seating, a deliberate pull to release, and reduced front-to-back rattle. Check that the spring returns after repeated insertions. Then leave a sample seated and recheck the fit to assess relaxation. Do not force a binding sample or infer a successful fit from CAD alone. Test the short parts before adopting this interface in full scoops or a full tray.
