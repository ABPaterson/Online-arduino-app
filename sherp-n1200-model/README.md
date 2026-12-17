# SHERP N 1200 – 1:22 AirLoom model (v0.5: blue + gold Sherp Australia livery)

A 3D-printable SHERP N 1200 built to demonstrate AirLoom. One hull works two
ways:
- **Display:** lights and fridge light only.
- **RC:** 4-wheel skid steer like the real vehicle. It drives outside and
  floats, paddling with its tyre lugs.

The cab lifts off; the lower hull is sealed.

![front](renders/iso_front.png)

**Checked against the SHERP spec-sheet drawing:**
![compare](renders/compare_drawing_vs_model.png)

| | |
|---|---|
| ![side](renders/side.png) | ![rear](renders/iso_rear.png) |
| ![exploded](renders/exploded_cab_off.png) | ![cutaway](renders/cutaway.png) |
| ![logo](renders/logo_badge_top.png) | |

## Two versions, one design
Every run of `generate.py` writes both, with the same body, colours, logo,
windows and tyres:

| | **RC / AirLoom display unit** | **Static shelf model** (see below) |
|---|---|---|
| Project file | `3mf/SHERP N1200 v0.5 RC-AirLoom - A1 project (...).3mf` | `3mf/SHERP N1200 v0.5 STATIC display - A1 project (...).3mf` |
| STL parts | `stl/rc/` | `stl/static/` |
| Hull | Sealed tub: motor cradles, O-ring shaft seals, battery corral, electronics tray ledges, power button, lid screw bosses | Simple shell, with solid bosses for the wheel screws |
| Cab | Wiring conduits and LED wire holes | No conduits or wire holes (light bezels kept as detail) |
| Cab fixing | Lid + TPU gasket + 4 × M3 × 40 from underneath (lift-off) | Lid and cab simply **glued** onto the hull |
| Wheels | Hubs press onto the N20 motor D-shafts | Hubs fixed with **M3 × 30** screws (heads hidden under the caps) |
| Winch | None (v0.9): glue-on black fairlead plate + hook on the nose | Fairlead plate + hook printed onto the hull front |
| Electronics | ESP32-S3, motors, lights (see below) | None |
| Weight | ~562 g all-up, floats | ~368 g printed |

## What's new in v0.9
- **Hollow tyres, much squishier.** Each tyre now has a designed hollow
  inside it, so the slicer can't fill it in.
  - **Walls:** **1.0 mm** sidewalls and tread on the shelf model, 1.4 mm on
    the RC (it carries the weight). The paddles are unchanged.
  - **Printing:** the cavity roof follows the shoulder and then runs at 45°
    down to the bore ring, so it prints flat with **no supports**.
  - **Settings:** 3 walls, 5% gyroid infill (that only reaches the thick
    bore ring and roof), 4 top and 5 bottom layers, no brim.
  - **Material:** about half the TPU (shelf 47 cm³, was 101 cm³).
  - **Shelf tyres** have a small air vent into the rim side, so they squash
    right down.
  - **RC tyres** are sealed, like air bladders on the real thing, so they
    add buoyancy. Freeboard is now 12.0 mm.
- **RC winch removed.** The bow pocket is gone, and the RC gets the same
  black fairlead plate and hook as the shelf model, as a small glue-on part.
- **Clearer windows.** The window plate prints the panes fully solid, with
  every line running the same way. The PETG slot runs at 255 °C, 10–20%
  fan, flow 1.05 and up to 5 mm³/s. For the clearest result, wipe a thin
  coat of clear gloss lacquer or UV resin on the textured (bed) side.

![tyre section](renders/tyre_section.png)

## Design rules for every version (unless stated otherwise)
These apply to the 1:22 shelf model, the 1:22 RC model and the 1:7 RC build.
- **Winch:** only the fairlead plate and the hook on the end of the line
  show on the front. The winch itself is "inside".
