# Bambu A1 rear camera arm + top tray

Slips over the top of the A1's Z tower. A short, stiff arm runs along the **back** of the printer, and the camera hangs upside down under a pad at the end. There's a lipped tray on top of the tower.

* `a1_camera_mount.scad` is the parametric source. Open it in OpenSCAD or MakerWorld's Parametric Model Maker.
* `a1_camera_mount.stl` is built with the default sizes. **Check the tower size first.**

## Measure before printing
`tower_w` (left-right) and `tower_d` (front-back) of the Z tower top are estimates: 62 x 96 mm.
Measure yours with calipers, edit those two numbers and re-export. `skirt` (45 mm) is how far the sleeve slides down the tower.
To be safe, print a fit test first: set `skirt = 8`, `arm_reach = 0` and print only the sleeve ring.

## Why the old one drooped, and what's different
* The old arm was a thin square tube, probably PLA. PLA creeps under a constant load, especially near a warm printer.
* The new arm is a solid tapered box beam, 30 mm wide and 50 mm deep at the root. It is fused along the whole back wall of the sleeve. In bending it's well over 10x stiffer than a 20 mm tube.
* **Print it in PETG or ASA, not PLA.** That matters as much as the shape.

## Print settings (A1, 0.4 nozzle)
* Orientation: as modelled. The sleeve opening, the arm bottom and the camera pad all sit flat on the plate.
* Wall loops: 5, top/bottom shells: 5. Infill: 25-30% gyroid.
* Supports: tree, on build plate only. They're only needed inside the sleeve, under the tray floor.
* Footprint: about 227 x 199 x 64 mm. It fits the 256 mm plate.

## Camera
The pad is 92 mm across with a 1/4" centre hole and six radial M3 slots, so most ceiling-mount bases line up. Use M3 bolts and nuts. Turn on "flip image" in the camera app. A cable notch and zip-tie slots are along the arm.
