# SHERP N1200 – 1:7 RC "go-anywhere" model – design brief

New design (not a scale-up of the 1:22 shelf model). Decisions agreed so far:

## Size and performance
- Scale about 1:7.3, so one tyre fills one Bambu A1 plate (tyre about 246 mm across).
- Vehicle about 57 cm long, 34 cm wide, 35 cm tall. All-up weight target about 8 kg.
- Behaves like a real Sherp: skid steer, crawls, climbs a scaled obstacle.
  Target: a block of about 14 cm (the real one's roughly 1 m climb, scaled).
- Top speed about 5 km/h (scale speed), with strong low-speed torque.
  Gear for top speed, size the motors for torque (about 30–50 W each,
  3–4 N·m per wheel at crawl), and use a gentle throttle curve for control.
- Prove it first with a **test module**: one axle and drive, plus one wheel
  and tyre, before printing the rest.

## Water
- Amphibious preferred (it floats and paddles with its tyres). Fallback: splash-proof.
- Hull printed in sections, joined with gaskets and sealant; lip seals on
  the 4 axle shafts; gasketed removable cab.

## Wheels and tyres
- Sealed hollow TPU 75A tyres, walls about 3–4 mm, printed solid (no infill
  in the air path).
- **Beadlock rims:** thick bead ring moulded into each side of the tyre,
  clamped between the rim and a bolt-on ring (about 8 screws per side).
- **Valve:** screw-in tubeless bicycle valve with a nut, Schrader (car pump
  and gauge compatible), short (35–40 mm). Rubber seal seats on a flat
  inside the rim; nut sits in a pocket on the outside.
- Valve hidden under a removable hub cover styled like the real Sherp's
  fuel-storage cap.
- Run pressure about 0.1–0.5 bar. Tubeless sealant inside to seal pinholes.
- **Self-righting logo hub caps** (like Rolls-Royce): the logo disc spins
  freely on a stainless bearing on a pin in the hub cover, with a weight in
  its lower edge, so the logo stays upright. Cover and disc come off together
  for valve access. Clean the grease out and use light oil.
  - Left-side wheels: **Sherp Australia** logo.
  - Right-side wheels: **AirLoom** logo.

## Body and interior
- Blue body, Sherp Australia logo in gold on the roof.
- Translucent PETG windows that clip in from the inside.
- **4-seat rear layout**: two rows of two forward-facing seats (like
  Sherp's own 4 back-seats option), plus the 2 front cab seats.
- **Fridge** in the back if it fits behind the seats. It doubles as the
  battery and electronics box: a lift-off lid gives access to the pack,
  BMS, ESP32 and motor drivers, and the weight sits low and central.
  If it won't fit, the battery goes under the rear floor instead.
- No winch.

## Electronics
- AirLoom lights: headlights, tail lights, roof light bar, spotlights,
  amber beacon. Hidden wiring.
- ESP32 control from the phone app and the touchscreen (as with the
  1:22 RC version).
- 4 metal-gear planetary gearmotors (one per wheel). Good-quality motors,
  since cheap gearboxes strip under climbing loads.
- Cheap high-current motor drivers are fine.
- 4S Li-ion pack from **genuine** Samsung or Molicel cells with a BMS and
  USB-C charging.
- 8 mm steel axles in 608 bearings.
- Rough hardware and electronics budget: AU$200–250. Buy good motors and
  cells, cheap for the rest.

## Interior and winch (decided, same rules as the 1:22 models)
- **Winch:** only the fairlead plate and hook show at the front.
- **Interior:** black, on the lid over the electronics, unless it can print
  as part of the roof section without heavy supports.
  - Driven from the left seat.
  - Footwell, raised floor under the seats, centre console with cup holders.
  - Left side panel with a flat switch panel, gear and handbrake T-levers.
  - Two skid-steer levers in the driver's footwell.
  - Rear: 4 seats (2 + 2, forward-facing).
- **Fridge:** Engel-style, with a print-in-place lid hinged at the back.
  Inside is a thin grey can-tops insert (soft drinks), which can also hide
  the USB/charging port. The battery and electronics live in the fridge if
  there's room.

## Decided
- Rear seats: forward-facing 2 + 2.
- Fridge: keep it if there's room, and use it as the battery box.