- **Interior like the real N1200 cab:**
  - Driven from the **left** seat, facing forward.
  - A footwell at the front.
  - Both seats on a raised floor section.
  - A centre console with cup holders between the seats.
  - The driver's side panel on the left, with a flat switch panel, gear and
    handbrake T-levers.
  - The two skid-steer levers in the driver's footwell.
- **Interior colour:** black.
  - Shelf model: printed as part of the hull.
  - RC: on the deck lid over the electronics.
- **Fridge:** Engel-style, with a print-in-place lid hinged at the back. A
  thin insert showing grey can tops (soft drinks) sits inside; the model
  doesn't need a pile of loose mini cans. On the RC models the insert can
  hide the USB/charging port.

## Opening the projects in Bambu Studio
Open the files named **"(saved by Bambu Studio 2.09)"**. They are the
generated projects, opened and re-saved by Bambu Studio 2.09 itself, so
the plates, filament slots and part colours load as they are.

Earlier files opened with "The 3mf file has invalid config, load geometry
data only". Bambu Studio's own log gave the cause: the settings listed
`filament_id` once per filament, but Bambu reads that key as a single
value. It stopped reading the settings at that point and fell back to
geometry only. The generator now leaves `filament_id` out; the
per-filament ids go in `filament_ids`.

## Static shelf model v0.8: 6 plates, grouped by colour
| Plate | Filament | Parts |
|---|---|---|
| 1 Cab | blue, black, white, gold PLA (AMS lite) | Cab, roof down, tree supports allowed on the model |
| 2 Hull + interior | blue + black PLA | Hull tub, plus the black interior and winch plate printed on top |
| 3 Rims + axles | black PLA | 4 rims, 2 round axles (3 mm brim) |
| 4 Fridge, can tops, aircon | white PLA (grey/silver for the can tops if you have it) | Fridge with the lid printed standing open, can-tops insert, A/C |
| 5 Tyres | black soft TPU (75A) | 4 tyres, no brim |
| 6 Windows | translucent PETG | 10 clip-in panes |

**Why 6 plates:** colours are kept apart wherever they can be. A black
interior on the same plate as the blue cab would mean a colour change on
nearly every layer, adding hours and a lot of purge. Now only the cab and
the top of the hull change colour.

Test slices in Bambu Studio 2.09:
- **Plate 2:** about 4 h 20 m, using about 105 g blue and 44 g black.
- **Plate 4:** about 33 min.

**Fridge lid:** the lid prints standing straight up and swings closed
afterwards. The hinge has a 0.4 mm gap, and the lid clears the body all the
way through 90 degrees. If the hinge feels stiff off the bed, work it back
and forth a few times.

**Can tops:** drop them into the fridge. The fridge sits in a 0.6 mm
locating recess in the floor; glue it in.

## Static shelf model: earlier versions (3 plates)
`3mf/SHERP N1200 v0.7 STATIC shelf model 1-22 - A1 project (3 plates).3mf`
(STLs in `stl/static/`). There are no electronics at all: it's a model for
the shelf.

| Plate | Filament | Parts |
|---|---|---|
| 1 Body + rims + axles | blue, black, white and gold PLA (**AMS lite, all 4 slots**) | Cab (roof down, tree supports) with the light bar, headlights, tail lights and roof logo printed in; hull, 4 one-piece rims, 2 axles, white A/C |
| 2 Tyres | black soft TPU (75A) | 4 tyres |
| 3 Windows | translucent PETG | 10 clip-in panes |

![plate 1](renders/static_plate1_layout.png)

**Printed-in lights and logo (v0.7):** the shelf-model cab is one 4-colour
object, so nothing gets glued on the roof any more.
- **Roof light bar:** a slim single-row LED bar (black housing and end caps,
  one long white lens) on the front of a short blue roof extension above the
  windscreen. Its top is flush with the roof so it prints on the bed.
- **Headlights:** black housings with white lenses.
- **Tail lights:** all black.
- **Logo:** Sherp Australia in gold, inlaid 0.6 mm into the roof and flush
  with it. It prints in the first 3 layers, face down on the bed.
