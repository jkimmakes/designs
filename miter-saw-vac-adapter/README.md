# Miter saw to shop vacuum adapter

This one-piece coupler slides over both the saw's dust outlet and the vacuum hose cuff. **One raised band goes on the saw. Two bands go on the vacuum.** The two short sleeves let you check the fit before printing the coupler.

<img src="adapter.png" width="480" alt="CAD rendering of the adapter with the single saw band at left and double vacuum bands at right">

## Files to print

The V2 test sleeves fit the original saw and vacuum in PLA. For that pair, choose the **full adapter**. For a different pair, try the test sleeves first. They reproduce the socket entrances and tapers. Remove them before installing the adapter.

| Part | PrusaSlicer project | Mesh | Estimated time | PLA |
| --- | --- | --- | ---: | ---: |
| **Full adapter** | [3MF](print/V2-02-adapter.3mf) | [STL](print/V2-02-adapter.stl) | 2 h 24 min | 30.45 g |
| Both test sleeves | [3MF](print/V2-01-fit-sleeves.3mf) | [STL](print/V2-01-fit-sleeves.stl) | 1 h 21 min | 15.59 g |
| Saw test only | [3MF](print/V2-01a-saw-only.3mf) | [STL](print/V2-01a-saw-only.stl) | 33 min | 6.38 g |
| Vacuum test only | [3MF](print/V2-01b-vac-only.3mf) | [STL](print/V2-01b-vac-only.stl) | 49 min | 9.27 g |

Open a 3MF as a project in PrusaSlicer for the Original Prusa i3 MK3S+. For other printers, import the STL in millimeters at 100% and slice for your machine. Keep the supplied orientation, with the two-band end of the full adapter on the bed.

The included projects use generic PLA, a 0.4 mm nozzle, 0.20 mm layers, four perimeters and 15% gyroid infill. The nozzle starts at 215°C then runs at 210°C. The bed stays at 60°C. Supports, brim and skirt are off.

## Fit and installation

| End | Tube diameter setting | Socket depth | Test sleeve height | Target overlap |
| --- | ---: | ---: | ---: | ---: |
| Saw · one band | 41.3 mm | 24 mm | 21 mm | 17–18 mm |
| Vacuum · two bands | 44.5 mm | 30 mm | 28 mm | 23–25 mm |

The diameter settings started as tape-measure estimates. The overlap figures are design targets. The exact insertion depths on the original tools were not measured.

1. Disconnect the saw from power. Let the prints cool. Clear any debris and check for shoulders and brackets around the tubes.
2. Slide each test sleeve on **banded edge first** until it grips gently. Stop if it hits a shoulder. Mark the tube at the banded edge, remove the sleeve and measure from the tube tip to that mark.
3. Check for wobble and resistance to a light pull. If the taper binds early, increase just that diameter setting by 0.2 mm. If it slides through loosely, decrease it by 0.2 mm. A shoulder or nearby bracket may require a shape change.
4. Fit the adapter by hand. Its thicker walls may change the grip. Support the hose separately. With power disconnected, check that the hose and adapter clear the guard, workpiece and moving parts throughout the saw's full travel. Follow the saw manual and [CCOHS miter saw guidance](https://www.ccohs.ca/oshanswers/safety_haz/woodwork/mitre_saw.html).

## Adjusting the design

Download [resize.html](resize.html) and open it locally in a browser. Enter the outside diameter or circumference of each tube, in millimeters or inches. Save a test STL, then export the full adapter with the same settings once the tests fit. The included 3MF projects retain their original sizes.

In [OpenSCAD](saw-vac.scad), adjust `saw_od` and `vac_od` in millimeters. Choose `adapter`, `pair`, `saw` or `vac`, render with F6 and export. The source and browser tool both add the tapers automatically.

The default adapter is 62 mm long, with a 39.3 mm minimum bore, 2.6 mm main walls and a maximum outside diameter of 52.6 mm. Each test wall is 1.75 mm thick. The last 0.4 mm at the unbanded test edge is beveled.

## V2 fit record

On December 20, 2026, the original 8 mm test ring engaged the saw by only 1–2 mm. The 10 mm vacuum ring went on its full length. Those rings sampled just a section of each taper. V2 starts both tests at the real socket entrance. The gentler entrance taper moves the original gripping diameters 6 mm deeper on the saw and 3 mm deeper on the vacuum.

The V2 pair completed in 1 h 23 min 32 s on the MK3S+ and the user reported a good fit on both ends. The assembled adapter's retention and dust collection still need a physical check.

PrusaSlicer 2.9.7 sliced each project using its embedded settings. The meshes are closed and the sliced inner and outer perimeters are continuous across all 310 full adapter layers. The estimated inside diameters of the sliced tests and adapter agree within 0.02 mm along their shared tapers. Printed dimensions can vary.