- **No other lights:** no spotlights, beacon or rear work lights.
- **Separate parts:** the A/C unit (white PLA) is the only glue-on roof part.
  A tab under it drops into a 0.7 mm locating recess in the roof, so it can
  only go on square and centred. Add a dab of glue.
- **Supports:** the cab is set to tree supports that may start on the
  model. The 4 wheel-arch humps inside the cab hang over the inside of the
  roof when it prints roof-down, so their supports grow from the roof's
  inner surface. They snap out through the open bottom of the cab. The
  fender ledges are solid, and the light bar sits on a solid blue mount, so
  nothing else needs support from inside.
- **Purging:** the prime tower is off, and the cab and hull have "flush into
  this object's infill" on, so most of the purge from each colour change is
  hidden inside the parts.
- **Filament slots:** 1 blue, 3 gold, 4 black and 6 white PLA go in the AMS
  lite for plate 1. Slots 2 (TPU) and 5 (PETG) are for the tyre and window
  plates.

| | |
|---|---|
| ![front](renders/static_v07_front_closeup.png) | ![roof](renders/static_v07_roof.png) |

**The body is 2 pieces** (on purpose):
1. **Hull + floor + seats + fridge + dummy winch** in one solid part,
   printed floor-down.
2. **Cab shell**, printed roof-down.

Clip the window panes in from the inside, then glue the cab onto the hull.

Why not one piece?
- With the cab closed underneath, there'd be no way to fit the windows
  from the inside.
- A one-piece body would have to bridge either the floor or the roof over a
  large hollow, which prints badly.

**Rims are one piece each:** the hub and wheel disc are merged. The soft TPU
tyre stretches over a small lip on the rim, then the 8 keys stop it spinning.

**Cab interior fix (v0.6):** earlier cabs had a solid 5.5 mm deck right across
the cab over each axle (z 79.5–85), which hit the seats and fridge. The
middle of the cab is now open from floor to roof; the wheel-arch humps only
sit at the sides over the tyres. **Seats are now full size** (about 480 mm
wide, cushion 450 mm and headrest about 1 m above the floor, slightly
reclined). See `renders/static_interior_section.png`.

**Fat tyres (v0.6):** the real N1200 tyre is 1800 × 600 mm on paper, but at low
pressure it bulges to about 700–800 mm (measured from a front-on photo). The
static tyres are 31.2 mm wide (about 690 mm full size), all of the extra
width on the outside: they fit the **same rims** and axles, and the outer
sidewall wraps round the hub cap so the rim sits recessed inside the tyre.
Overall width is 125 mm (about 2.74 m full size). See
`renders/static_tyre_before_after.png`.

**Wheels mount on two through-axles** (printed in black on plate 1). Each
6 mm axle is **round where it runs through the hull**, so it turns smoothly
in the bore (57 mm of bearing across the solid hull). Only the last 12.5 mm
at each end has the D-flat, which keys into the rim's 11.5 mm deep socket.
A 0.3 mm flat along the whole length gives it a footprint to print on. Both wheels of a pair sit on one rigid axle, so they
stay square and can't lean or sag, and the pair still rolls together like a
real axle. A dab of glue in the rim sockets makes it permanent. See
`renders/static_axle_section.png`.

**Size:** it fits at full 1:22 (187 mm long). To make it smaller, set
`STATIC_SCALE = 28.0` (or any scale) in `generate.py` and run it again.

## What's new in v0.5 (colours, logo, windows)
- **Colours:** blue body and interior, black wheels (TPU tyres plus black
  hubs and caps), black light bar and A/C.
- **Sherp Australia logo in gold on the roof:**
  - The logo is traced from `reference/sherp_australia_logo.png` (the
    no-background logo from sherpaustralia.com, also in Drive → Sherp
    Australia → Logos).
  - It's a **66 × 66 mm badge**: a 0.8 mm blue plate with the gold logo
    raised 0.6 mm. It drops into a matching recess on the rear roof and
    reads correctly from behind.
  - **With an AMS lite:** it prints in one go (the badge is a 2-colour object
    on plate 2).
  - **Without one:** add a filament change at 0.8 mm (layer 4) on that plate
    in Bambu Studio, or print the blue plate and gold logo separately from
    `stl/` and glue them.
- **Clip-in windows in translucent PETG** (all 10: windscreen, 2 corner, 6
  side, rear door):
  - Each pane pushes in **from the inside**. The plug fills the opening
    flush with the outside (0.12 mm clearance), and a 1.2 mm flange stops it
    on the inside face.
  - **Small crush ribs** on the plug edges give a firm click-in. A dab of
    clear glue makes it permanent.
  - Panes print flat, flange down. Leave them out for open windows.
- The rear roof hatch outline was replaced by the logo badge.

## Earlier tweaks
- **Roof line:** the front quarter of the roof now slopes down ~9° to the
  windscreen, like the real cab. The light bar sits on that slope. The front
  face rake is ~17°, and the side windows sit lower, as in the drawing.
- **The cab now needs a little support:** the Bambu project turns on *tree
  supports, build plate only* for the cab alone (for the sloped roof).
  Nothing else needs support.
- **Tyres:** real SHERP pattern with 24 straight paddle blades and pointed
  shoulder teeth. The wheel disc has concentric rings.
- **Winch:** EY RC 1:24 metal winch on a bumper tray in the bow pocket.

## What's new in v0.4 (body redrawn from the spec-sheet drawing)
- The **wheels now sit in the body**, as on the real vehicle:
  - **deep wheel arches**
  - **flared fender ledges** over the tyres (in the front view the tyres
    tuck underneath them)
  - lower cab sides that angle in to the narrow hull
  - a vent panel that dips between the wheels
  - nose and tail that come down to ~1.5 m
- Cab width corrected to ~2060 mm (82 % of overall width, from the drawing).
- Front door / windscreen face raked back ~20°, with tall corner windows
  either side of the windscreen.
- Track corrected to ~88 mm (real 1900 mm).
- Conduits re-routed: they follow the raked front corners, cross over above
  the fenders, then drop inside the hull walls to the lid. All checked clear.
- Fenders and arches print without supports (cab prints roof-down).

## v0.3 changes (still apply)
- **Body matched to the SHERP spec sheet and photos** (sherpaustralia.com and
  sherpglobal.com):
  - the wide cab sits over the tyres and the narrow hull runs between them
  - near-vertical front door with a framed windscreen
  - square headlights low on the front corner pods, with small pod windows
    above them
  - roof A/C, front light bar with a spotlight on each end, rear work
    lights, beacon
  - front and rear roof hatches, side vent grille, front step and rear tow
    bumper
- **Sealed hull and removable cab.** The cab is glued to a deck lid (its
  floor). The lid seals onto the hull rim with a printed **TPU gasket** and
  **4 × M3 × 40 screws from underneath** (hidden).
- **RC drivetrain:** 4 × N20 metal-gear motors, one per wheel, in cradles
  in the hull. Each shaft has an **O-ring + silicone grease** seal where it
  passes through the wall.
- **Winch:** the EY RC 1:24 metal winch sits in an **open pocket in the bow
  on a bumper tray**, under the front step, like the real one. Only its lead
  goes into the hull, through a glued hole. It isn't waterproof: grease it,
  and rinse it in fresh water after swims (or keep it as a dry-land feature).
- **Float check built into the design script.** Estimated all-up mass is
  **563 g**. Waterline is about **53 mm** above the ground, so the gasket
  sits **~11 mm above water** (about 250 mm on the real vehicle). The
  sealed hull and air-filled TPU tyres provide the buoyancy.
- **Bambu Studio project file** with Bambu's own A1, PLA Basic and
  TPU 95A HF settings, laid out on 3 plates.

## Size (1:22)
| | Real | Model |
|---|---|---|
| Length | 4002 mm | 182 mm body / 187 mm incl. step |
| Width | 2520 mm | 117 mm over tyres, cab 94 mm (114 mm over the fenders) |
| Height | 2825 mm (no A/C) | 128 mm roof / 139 mm with roof gear |
| Wheelbase / track | 2118 / 1900 mm | 96 / 88 mm |
| Tyres | 1800 × 600 mm | 81 × 27 mm |
| Clearance | 600 mm | 27 mm |

## RC version v0.8: interior on the deck lid
The deck lid is still the sealed, gasketed, screwed-down lid, so nothing is
cut into it except the wire holes and the USB-C slot. The black interior
sits on top of it, the same as the shelf model:
- seats on a raised floor
- centre console
- the driver's left side panel with switches and T-levers
- skid-steer levers

The whole lid prints in black. The footwell is at lid level, lower than the
seat platform; a deeper recess would cut into the seal.

**Charging:** open the fridge and lift out the can-tops insert. The USB-C
slot goes straight down through the fridge floor and the lid to a USB-C
breakout board, which stands on its edge in a small holder glued under the
lid. Wire the board to the charge module's input, then seal around the
holder with silicone.

**Fridge light:** the LED sits in the thickened back wall of the fridge and
lights the cans when the lid is open. Its wire runs down the wall and
through the lid.

**Cab:** the fender ledges are solid now, and the cab's supports may start
on the model, because the wheel-arch humps inside can only be supported
from the inside of the roof.

The RC still floats with 10.6 mm of freeboard to the gasket (it was
11.0 mm).

Test slices in Bambu Studio 2.09:
- **Plate 2** (badge, tray, fridge, can tops): about 1 h 08 m.
- **Plate 3** (black parts plus the lid and interior): about 4 h 01 m.

## Print files (`3mf/`)
**`SHERP N1200 v0.5 RC-AirLoom - A1 project (...).3mf`** or **`... STATIC display - A1 project (...).3mf`**:
open it in Bambu Studio. Printer, process, filaments and colours are already
set.

| Slot | Filament |
|---|---|
| 1 | Bambu PLA Basic, **blue** |
| 2 | **Soft TPU (Shore ~75A), black**, external spool. Profile based on Bambu TPU 90A, with max flow 1.8 mm³/s and retraction off |
| 3 | Bambu PLA Basic, **gold** |
| 4 | Bambu PLA Basic, **black** |
| 5 | Bambu PETG **Translucent** |

| Plate | Filament | Parts |
|---|---|---|
| 1 Body | blue PLA | Hull tub (floor down), cab (roof down, tree supports allowed on the model for the arch humps inside) |
| 2 Logo badge, tray, fridge | blue + gold PLA, white PLA | Logo badge, electronics tray, fridge (print-in-place lid, prints open), can-tops insert |
| 3 Wheels, roof gear, deck lid + interior | black PLA | 4 hubs, 4 caps, light bar, A/C, beacon, deck lid with the interior on top, USB-C holder |
| 4 Tyres (+ gasket on the RC version) | black soft TPU (75A) | 4 tyres: 3 walls, gyroid infill 20 % (RC) / 10 % (static) |
| 5 Windows | translucent PETG | 10 clip-in window panes |

The `ASSEMBLED view only` files are for viewing only. In the static version plate 2 has the dummy winch instead of the electronics tray, and plate 4 has no gasket. Every
part is also in `stl/`.

**Settings:**
- 0.2 mm layers. Supports only on the cab (already set).
- **Hull: 5 walls + 5 bottom layers** so it's watertight.
- Everything else: 4 walls, 10 % infill.
- **Soft TPU (75A) tyres:**
  - Print from the external spool, never through the AMS lite.
  - The project already slows it to 1.8 mm³/s with retraction off. If it
    still buckles at the feeder, drop to ~1.2 mm³/s.
  - Use the nozzle temperature printed on your spool's label (usually
    220–230 °C).
  - Dry the spool first if it has been open a while.
  - The tyres are closed shells, so they trap air and help the RC version
    float.
  - If the softer tyres squash too much under the RC model's weight, raise
    the tyre infill to 30 %.
- **Waterproofing:** brush a coat of thin epoxy (or XTC-3D) on the inside of
  the hull and test it in the sink *before* fitting the electronics.

## Electronics (RC + lights): AliExpress parts
Prices are what AliExpress showed when I searched (US$), from listings with
high sales and good ratings. Pick the variant shown in **bold**.

| # | Part | Qty | Listing |
|---|---|---|---|
| 1 | ESP32-S3 SuperMini (22.5 × 18 mm, Wi-Fi + BLE) | 1 (+1 spare) | https://www.aliexpress.com/item/1005010376539004.html (~$1.09) |
| 2 | N20 metal-gear motor, **6 V 100 RPM**, 3 mm D shaft, *no* rear shaft | 4 (+1) | https://www.aliexpress.com/item/1005009004059913.html (~$2.62, 10k+ sold) |
| 3 | TB6612FNG dual motor driver (one per side) | **2** | https://www.aliexpress.com/item/1005007791592995.html (~$1.99, 10k+ sold) |
| 4 | ~~EY RC winch~~ dropped in v0.9: the RC has no external winch, only the printed fairlead plate and hook | – | |
| 5 | 2S 7.4 V 1000 mAh LiPo (≤ 58 × 34 × 16 mm) | 1 | https://www.aliexpress.com/item/1005010142445384.html (~$4.69) |
| 6 | USB-C 2S **8.4 V** charge module with balance support | 1 | https://www.aliexpress.com/item/1005007170943596.html (~$3.39, 10k+ sold) |
| 7 | Mini560 buck, **5 V** fixed (for the ESP32 and LEDs) | 1 | https://www.aliexpress.com/item/1005012462207466.html (~$1.09) |
| 8 | 12 mm waterproof **self-locking (latching)** push button, high head | 1 | https://www.aliexpress.com/item/1005007168217107.html (10k+ sold) |
| 9 | Pre-wired micro LEDs 0402/0603, 3 V, 30 cm (white, red, orange) | 1 pack each | https://www.aliexpress.com/item/1005008521800163.html (~$2.22, 5k+ sold) |
| 10 | NBR O-rings, **CS 1.5 mm, OD 6 mm** (shaft seals) | 1 pack | https://www.aliexpress.com/item/1005008276266074.html (~$1.61, 5k+ sold) |
| 11 | Silicone / marine grease (for the shaft seals) | 1 | https://www.aliexpress.com/item/1005010116112992.html (~$1.09) |
| 12 | M3 × 40 stainless pan-head screws (lid) | 4 | https://www.aliexpress.com/item/1005007264845313.html |
| 13 | JST-SH 1.0 mm 8-pin plug + socket leads (cab lights unplug from the hull) | 1 pair | https://www.aliexpress.com/item/1005007277314092.html (~$1.09) |
| 14 | 30 AWG silicone wire | 1 | https://www.aliexpress.com/item/1005001626937991.html (~$4.26) |
| 15 | Resistors 1/8 W: 47 Ω (white), 100 Ω (red/orange); 100 k + 47 k (battery sense) | – | |
| 16 | USB-C female power breakout board (6-pin, up to 18 mm wide, 1.6 mm PCB), wired to the charge module's input | 1 | search "USB-C female 6 pin breakout" |

Display-only build (lights only): skip parts 2–4 and 10–11, and wire the lights the same way.

## Wiring (ESP32-S3 SuperMini)
```
2S LiPo ── charge module (USB-C, balance) ── IP67 latching button ──┬── TB6612 #1 + #2  VM
                                                                     └── Mini560 5 V ──► ESP32 5V pin, TB6612 VCC
GPIO1  headlights     2 × white   47 Ω each
GPIO2  tail / BRAKE   2 × red    100 Ω  (dim = tail, bright = brake, automatic)
GPIO3  light bar      3 × white   47 Ω
GPIO4  spotlights     2 × white   47 Ω  (on the light bar ends)
GPIO5  rear work / REVERSE lights 2 × white 47 Ω  (come on automatically in reverse)
GPIO6  fridge         1 × white   47 Ω
GPIO7  battery sense  100 k / 47 k divider from the battery +
GPIO8  spare (was the winch until v0.9)
GPIO9  left  motors IN1   GPIO10 left  motors IN2   (TB6612 #1: AIN1=BIN1, AIN2=BIN2, PWMA=PWMB=STBY=3V3)
GPIO11 right motors IN1   GPIO12 right motors IN2   (TB6612 #2 the same)
GPIO13 amber beacon   1 × orange 100 Ω
```
The cab lights (everything above the deck) join the hull through the JST-SH
plug, so the cab lifts right off.

## Driving like a real SHERP (firmware plan)
- **Two "levers":** left and right track speed, like the real steering
  levers. It can also mix a single stick into skid steer.
- Turns on the spot, with gentle acceleration and two ranges (crawl / road).
- Brake lights when slowing, reverse lights when backing up, beacon when
  moving (optional).
- **Failsafe:** if the controller goes quiet for 300 ms, it stops. This is
  the same hold-to-run idea as the AirLoom winch.
- **Controllers:** AirLoom phone app (Bluetooth LE) **and** the Hub Super
  Mini touchscreen (ESP-NOW, low latency). Lights and winch use the same
  buttons as a real AirLoom install.

## Hidden wiring routes
| Light | Route |
|---|---|
| Light bar + spotlights | Groove under the bar → roof holes → front corner conduits → across the cab shelf → down the hull spine → lid → hull |
| Headlights | Straight into the front corner conduits |
| Tail, rear work lights, beacon | Rear corner conduits |
| Fridge light | LED in a pocket in the fridge's back wall (shines on the cans), wire down a hole in the wall, through the lid |
| USB-C charging | Plug goes in through the fridge (lift the can-tops insert) and the slot in the lid, into the breakout board in the holder under the lid |
| Spare (dash Hub later) | 5 mm hole in the floor between the seat backs |

All bends are 6 mm radius, so pull the wires through with a guide string.
Seal each lid hole with a dab of silicone once the wires are through.

## Assembly
1. Print, then epoxy-coat the inside of the hull. Leak-test it in the sink.
2. **Motors:** grease an O-ring and seat it in the pocket inside each wheel
   boss. Push the N20 shaft out through it and hot-glue the motor into its
   cradle.
3. **Wheels:** push the tyre over the hub keys, press the hub onto the N20
   D-shaft (a drop of CA), then press in the cap.
4. **Winch plate:** glue the black fairlead plate and hook onto the flat
   of the nose, centred, just above the front step. There's no winch
   behind it; the bow is part of the sealed hull now.
5. **Power and electronics:**
   - Fit the latching button through the floor (O-ring and nut from inside).
   - Battery goes in the corral.
   - Electronics tray goes on the ledges, with boards fixed by foam tape and
     zip-ties.
6. **Cab:** fit all the LEDs and pull their wires down the conduits. Glue
   the seats and fridge to the lid. Glue the cab onto the lid, then wire the
   JST plug.
7. **Close up:** put the gasket on the rim, set the cab and lid on top, and
   fit the 4 × M3 × 40 screws from underneath.

## Regenerating
```
pip install manifold3d trimesh numpy matplotlib
python3 generate.py
```
`generate.py` builds the model, checks the float line and writes `stl/`,
`3mf/` and `renders/`. `bambu_3mf.py` writes the Bambu project. It looks for
Bambu's profiles in a checkout of github.com/bambulab/BambuStudio
(`resources/profiles/BBL`, path set by `BBL_PROFILES`).

## Notes and next steps
- **Firmware and app:** next, either as an AirLoom Node build with drive
  added, or as a standalone sketch.
- `test_sketch/` is the old v0.2 display-only tester (ESP32-C3 pinout). It
  will be replaced by the new firmware.
- **Untested:**
  - The 3MF project hasn't been opened in Bambu Studio yet, because it
    can't run in this design environment.
  - The float line is a calculation, so do a bath test before going near a
    pond.
- **Later:** rounded body edges, a hinged front door with ladder, mirrors,
  SHERP the Ark.
