#!/usr/bin/env python3
"""
SHERP N 1200 - 1:22 scale AirLoom model, v0.4
One hull for both a static display and an outdoor, floating RC version.

  * Sealed lower hull (tub) holds 4 x N20 drive motors (skid steer like the
    real thing), battery and electronics. Waterproof winch servo sits in a
    flooded pocket in the bow.
  * Removable cab: upper body glued to a deck lid; the lid seals on the tub
    rim with a printed TPU gasket and 4 x M3 screws from underneath.
  * Body shape from the SHERP N 1200 spec sheet + photos: wide cab sitting
    over the tyres, narrow hull between them, near-vertical front door,
    roof A/C, light bar + spotlights, rear work lights, beacon.
  * Wheels: PLA hub (D-bore onto the N20 shaft) + TPU paddle tyre + PLA cap.

Run:  pip install manifold3d trimesh numpy matplotlib
      python3 generate.py
Writes ./stl, ./3mf (Bambu A1 project) and ./renders.

Coordinates (assembled): +X forward, +Y left, +Z up, origin on the ground
under the vehicle centre. All mm.
"""
import math
import os

import manifold3d as mf
import numpy as np
import trimesh

import bambu_3mf

M = mf.Manifold
CS = mf.CrossSection
VERSION = "v0.9"
SEG = 48

# --------------------------------------------------------------------------
# Real vehicle (SHERP N 1200 spec sheet) and scale
# --------------------------------------------------------------------------
SCALE = 22.0
REAL = dict(length=4002, width=2520, height=2825.5, wheelbase=2118,
            track=1900, tyre_d=1800, tyre_w=600, clearance=600)
TYRE_R = REAL["tyre_d"] / SCALE / 2            # 40.9
TYRE_W = REAL["tyre_w"] / SCALE                # 27.3
AXLE_X = REAL["wheelbase"] / SCALE / 2         # 48.1
AXLE_Z = TYRE_R

# --------------------------------------------------------------------------
# Hull (sealed tub)
# --------------------------------------------------------------------------
HULL_HALF = 28.5
HULL_WALL = 2.0             # 5 perimeters - helps keep water out
HULL_BOTTOM = REAL["clearance"] / SCALE        # 27.3
RIM_Z = 64.0
LIP = 4.5                   # rim width for the gasket
GASKET_T = 1.0
LID_Z0 = RIM_Z + GASKET_T   # 65
LID_T = 2.0
LID_Z1 = LID_Z0 + LID_T     # 67  (upper body starts here)
HULL_PROFILE = [(-80.0, HULL_BOTTOM), (72.0, HULL_BOTTOM), (89.0, 40.0),
                (91.0, 50.0), (91.0, RIM_Z), (-91.0, RIM_Z), (-91.0, 40.0)]

BOLT_X, BOLT_Y = 60.0, 23.0          # 4 x M3 x 40 from underneath
WHEEL_Y0 = HULL_HALF + 0.5           # end of the spacer boss (track ~88 mm, real 1900 mm)

# N20 gear motor: 12 x 10 body, 24 long (gearbox + motor), 3 mm D shaft
N20_W, N20_H, N20_L = 12.0, 10.0, 24.0
SHAFT_R = 1.5
ORING_R, ORING_D = 3.1, 1.4          # 3 x 6 x 1.5 O-ring pocket in the wall

# winch: EY RC 1:24 all-metal winch "Style C" (38.3 mm wide, 2-wire DC motor),
# sits in a pocket in the bow under the front step, opening forwards
WINCH_POCKET = (70.0, 100.0, -20.6, 20.6, 29.6, 46.6)
RC_WINCH = False    # v0.9: no external winch - the RC gets the glue-on fairlead plate + hook

# --------------------------------------------------------------------------
# Upper body (cab) - glued to the deck lid, lifts off as one unit.
# Shape taken from the dimension drawing on the SHERP N 1200 spec sheet:
#   side view : body wraps down round the wheels - deep wheel arches, nose and
#               tail come down to ~1.5 m, vent panel dips between the wheels
#   front view: cab ~82 % of the overall width, sides angle inward below the
#               windows (shoulder) to the narrow hull, chamfered roof edges
#   front     : door/windscreen face raked back ~20 deg
# --------------------------------------------------------------------------
CAB_HALF = 47.0             # cab ~2060 mm wide (drawing: 82 % of 2520)
CAB_WALL = 1.6
OUTER_Y0 = HULL_HALF + 0.3  # side pods start just outside the hull walls
SHOULDER_Z = 85.0           # below the fender the cab sides angle in to the hull
SHOULDER_HULL_Z = 54.0      # ...meeting the hull line here (drawing: ~1.2 m)
FENDER_Y = 55.5             # fender ledge reaches out over the tyres
FENDER_Z = (83.5, 92.0)     # underside / top where it meets the cab side
ROOF_Z = REAL["height"] / SCALE   # 128.4
ROOF_CHAMFER = 3.0
NOSE = (91.0, 67.5)         # bottom of the front door (x, z)
CAB_ROOF_FRONT = (74.3, 121.0)   # top of the windscreen, where the roof batter starts
BATTER_END_X = 29.0         # roof slopes ~9 deg from here forward (front quarter)
TAIL_Z = 69.0               # bottom of the rear face
RAKE = (NOSE[0] - CAB_ROOF_FRONT[0]) / (CAB_ROOF_FRONT[1] - NOSE[1])   # ~17 deg
ARCH_R = 42.4               # wheel arch radius (tyre 40.6 + clearance)
POD_Z = 54.0               # vent panel dips between the wheels


def front_x(z):
    """Front (door / windscreen) face of the cab."""
    return NOSE[0] - (z - NOSE[1]) * RAKE


def _arc_pts(xc, zc, r, a0, a1, n=14):
    return [(xc + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             zc + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def side_silhouette():
    """Side view of the cab's side pods (counter-clockwise, x forward, z up)."""
    a_tip = math.degrees(math.asin((NOSE[1] - AXLE_Z) / ARCH_R))
    a_pod = math.degrees(math.asin((POD_Z - AXLE_Z) / ARCH_R))
    rear = _arc_pts(-AXLE_X, AXLE_Z, ARCH_R, 180 - a_tip, a_pod)        # rear arch, rear to front
    front = _arc_pts(AXLE_X, AXLE_Z, ARCH_R, 180 - a_pod, a_tip)        # front arch, rear to front
    pts = [(-91.0, TAIL_Z)] + rear + front + [NOSE, CAB_ROOF_FRONT, (BATTER_END_X, ROOF_Z),
                                              (-87.0, ROOF_Z), (-91.0, ROOF_Z - 4.4)]
    return pts


def centre_silhouette():
    """Side view of the centre section (over the hull): from the lid up."""
    return [(-91.0, LID_Z1), (90.5, LID_Z1), NOSE, CAB_ROOF_FRONT, (BATTER_END_X, ROOF_Z),
            (-87.0, ROOF_Z), (-91.0, ROOF_Z - 4.4)]


LED_POCKET = (2.4, 1.6, 1.0)
WIRE_R = 0.9
DUCT_OR, DUCT_IR = 3.0, 1.7          # 3.4 mm bore conduits
DUCT_POD_Y = CAB_HALF - CAB_WALL - DUCT_OR + 1.1   # 43.5: in the cab corners
DUCT_DROP_Y = 24.6                   # drop down inside the hull walls to the lid
DUCT_TURN_Z = 89.5                   # conduits cross to the middle above the shoulder
FRONT_DUCT_OFF = (CAB_WALL + DUCT_OR + 0.3) / math.cos(math.atan(RAKE))
REAR_DUCT_X = -91.0 + CAB_WALL + DUCT_OR + 0.2     # -86.2
LIGHT_Z = 96.0                       # headlights / tail lights
WORKLIGHT_Z = 121.0


def front_duct_x(z):
    return front_x(z) - FRONT_DUCT_OFF


BATTER_DEG = math.degrees(math.atan((ROOF_Z - CAB_ROOF_FRONT[1]) / (CAB_ROOF_FRONT[0] - BATTER_END_X)))


def roof_z(x):
    """Roof height at x (front quarter slopes down to the windscreen)."""
    if x <= BATTER_END_X:
        return ROOF_Z
    t = (x - BATTER_END_X) / (CAB_ROOF_FRONT[0] - BATTER_END_X)
    return ROOF_Z - t * (ROOF_Z - CAB_ROOF_FRONT[1])


def _rack_x():
    x = 70.0                          # where the front conduit comes out of the batter
    for _ in range(30):
        x = front_duct_x(roof_z(x))
    return x


RACK_X = _rack_x()                   # light bar sits over the front conduit exits

FRIDGE = (32.0, 18.0, 20.0)
FRIDGE_POS = (-66.0, 0.0)
FRIDGE_LED = (FRIDGE_POS[0] - 11.0, FRIDGE_POS[1])
SPARE_HOLE = (48.0, 0.0)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_z(x, y, z0, z1, r, r2=None, seg=SEG):
    return M.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate([x, y, z0])


def cyl_x(x0, x1, y, z, r, seg=SEG):
    return M.cylinder(x1 - x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_y(y0, y1, x, z, r, seg=SEG):
    return M.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def side_prism_cs(cs, y0, y1):
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def side_prism(pts, y0, y1):
    return side_prism_cs(CS([pts]), y0, y1)


def union(parts):
    parts = [p for p in parts if p is not None]
    return M.batch_boolean(parts, mf.OpType.Add) if parts else None


def capsule_chain(pts, r, seg=20):
    sph = [M.sphere(r, seg).translate(list(p)) for p in pts]
    return union([M.batch_hull([a, b]) for a, b in zip(sph[:-1], sph[1:])])


def arc(c, r, a0, a1, n=8):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def conduit_path(front, s):
    """Roof -> down the cab corner (following the raked front, or the vertical
    rear) -> across to the middle above the shoulder -> down inside the hull
    wall line -> through the lid."""
    r = 6.0
    zc = DUCT_TURN_Z
    pts = []
    if front:
        for z in np.linspace(ROOF_Z + 3.0, zc + r, 6):
            pts.append((front_duct_x(z), s * DUCT_POD_Y, z))
        x = front_duct_x(zc + r)
    else:
        x = REAR_DUCT_X
        pts += [(x, s * DUCT_POD_Y, ROOF_Z + 3.0), (x, s * DUCT_POD_Y, zc + r)]
    for (u, v) in arc((DUCT_POD_Y - r, zc + r), r, 0, -90)[1:]:
        pts.append((x, s * u, v))
    pts.append((x, s * (DUCT_DROP_Y + r), zc))
    for (u, v) in arc((DUCT_DROP_Y + r, zc - r), r, 90, 180)[1:]:
        pts.append((x, s * u, v))
    pts.append((x, s * DUCT_DROP_Y, LID_Z1 - 3.0))
    return pts


def duct_bottom_x(front):
    return front_duct_x(DUCT_TURN_Z + 6.0) if front else REAR_DUCT_X


# --------------------------------------------------------------------------
# HULL - sealed tub
# --------------------------------------------------------------------------
HULL_CS = CS([HULL_PROFILE])
_open = [(x, (z if z < RIM_Z else 90.0)) for x, z in HULL_PROFILE]
HULL_INNER_CS = CS([_open]).offset(-HULL_WALL, mf.JoinType.Miter)
HULL_OUTER = side_prism_cs(HULL_CS, -HULL_HALF, HULL_HALF)


def motor_positions():
    for x in (-AXLE_X, AXLE_X):
        for s in (-1, 1):
            yield x, s


def make_hull(static=False):
    """static=True: display-only hull - no motors, seals, battery or electronics;
    wheels screw on with M3 screws into solid bosses."""
    inner = side_prism_cs(HULL_INNER_CS, -HULL_HALF + HULL_WALL, HULL_HALF - HULL_WALL)
    tub = HULL_OUTER - inner
    add = []
    # gasket lip around the rim (inward ledge)
    lip_ring = (side_prism_cs(HULL_INNER_CS, -HULL_HALF + HULL_WALL + 0.01, HULL_HALF - HULL_WALL - 0.01) -
                side_prism_cs(HULL_INNER_CS.offset(-(LIP - HULL_WALL), mf.JoinType.Miter),
                              -HULL_HALF + LIP, HULL_HALF - LIP))
    add.append(lip_ring ^ box(-120, 120, -60, 60, RIM_Z - 2.5, RIM_Z))
    # lid bolt bosses (merged into the walls)
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            if not static:
                add.append(cyl_z(x, y, HULL_BOTTOM + 0.5, RIM_Z, 3.5))
    # motor mounts: outside spacer boss, inside cradle
    for x, s in motor_positions():
        y_out0, y_out1 = sorted((s * (HULL_HALF - 0.2), s * WHEEL_Y0))
        add.append(cyl_y(y_out0, y_out1, x, AXLE_Z, 6.0))
        if static:                        # solid screw boss for an M3 x 30 wheel screw
            yb0, yb1 = sorted((s * 20.5, s * (HULL_HALF - HULL_WALL + 0.1)))
            add.append(cyl_y(yb0, yb1, x, AXLE_Z, 4.5))
            continue
        yi0, yi1 = sorted((s * 3.0, s * (HULL_HALF - HULL_WALL + 0.1)))
        cradle = box(x - N20_W / 2 - 1.4, x + N20_W / 2 + 1.4, yi0, yi1, HULL_BOTTOM + 1, AXLE_Z + 2.0)
        cradle = cradle - box(x - N20_W / 2 - 0.1, x + N20_W / 2 + 0.1, yi0 - 1, yi1 + 1,
                              AXLE_Z - N20_H / 2 - 0.1, AXLE_Z + 10)
        add.append(cradle)
    # winch pocket walls (only if the RC carries a real winch - it doesn't from v0.9)
    if static or RC_WINCH:
        px0, px1, py0, py1, pz0, pz1 = WINCH_POCKET
        add.append(box(px0 - 2.0, 91.0, py0 - 2.0, py1 + 2.0, HULL_BOTTOM + 0.5, pz1 + 2.0) ^ HULL_OUTER)
    # front step (orange step-plate on the real one) and rear bumper / tow hitch
    add.append(box(86.0, 94.0, -24.0, 24.0, 47.0, 50.0))
    # winch tray / front bumper the winch screws down onto (2 x M2 holes)
    add.append(box(WINCH_POCKET[0], 93.5, -22.6, 22.6, HULL_BOTTOM, HULL_BOTTOM + 2.3))
    add.append(box(-93.0, -88.0, -24.0, 24.0, 33.0, 38.0))
    # ledges that carry the electronics tray above the battery
    for s in (() if static else (-1, 1)):
        y0, y1 = sorted((s * (HULL_HALF - HULL_WALL + 0.1), s * (HULL_HALF - HULL_WALL - 1.6)))
        add.append(box(-36.0, 36.0, y0, y1, 47.0, 48.6))
    # battery corral
    if not static:
        add.append(box(-34.0, 30.0, -18.6, 18.6, HULL_BOTTOM + 1, HULL_BOTTOM + 7) -
                   box(-32.6, 28.6, -17.2, 17.2, HULL_BOTTOM, HULL_BOTTOM + 8))
        # boss for the power button nut
        add.append(cyl_z(-66.0, 0.0, HULL_BOTTOM + 0.5, HULL_BOTTOM + 4.0, 10.0))
    hull = tub + union(add)

    cut = []
    if static:
        for x, s in motor_positions():
            y0, y1 = sorted((s * 21.5, s * (WHEEL_Y0 + 1)))
            cut.append(cyl_y(y0, y1, x, AXLE_Z, 1.25, 20))          # M3 self-tap pilot
        cut.append(box(*WINCH_POCKET))
        return hull - union(cut)
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            cut.append(cyl_z(x, y, HULL_BOTTOM - 1, RIM_Z + 1, 1.7, seg=20))
            cut.append(cyl_z(x, y, HULL_BOTTOM - 1, HULL_BOTTOM + 4.0, 3.2, seg=24))
    for x, s in motor_positions():
        y0, y1 = sorted((s * 20.0, s * (WHEEL_Y0 + 1)))
        cut.append(cyl_y(y0, y1, x, AXLE_Z, SHAFT_R + 0.2, 20))
        y0, y1 = sorted((s * (HULL_HALF - HULL_WALL - 1), s * (HULL_HALF - HULL_WALL + ORING_D)))
        cut.append(cyl_y(y0, y1, x, AXLE_Z, ORING_R, 32))
    if RC_WINCH:
        cut.append(box(*WINCH_POCKET))
        for y in (-12.0, 12.0):
            cut.append(cyl_z(82.0, y, HULL_BOTTOM - 1, HULL_BOTTOM + 3, 0.8, seg=12))
        cut.append(cyl_x(60.0, WINCH_POCKET[0] + 1, 0.0, 43.0, 1.5, 16))  # winch lead
    # power button hole through the floor (12 mm IP67 latching button)
    cut.append(cyl_z(-66.0, 0.0, HULL_BOTTOM - 1, HULL_BOTTOM + 6, 6.1, seg=48))
    return hull - union(cut)


# --------------------------------------------------------------------------
# GASKET (TPU) and DECK LID (PLA)
# --------------------------------------------------------------------------
def make_gasket():
    g = box(-90.7, 90.7, -HULL_HALF + 0.3, HULL_HALF - 0.3, 0, GASKET_T) - \
        box(-91 + LIP + 0.2, 91 - LIP - 0.2, -HULL_HALF + LIP + 0.2, HULL_HALF - LIP - 0.2, -1, 2)
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            g = g + cyl_z(x, y, 0, GASKET_T, 4.2)
            g = g - cyl_z(x, y, -1, 2, 1.7, seg=20)
    return g


def make_lid(static=False):
    """Deck lid / cab floor, modelled in place (z 65..67). Static: plain floor."""
    lid = box(-90.7, 90.7, -HULL_HALF + 0.3, HULL_HALF - 0.3, LID_Z0, LID_Z1)
    if static:
        return lid
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            lid = lid + cyl_z(x, y, LID_Z1 - 0.1, LID_Z1 + 6.0, 3.0)
    cut = []
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            cut.append(cyl_z(x, y, LID_Z0 - 1, LID_Z1 + 7, 1.25, seg=20))   # M3 self-tap
    for front in (True, False):
        for s in (-1, 1):
            cut.append(cyl_z(duct_bottom_x(front), s * DUCT_DROP_Y, LID_Z0 - 1, LID_Z1 + 1, 1.9, seg=20))
    cut.append(cyl_z(FRIDGE_LED[0], FRIDGE_LED[1], LID_Z0 - 1, LID_Z1 + 1, 1.2, seg=16))
    cut.append(cyl_z(SPARE_HOLE[0], SPARE_HOLE[1], LID_Z0 - 1, LID_Z1 + 1, 2.5, seg=24))
    return lid - union(cut)


# --------------------------------------------------------------------------
# UPPER BODY (cab)
# --------------------------------------------------------------------------
def front_prism(pts_yz, x0=-120.0, x1=120.0):
    """Extrude a polygon drawn in the Y-Z plane along X."""
    return CS([pts_yz]).extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, 0, 0])


def shoulder_cut(grow=0.0):
    """Region below the 45 deg shoulder (both sides), outside the hull line."""
    out = []
    for s in (1, -1):
        y0 = OUTER_Y0 - 0.01
        k = (SHOULDER_Z - SHOULDER_HULL_Z) / (CAB_HALF - OUTER_Y0)
        pts = [(y0, -5.0), (CAB_HALF + 0.01, -5.0), (CAB_HALF + 0.01, SHOULDER_Z + grow),
               (y0, SHOULDER_HULL_Z + grow)]
        if s < 0:
            pts = [(-y, z) for y, z in reversed(pts)]
        out.append(front_prism(pts))
    return union(out)


def roof_chamfer_cut(grow=0.0):
    out = []
    for s in (1, -1):
        y0 = CAB_HALF - ROOF_CHAMFER - grow * 1.0
        pts = [(y0, ROOF_Z + 5), (y0, ROOF_Z + 0.01 - grow * 0.0), (CAB_HALF + 0.01, ROOF_Z - ROOF_CHAMFER - grow),
               (CAB_HALF + 9, ROOF_Z - ROOF_CHAMFER - grow), (CAB_HALF + 9, ROOF_Z + 5)]
        pts = [(y, z) for y, z in pts]
        if s < 0:
            pts = [(-y, z) for y, z in reversed(pts)]
        out.append(front_prism(pts))
    return union(out)


def fender_quad(s):
    """Front-view section of the flared fender ledge (45 deg top, flat underside)."""
    q = [(CAB_HALF - 0.5, FENDER_Z[0]), (FENDER_Y, FENDER_Z[0]),
         (FENDER_Y, FENDER_Z[0] + 1.0), (CAB_HALF - 0.5, FENDER_Z[1])]
    return q if s > 0 else [(-y, z) for y, z in reversed(q)]


def fenders(inner=False):
    sil = CS([side_silhouette()])
    if inner:
        sil = sil.offset(-CAB_WALL, mf.JoinType.Miter)
    length = side_prism_cs(sil, -70, 70)
    out = []
    for s in (1, -1):
        cs = CS([fender_quad(s)])
        if inner:
            cs = cs.offset(-CAB_WALL, mf.JoinType.Miter)
            cs = cs + CS([[(s * (CAB_HALF - 2.5), FENDER_Z[0] + 1.6), (s * (CAB_HALF + 0.5), FENDER_Z[0] + 1.6),
                           (s * (CAB_HALF + 0.5), FENDER_Z[1] - 4.0), (s * (CAB_HALF - 2.5), FENDER_Z[1] - 4.0)]
                          if s > 0 else
                          [(s * (CAB_HALF + 0.5), FENDER_Z[0] + 1.6), (s * (CAB_HALF - 2.5), FENDER_Z[0] + 1.6),
                           (s * (CAB_HALF - 2.5), FENDER_Z[1] - 4.0), (s * (CAB_HALF + 0.5), FENDER_Z[1] - 4.0)]])
        out.append(CS.extrude(cs, 240).rotate([90, 0, 90]).translate([-120, 0, 0]) ^ length)
    return union(out)


def cab_outer():
    sil = CS([side_silhouette()])
    pods = [side_prism_cs(sil, OUTER_Y0, CAB_HALF), side_prism_cs(sil, -CAB_HALF, -OUTER_Y0)]
    centre = side_prism(centre_silhouette(), -OUTER_Y0, OUTER_Y0)
    return union(pods + [centre]) - shoulder_cut() - roof_chamfer_cut() + fenders()


def cab_inner():
    sil_in = CS([side_silhouette()]).offset(-CAB_WALL, mf.JoinType.Miter)
    body = side_prism_cs(sil_in, -CAB_HALF + CAB_WALL, CAB_HALF - CAB_WALL)
    body = body - shoulder_cut(CAB_WALL * 1.414) - roof_chamfer_cut(CAB_WALL * 1.414)
    # keep a wall between the side pods and the hull below the lid
    body = body - (box(-120, 120, -OUTER_Y0 - CAB_WALL, OUTER_Y0 + CAB_WALL, 0, LID_Z1) -
                   box(-120, 120, -OUTER_Y0 + HULL_WALL, OUTER_Y0 - HULL_WALL, 0, LID_Z1 + 1))
    body = body + fenders(inner=True)
    cen = [(-91.0 + HULL_WALL, LID_Z1 - 2), (front_x(LID_Z1) - HULL_WALL - 1.5, LID_Z1 - 2),
           (front_x(SHOULDER_Z + 6) - 3.0, SHOULDER_Z + 6), (-91.0 + HULL_WALL, SHOULDER_Z + 6)]
    # ^ clear the middle of the cab right up past the wheel-arch tops, so the
    #   arch humps only sit at the sides over the tyres (not a full-width deck)
    centre = side_prism(cen, -OUTER_Y0 + HULL_WALL, OUTER_Y0 - HULL_WALL)
    return body + centre


# --------------------------------------------------------------------------
# Windows: every opening is defined in its own wall frame (u, v in the wall
# plane, w through the wall: w=0 flange inside, 0.8 inner face, 2.4 outside).
# The same definition cuts the opening and makes the clip-in PETG pane.
# --------------------------------------------------------------------------
PANE_FLANGE_T = 0.8
PANE_FLANGE_W = 1.2         # flange overlap on the inside face
PANE_CLEAR = 0.12           # plug clearance per side
PANE_RIB_R = 0.4            # crush ribs on the plug edges -> firm click fit
# Clearer PETG panes: fully solid, every line the same way (no infill pattern
# scattering light). Hotter / slower / less fan for the PETG slot is set in
# bambu_3mf.FILAMENT_OVERRIDES.
PANE_CLEAR_SETTINGS = {"sparse_infill_density": "100%", "wall_loops": "2",
                       "internal_solid_infill_pattern": "alignedrectilinear",
                       "top_surface_pattern": "alignedrectilinear",
                       "bottom_surface_pattern": "alignedrectilinear"}


def _frame(kind):
    """3x4 matrix (columns = world images of local u, v, w; then origin)."""
    if kind in ("L", "R"):
        s = 1.0 if kind == "L" else -1.0
        y0 = s * (CAB_HALF - CAB_WALL - PANE_FLANGE_T)
        return np.array([[-s, 0, 0, 0], [0, 0, s, y0], [0, 1, 0, 0]], dtype=float)
    if kind == "rear":
        x0 = -91.0 + CAB_WALL + PANE_FLANGE_T
        return np.array([[0, 0, -1, x0], [-1, 0, 0, 0], [0, 1, 0, 0]], dtype=float)
    k = math.hypot(1.0, RAKE)                               # raked front face
    t = np.array([-RAKE, 0.0, 1.0]) / k                    # up the face
    n = np.array([1.0, 0.0, RAKE]) / k                     # outward normal
    o = np.array([NOSE[0], 0.0, NOSE[1]]) - (CAB_WALL + PANE_FLANGE_T) * n
    return np.array([[0, t[0], n[0], o[0]], [1, t[1], n[1], o[1]], [0, t[2], n[2], o[2]]], dtype=float)


def _face_v(z):
    """Distance up the raked front face from the nose for height z."""
    return (z - NOSE[1]) * math.hypot(1.0, RAKE)


def window_list():
    """(name, frame, outline in u, v)."""
    wz0, wz1 = 92.5, 112.5
    side = {
        "cab door": [(33.0, wz0), (front_x(wz0) - 11.0, wz0), (front_x(wz1) - 11.0, wz1), (33.0, wz1)],
        "rear side 1": [(-26.0, wz0), (10.8, wz0), (10.8, wz1), (-26.0, wz1)],
        "rear side 2": [(-72.4, wz0), (-35.5, wz0), (-35.5, wz1), (-72.4, wz1)],
    }
    out = []
    for name, pts in side.items():
        for kind in ("L", "R"):
            s = 1.0 if kind == "L" else -1.0
            out.append(("%s %s" % (name, kind), kind, [(-s * x, z) for x, z in pts]))
    v0, v1 = _face_v(92.0), _face_v(119.0)
    out.append(("windscreen", "front", [(-18.0, v0), (18.0, v0), (18.0, v1), (-18.0, v1)]))
    v0, v1 = _face_v(97.0), _face_v(117.5)
    for s, kind in ((1, "L"), (-1, "R")):
        y0, y1 = sorted((s * 24.0, s * 38.0))
        out.append(("corner %s" % kind, "front", [(y0, v0), (y1, v0), (y1, v1), (y0, v1)]))
    out.append(("rear door", "rear", [(-14.0, 98.0), (14.0, 98.0), (14.0, 121.0), (-14.0, 121.0)]))
    return out


def _poly_ccw(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else list(reversed(pts))


def window_cut(kind, pts):
    m = CS([_poly_ccw(pts)]).extrude(7.0).translate([0, 0, -2.0])
    return m.transform(_frame(kind))


def make_pane(pts):
    """Clip-in window pane in its local frame, flange down (print as is)."""
    cs = CS([_poly_ccw(pts)])
    plug = cs.offset(-PANE_CLEAR, mf.JoinType.Miter)
    ribs = []
    P = _poly_ccw(pts)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 8:
            continue
        for f in (0.3, 0.7):
            ribs.append(CS.circle(PANE_RIB_R, 16).translate([x0 + (x1 - x0) * f, y0 + (y1 - y0) * f]))
    plug = plug + (union_cs(ribs) ^ cs.offset(PANE_RIB_R, mf.JoinType.Miter)) if ribs else plug
    wall = CAB_WALL
    flange = cs.offset(PANE_FLANGE_W, mf.JoinType.Miter).extrude(PANE_FLANGE_T)
    body = plug.extrude(wall - 0.05).translate([0, 0, PANE_FLANGE_T])
    return flange + body


def union_cs(items):
    out = items[0]
    for c in items[1:]:
        out = out + c
    return out


# --------------------------------------------------------------------------
# Sherp Australia logo badge (gold logo raised on a blue plate that drops
# into a recess on the roof). Traced from the logo PNG in ./reference.
# --------------------------------------------------------------------------
LOGO_PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference", "sherp_australia_logo.png")
LOGO_SIZE = 60.0            # mm, logo's longest side
BADGE = (66.0, 66.0)        # blue plate (x along the vehicle, y across)
BADGE_T, LOGO_T = 0.8, 0.6
BADGE_POS = (-50.0, 0.0)    # on the flat rear roof, between the A/C and the beacon
BADGE_CLEAR = 0.15


def logo_cross_section():
    import cv2
    img = cv2.imread(LOGO_PNG, cv2.IMREAD_COLOR)
    b, g, r = cv2.split(img.astype(np.int16))
    mask = ((r > 110) & (r - b > 60)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ys, xs = np.nonzero(mask)
    c0, c1, r0, r1 = xs.min(), xs.max(), ys.min(), ys.max()
    scale = LOGO_SIZE / max(c1 - c0, r1 - r0)
    cc, rc = (c0 + c1) / 2.0, (r0 + r1) / 2.0
    contours, hier = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    polys = []
    for i, c in enumerate(contours):
        c = cv2.approxPolyDP(c, 0.8, True).reshape(-1, 2)
        if len(c) < 3:
            continue
        depth, j = 0, hier[0][i][3]
        while j != -1:
            depth, j = depth + 1, hier[0][j][3]
        # image up -> +x (towards the front), image right -> -y
        pts = [((rc - row) * scale, -(col - cc) * scale) for col, row in c]
        pts = _poly_ccw(pts)
        if depth % 2 == 1:
            pts = list(reversed(pts))
        polys.append(pts)
    return CS(polys)


def make_badge():
    """Returns (blue plate, gold logo) modelled with the plate on z=0."""
    plate = box(-BADGE[0] / 2, BADGE[0] / 2, -BADGE[1] / 2, BADGE[1] / 2, 0, BADGE_T)
    logo = logo_cross_section().extrude(LOGO_T).translate([0, 0, BADGE_T])
    return plate, logo


def make_cab(static=False, details=True):
    """static=True: no wiring conduits or wire holes (light bezels stay as detail).
    details=False: no light pockets or badge recess (the static cab gets
    printed-in multi-colour lights and logo instead - make_static_cab)."""
    cab = cab_outer() - cab_inner()
    # solid fender ledges: hollow ones leave ceilings inside the cab that
    # roof-down printing can only support from the cab itself
    cab = cab + (fenders(inner=True) ^ cab_outer())
    add = []
    for front in (() if static else (True, False)):
        for s in (-1, 1):
            add.append(capsule_chain(conduit_path(front, s), DUCT_OR) ^ cab_outer())
    if add:
        cab = cab + union(add)

    cut = []
    for front in (() if static else (True, False)):
        for s in (-1, 1):
            cut.append(capsule_chain(conduit_path(front, s), DUCT_IR, 16))
    # all windows (side, windscreen, corner, rear door) - see window_list()
    for _name, kind, pts in window_list():
        cut.append(window_cut(kind, pts))

    def on_face(z0, z1, depth_in=5.0, depth_out=5.0):
        return [(front_x(z0) - depth_in, z0), (front_x(z0) + depth_out, z0),
                (front_x(z1) + depth_out, z1), (front_x(z1) - depth_in, z1)]
    # lights: headlights on the front corners, tail + work lights on the rear
    for s in ((-1, 1) if details else ()):
        y = s * DUCT_POD_Y
        fx = front_x(LIGHT_Z)
        cut.append(side_prism(on_face(LIGHT_Z - 2.2, LIGHT_Z + 2.2, 0.5, 5), y - 3.0, y + 3.0))
        cut.append(side_prism(on_face(LIGHT_Z - 0.8, LIGHT_Z + 0.8, 0.5 + LED_POCKET[2], 5), y - 1.2, y + 1.2))
        if not static:
            cut.append(cyl_x(front_duct_x(LIGHT_Z), fx, y, LIGHT_Z, WIRE_R, 16))
        for z, h, w in ((LIGHT_Z, 3.5, 2.5), (WORKLIGHT_Z, 2.5, 3.5)):
            cut.append(box(-96.0, -90.5, y - w, y + w, z - h, z + h))
            cut.append(box(-96.0, -90.5 + LED_POCKET[2], y - 1.2, y + 1.2, z - 1.0, z + 1.0))
            if not static:
                cut.append(cyl_x(-92.0, REAR_DUCT_X, y, z, WIRE_R, 16))
    # front door outline (0.6 mm groove)
    for z in (NOSE[1] + 1.0, 120.2):
        cut.append(side_prism(on_face(z - 0.4, z + 0.4, 0.6, 3), -22.0, 22.0))
    for y in (-22.0, 22.0):
        cut.append(side_prism(on_face(NOSE[1] + 1.0, 120.6, 0.6, 3), y - 0.4, y + 0.4))
    # recess for the Sherp Australia logo badge
    bx, by = BADGE_POS
    if details:
        cut.append(box(bx - BADGE[0] / 2 - BADGE_CLEAR, bx + BADGE[0] / 2 + BADGE_CLEAR,
                       by - BADGE[1] / 2 - BADGE_CLEAR, by + BADGE[1] / 2 + BADGE_CLEAR,
                       ROOF_Z - BADGE_T, ROOF_Z + 1))
    # side vent panel between the wheels (orange on the real one)
    for s in (-1, 1):
        for i in range(4):
            z = SHOULDER_Z + 1.2 + i * 1.6
            y0, y1 = sorted((s * (CAB_HALF - 0.6), s * (CAB_HALF + 1)))
            cut.append(box(-11.0, 11.0, y0, y1, z, z + 0.7))
    return cab - union(cut)


# --------------------------------------------------------------------------
# WHEELS: PLA hub + TPU tyre + PLA cap
# --------------------------------------------------------------------------
HUB_R = 17.0
HUB_FLANGE_R, HUB_FLANGE_T = 19.5, 1.6
CAP_T = 1.6
KEYS, KEY_H, KEY_W = 8, 1.0, 2.4
TYRE_FIT = 0.05
SPIGOT_R, SPIGOT_H = 12.0, 2.0
TYRE_OD_R = TYRE_R - 0.3
TYRE_LEN = TYRE_W - HUB_FLANGE_T


def make_hub(static=False):
    """static=True: round bore for an M3 x 30 screw into the hull boss, head
    hidden under the cap."""
    w = TYRE_W
    hub = cyl_z(0, 0, 0, HUB_FLANGE_T, HUB_FLANGE_R, seg=96) + cyl_z(0, 0, 0, w, HUB_R, seg=96)
    for i in range(KEYS):
        hub = hub + box(HUB_R - 0.5, HUB_R + KEY_H, -KEY_W / 2, KEY_W / 2,
                        HUB_FLANGE_T, w - 0.6).rotate([0, 0, 360.0 / KEYS * i])
    hub = hub - cyl_z(0, 0, w - SPIGOT_H, w + 1, SPIGOT_R, seg=64)
    for i in range(6):
        a = math.radians(60 * i + 30)
        hub = hub - cyl_z(8.0 * math.cos(a), 8.0 * math.sin(a), 3.0, w + 1, 2.6, seg=24)
    if static:
        hub = hub - cyl_z(0, 0, -1, w + 1, 1.7, seg=24)
        return hub - cyl_z(0, 0, w - SPIGOT_H - 2.6, w + 1, 3.1, seg=32)
    # N20 D-shaft bore (3 mm, flat at 2.5): press fit, a drop of CA to finish
    bore = cyl_z(0, 0, -1, 12.0, 1.55, seg=32) ^ box(-2, 1.05, -2, 2, -2, 13)
    hub = hub - bore
    hub = hub - cyl_z(0, 0, 12.0, w + 1, 1.6, seg=16)
    return hub


def make_cap():
    t = CAP_T
    cap = cyl_z(0, 0, 0, t, HUB_FLANGE_R, seg=96)
    cap = cap + cyl_z(0, 0, t, t + SPIGOT_H - 0.2, SPIGOT_R - 0.12, seg=64)
    cap = cap - (cyl_z(0, 0, -1, 0.6, 16.5, seg=96) - cyl_z(0, 0, -2, 1, 8.0, seg=64))
    for i in range(8):
        a = math.radians(45 * i)
        cap = cap + cyl_z(12.2 * math.cos(a), 12.2 * math.sin(a), 0, 0.7, 1.3, seg=16)
    for r0, r1 in ((5.0, 5.6), (9.0, 9.6)):            # concentric rings on the disc
        cap = cap - (cyl_z(0, 0, -1, 0.4, r1, seg=64) - cyl_z(0, 0, -2, 1, r0, seg=64))
    cap = cap - cyl_z(0, 0, -1, 0.5, 3.0, seg=32)
    return cap


PADDLES = 24                 # real tyre: ~24-26 straight paddle blades
PADDLE_T = 1.8               # blade thickness (~40 mm real)
PADDLE_H = 3.4               # blade height above the carcass (~75 mm real)


def make_tyre(ext=0.0, rr=7.0, wall=0.0, vent=True):
    """SHERP-style balloon tyre: round carcass with straight paddle blades
    across the tread that run down the shoulders as pointed teeth.
    ext > 0: the tyre is that much wider on the OUTSIDE only - it fits the same
    rim (same keyed bore and bead length) and its outer sidewall bulges past
    the rim face, wrapping round the hub cap like the real low-pressure tyres."""
    L = TYRE_LEN + ext
    Lb = TYRE_LEN                            # keyed bore length (fits the rim)
    ro = TYRE_OD_R
    rb = ro - PADDLE_H                       # carcass radius
    # carcass profile (r, z): 45 deg start at the bed, then a quarter round
    prof = [(HUB_R - 1.0, 0.0), (rb - rr * (2 - math.sqrt(2)) - 2.05, 0.0)]
    for a in np.linspace(-45, 0, 7):
        prof.append((rb - rr + rr * math.cos(math.radians(a)), rr + rr * math.sin(math.radians(a))))
    for a in np.linspace(0, 45, 7):
        prof.append((rb - rr + rr * math.cos(math.radians(a)), L - rr + rr * math.sin(math.radians(a))))
    prof += [(rb - rr * (2 - math.sqrt(2)) - 2.05, L), (HUB_R - 1.0, L)]
    body = CS([prof]).revolve(128)
    # one paddle blade, in the (r, z) plane, extruded tangentially
    blade = [(rb - 6.5, 0.4), (rb - 2.5, 0.4), (ro - 1.4, 2.6), (ro, 4.5),
             (ro, L - 4.5), (ro - 1.4, L - 2.6), (rb - 2.5, L - 0.4), (rb - 6.5, L - 0.4)]
    # local: x = radius, y = tangential, z = axial
    p = CS([blade]).extrude(PADDLE_T).rotate([90, 0, 0]).translate([0, PADDLE_T / 2, 0])
    paddles = union([p.rotate([0, 0, 360.0 / PADDLES * k]) for k in range(PADDLES)])
    tyre = body + paddles
    if wall:
        # Hollow carcass (v0.9): a designed cavity leaves `wall` mm of TPU on the
        # sidewalls and under the tread, so the slicer can't stiffen it with
        # infill. The cavity roof follows the top shoulder down to 45 deg and
        # then runs at 45 deg down to the bore ring, so it prints with no
        # support. A vent through the bore ring lets air out as it squashes.
        r_ring = HUB_FLANGE_R + 0.6 + 1.6 if ext > 0 else HUB_R + KEY_H + 0.25 + 1.6
        r_top = rb - wall
        inner = CS([prof]).offset(-wall, mf.JoinType.Round)
        keep = CS([[(r_ring, wall), (r_top + 5, wall), (r_top + 5, L - wall),
                    (r_top, L - wall), (r_ring, L - wall - (r_top - r_ring))]])
        cavity = (inner ^ keep).revolve(128)
        tyre = tyre - cavity
        if vent:   # shelf model: lets the air out so it squashes right down
            vz = wall + 2.0
            tyre = tyre - cyl_x(HUB_R - 2, r_ring + 0.5, 0, vz, 0.8, 16)
    bore = cyl_z(0, 0, -1, Lb + 1, HUB_R - TYRE_FIT, seg=96)
    for i in range(KEYS):
        bore = bore + box(HUB_R - 1, HUB_R + KEY_H + 0.25, -KEY_W / 2 - 0.2, KEY_W / 2 + 0.2,
                          -1, Lb + 1).rotate([0, 0, 360.0 / KEYS * i])
    if ext > 0:   # open past the rim face so the hub cap sits recessed inside the tyre
        bore = bore + cyl_z(0, 0, Lb - 0.01, L + 1, HUB_FLANGE_R + 0.6, seg=96)
    return tyre - bore


# --------------------------------------------------------------------------
# Roof and interior details
# --------------------------------------------------------------------------
RACK_LEN = 2 * (DUCT_POD_Y + 2.0)


def make_lightbar():
    """Front roof light bar (3 LEDs) with a spotlight on each end."""
    L, D, H = RACK_LEN, 6.0, 4.6
    rack = box(-D / 2, D / 2, -L / 2, L / 2, 0, H)
    spot_r, spot_z = 3.2, H + 3.0
    for y in (-DUCT_POD_Y, DUCT_POD_Y):
        rack = rack + cyl_x(-3.0, D / 2 + 1.0, y, spot_z, spot_r, 40) + \
            box(-2.0, 2.0, y - 2.0, y + 2.0, H - 0.1, spot_z)
    cut = [box(-1.3, 1.3, -L / 2 - 1, L / 2 + 1, -1, 2.4)]
    for y in (-16.0, 0.0, 16.0):
        cut.append(box(D / 2 - LED_POCKET[2], D / 2 + 1, y - 1.2, y + 1.2, 2.6, 4.2))
        cut.append(cyl_x(0, D / 2, y, 3.4, 0.7, 12))
        cut.append(cyl_z(0, y, 0, 3.8, 0.7, seg=12))
    for y in (-DUCT_POD_Y, DUCT_POD_Y):
        cut.append(cyl_x(D / 2 + 0.2, D / 2 + 2, y, spot_z, 2.4, 32))
        cut.append(box(D / 2 + 0.2 - LED_POCKET[2], D / 2 + 2, y - 1.2, y + 1.2, spot_z - 0.8, spot_z + 0.8))
        cut.append(cyl_x(-0.5, D / 2 + 0.5, y, spot_z, 0.8, 12))
        cut.append(cyl_z(-0.5, y, 0, spot_z + 0.5, 0.8, seg=12))
    return rack - union(cut)


def make_aircon():
    """Roof A/C unit (factory option)."""
    a = box(-15, 15, -20, 20, 0, 6.0) + box(-13, 13, -18, 18, 6.0, 7.0)
    for i in range(7):
        y = -15 + i * 5
        a = a - box(-10, 10, y - 0.5, y + 0.5, 6.4, 8)
    return a


def make_beacon():
    b = cyl_z(0, 0, 0, 2.0, 3.6, seg=40) + cyl_z(0, 0, 2.0, 5.5, 2.8, seg=40)
    b = b - box(-1.2, 1.2, -0.8, 0.8, 5.5 - LED_POCKET[2], 6)
    return b - cyl_z(0, 0, -1, 6, 0.8, seg=12)


def make_dummy_winch():
    """Printed stand-in for the EY RC winch (static display): ~38 x 16 x 15 mm.
    Local: x forward, y across, base on z=0, front face at x=+8."""
    w = box(-8, 4, -12, 12, 0, 10)                                   # gearbox/control box
    for s in (-1, 1):                                                 # motor + brake end bells
        y0, y1 = sorted((s * 12, s * 19))
        w = w + cyl_y(y0, y1, -1.5, 7.0, 6.5, 40)
    w = w + cyl_y(-12, 12, 2.5, 6.0, 5.0, 40)                         # rope drum
    for i in range(7):                                                # rope wraps
        y = -10.5 + i * 3.5
        w = w + cyl_y(y, y + 1.6, 2.5, 6.0, 5.6, 32)
    w = w + box(6.5, 8.5, -9, 9, 2.0, 10.0) - box(6.0, 9.0, -4.5, 4.5, 4.5, 7.5)   # fairlead
    w = w + box(8.5, 11.0, -1.5, 1.5, 5.0, 7.0)                       # hook
    return w ^ box(-20, 20, -20, 20, 0, 16)


def make_fridge():
    L, W, H = FRIDGE
    f = box(-L / 2, L / 2, -W / 2, W / 2, 0, H)
    f = f - (box(-L / 2 - 1, L / 2 + 1, -W / 2 - 1, W / 2 + 1, H - 5.4, H - 4.8) -
             box(-L / 2 + 0.5, L / 2 - 0.5, -W / 2 + 0.5, W / 2 - 0.5, 0, H))
    f = f + box(-L / 2 - 1.0, -L / 2, -5.0, 5.0, H - 4.0, H - 2.5)
    lx = FRIDGE_LED[0] - FRIDGE_POS[0]
    f = f - box(lx - 1.2, lx + 1.2, -0.8, 0.8, H - LED_POCKET[2], H + 1)
    f = f - cyl_z(lx, 0, -1, H + 1, 0.8, seg=12)
    for i in range(4):
        x = 4 + i * 2.5
        f = f - box(x, x + 1.2, W / 2 - 0.5, W / 2 + 1, 3, 9)
    return f


SEAT_W = 22.0      # ~480 mm real
SEAT_D = 22.0      # cushion depth ~480 mm
SEAT_H = 20.5      # cushion top above the floor ~450 mm
SEAT_BACK = 47.0   # top of the headrest above the floor ~1030 mm


def make_seat():
    """Bucket-style seat facing +x, origin at the floor under the backrest."""
    w = SEAT_W / 2
    base = box(2.0, SEAT_D - 3.0, -w + 2.0, w - 2.0, 0, SEAT_H - 5.0)           # pedestal
    cushion = box(0, SEAT_D, -w, w, SEAT_H - 5.0, SEAT_H)
    bolsters = union([box(0, SEAT_D - 2, s * w - (1.6 if s > 0 else 0), s * w + (0 if s > 0 else 1.6),
                          SEAT_H, SEAT_H + 1.6) for s in (-1, 1)])
    # backrest reclined ~8 deg, hinged at its bottom-front edge on the cushion
    back = box(-4.5, 0, -w, w, 0, SEAT_BACK - 7.0 - (SEAT_H - 5.0)).rotate([0, -8, 0])
    back = back.translate([0.8, 0, SEAT_H - 5.0])
    hx = back.bounding_box()[0] + 0.5
    head = box(hx, hx + 4.0, -w + 4.5, w - 4.5, SEAT_BACK - 8.0, SEAT_BACK)
    return union([base, cushion, bolsters, back, head]).translate([4.0, 0, 0])


def make_tray():
    """Electronics tray: sits on the ledges above the battery (z 48.6)."""
    w = 2 * (HULL_HALF - HULL_WALL) - 0.6
    t = box(-35.5, 35.5, -w / 2, w / 2, 0, 1.6)
    for x in range(-30, 31, 10):           # zip-tie / wire slots
        t = t - box(x - 1.5, x + 1.5, -w / 2 + 3, -w / 2 + 5, -1, 3)
        t = t - box(x - 1.5, x + 1.5, w / 2 - 5, w / 2 - 3, -1, 3)
    return t - box(-8, 8, -6, 6, -1, 3)


# --------------------------------------------------------------------------
# Float check
# --------------------------------------------------------------------------
PLA, TPU = 1.24e-3, 1.21e-3            # g/mm3


def printed_mass(man, density, wall=1.6, infill=0.10):
    v, a = man.volume(), man.surface_area()
    shell = min(v, a * wall / 2)
    return density * (shell + infill * max(v - shell, 0))


HARDWARE_G = {
    "4 x N20 gear motor": 40, "2S 1000 mAh LiPo": 55,
    "ESP32-S3 SuperMini": 3, "2 x TB6612 driver": 6, "5 V buck": 3,
    "USB-C 2S charger": 5, "IP67 button": 8, "4 x M3x40 screws": 8,
    "wire, LEDs, glue": 15,
}


def float_check(mass_g, buoy_solid):
    def disp(zw):
        return (buoy_solid ^ box(-200, 200, -200, 200, -1, zw)).volume() * 1e-3
    lo, hi = 0.0, RIM_Z + 40
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if disp(mid) < mass_g else (lo, mid)
    return (lo + hi) / 2


# --------------------------------------------------------------------------
# Export helpers
# --------------------------------------------------------------------------
def to_trimesh(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                           faces=np.asarray(mesh.tri_verts), process=False)


def lay_flat(man, flip=False):
    if flip:
        man = man.rotate([180, 0, 0])
    bb = man.bounding_box()
    return man.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])


BED, BED_MARGIN = 256.0, 5.0


def place(parts_xy):
    out, boxes = [], []
    for item in parts_xy:
        name, m, x, y, ext = item[:5]
        extra = item[5] if len(item) > 5 else {}
        bb = m.bounding_box()
        mm = m.translate([x - bb[0], y - bb[1], 0])
        b = mm.bounding_box()
        assert b[0] >= BED_MARGIN - 1e-6 and b[1] >= BED_MARGIN - 1e-6 and \
            b[3] <= BED - BED_MARGIN + 1e-6 and b[4] <= BED - BED_MARGIN + 1e-6, \
            "%s off the bed: %s" % (name, [round(v, 1) for v in b])
        for n2, b2 in boxes:
            if b[0] < b2[3] + 2 and b2[0] < b[3] + 2 and b[1] < b2[4] + 2 and b2[1] < b[4] + 2:
                raise AssertionError("%s overlaps %s" % (name, n2))
        boxes.append((name, b))
        if "__parts__" in extra:
            dx, dy = x - bb[0], y - bb[1]
            extra = dict(extra)
            extra["__parts__"] = [(n, q.translate([dx, dy, 0]), e) for n, q, e in extra["__parts__"]]
        out.append((name, mm, ext, extra))
    return out


def build(static=False):
    parts = dict(hull=make_hull(static), cab=make_cab(static),
                 lid=make_lid(static) if static else make_rc_lid(), gasket=make_gasket(),
                 hub=make_hub(static), tyre=make_tyre(wall=RC_TYRE_WALL, vent=False), cap=make_cap(), rack=make_lightbar(),
                 aircon=make_aircon(), beacon=make_beacon(), fridge=make_fridge(),
                 seat=make_seat(), tray=make_tray(),
                 fridge_pip=make_fridge_pip(open_lid=True, rc=True), cans=make_can_tops(rc=True),
                 usb=make_usb_holder())
    parts["badge_plate"], parts["badge_logo"] = make_badge()
    parts["panes"] = [(name, kind, make_pane(pts)) for name, kind, pts in window_list()]
    p = parts
    asm = {
        "hull": p["hull"], "cab": p["cab"], "lid": p["lid"],
        "gasket": p["gasket"].translate([0, 0, RIM_Z]),
        "lightbar": p["rack"].rotate([0, BATTER_DEG, 0]).translate([RACK_X, 0, roof_z(RACK_X) - 0.2]),
        "aircon": p["aircon"].translate([6.0, 0, ROOF_Z]),
        "beacon": p["beacon"].translate([REAR_DUCT_X, DUCT_POD_Y - 1.5, ROOF_Z]),
        "fridge": union(make_fridge_pip(open_lid=False, rc=True)).translate([FR_POS[0], FR_POS[1], LID_Z1]),
        "cans": p["cans"].translate([FR_POS[0], FR_POS[1], LID_Z1 + FR[2] - FR_CANS_DROP - FR_CANS_T]),
        "usb": p["usb"],
        "winch_plate": make_winch_plate(inset=0.0),
        "tray": p["tray"].translate([0, 0, 48.6]),
        "winch": make_dummy_winch().translate([82.0, 0, HULL_BOTTOM + 2.3]),
        "badge_plate": p["badge_plate"].translate([BADGE_POS[0], BADGE_POS[1], ROOF_Z - BADGE_T]),
        "badge_logo": p["badge_logo"].translate([BADGE_POS[0], BADGE_POS[1], ROOF_Z - BADGE_T]),
    }
    for name, kind, pane in p["panes"]:
        asm["pane_" + name] = pane.transform(_frame(kind))
    cap_out = p["cap"].rotate([180, 0, 0]).translate([0, 0, CAP_T])
    for i, x in enumerate((-AXLE_X, AXLE_X)):
        for side, sgn, rot in (("l", 1, -90), ("r", -1, 90)):
            def put(m, z_off=0.0):
                return m.translate([0, 0, z_off]).rotate([rot, 0, 0]).translate(
                    [x, sgn * (WHEEL_Y0 + 0.5), AXLE_Z])
            asm["hub_%s%d" % (side, i)] = put(p["hub"])
            asm["tyre_%s%d" % (side, i)] = put(p["tyre"], HUB_FLANGE_T)
            asm["cap_%s%d" % (side, i)] = put(cap_out, TYRE_W)
    if static:
        for k in ("gasket", "tray", "usb", "winch_plate"):
            asm.pop(k)
        parts["winch"] = make_dummy_winch()
    else:
        asm.pop("winch")                   # the real EY RC winch goes here
    return parts, asm


def main():
    import shutil
    here = os.path.dirname(os.path.abspath(__file__))
    dirs = {k: os.path.join(here, k) for k in ("stl", "3mf", "renders")}
    for d in dirs.values():
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    print("=== RC / AirLoom display unit ===")
    asm = make_variant(False, dirs)
    print("=== STATIC shelf model (compact, 3 plates) ===")
    make_static_compact(dirs)
    render(asm, dirs["renders"])
    compare_sheet(here, dirs["renders"])
    logo_preview(dirs["renders"])


# --------------------------------------------------------------------------
# STATIC shelf model - compact, 3 plates:
#   1 body + rims + roof parts (blue / black / gold - AMS lite)
#   2 soft TPU tyres
#   3 PETG windows
# Body is 2 pieces: a solid hull with floor, seats, fridge and dummy winch
# fused on, and the cab shell (windows clip in from the inside, then the cab
# is glued down). Wheels: one printed through-axle per axle line runs right
# through the solid hull (57 mm of bearing), both rims push onto its D-shaped
# ends - so each pair of wheels is locked square and can't lean or sag, and
# the pair still rolls together like a real axle.
# --------------------------------------------------------------------------
# Fatter tyres (v0.6): real N1200 tyres bulge to ~700-800 mm under load (front
# photo), vs 600 mm nominal. Same rims/axles - the extra width is all outboard.
STATIC_TYRE_EXT = 5.5     # mm wider on the outside -> 31.2 mm (~690 mm real)
STATIC_TYRE_RR = 9.0      # rounder, fuller shoulders
# Hollow tyres (v0.9): designed wall thickness, printed with 0 % infill
STATIC_TYRE_WALL = 1.0    # shelf model: very soft
RC_TYRE_WALL = 1.4        # RC: it carries ~560 g on 12 mm hubs
AX_R = 3.0          # axle radius (6 mm)
AX_FLAT = 2.3       # D-flat distance from centre (on the -x side)
AX_BORE_R = 3.3     # round bore through the hull: axle turns freely
AX_SOCK = 12.0      # depth of the D-socket in each rim
AX_FIT = 0.1        # rim socket clearance (snug push fit, dab of glue optional)
AX_LEN = 2 * (WHEEL_Y0 + 0.5 + AX_SOCK - 0.5)
# Shelf-model scale: None = as big as fits the 3 plates (1:22 fits); or set a
# smaller scale, e.g. 28.0 for 1:28 (~147 mm long). Window/tyre fits scale too.
STATIC_SCALE = None


# Static cab with the lights and logo printed in (v0.7): one object, 4 colours
# from the AMS lite - blue shell, black light housings / bar / tail lights,
# white lenses, gold roof logo inlaid flush (it prints on the bed, roof down).
# Roof light bar = slim single-row LED bar (like a 4WD roof bar): black
# housing, one continuous white lens, black end caps. It hangs off the front
# of a short blue roof extension, with a gap below it to the sloping roof.
SBAR_X = (57.0, 66.0, 75.0)  # blue mount from the batter .. bar back .. bar front
SBAR_Y = 42.0                # half length (roof chamfers start at 44)
SBAR_H = 4.0                 # bar height (~90 mm real), top flush with the roof
SBAR_CAP = 2.0               # black end caps
SBAR_LENS_H = 2.0            # lens strip height
LENS_RECESS = 0.3            # lenses sit just inside their black bezels
LOGO_INLAY = 0.6             # gold logo depth into the roof (roof wall 1.6)
# A/C prints separately (white) and drops into a locating recess in the roof:
# a tab under the unit fits the recess, so it can only go on square and centred
AC_POS = (6.0, 0.0)
AC_TAB = (12.0, 17.0)        # tab half sizes (x, y); A/C base is 15 x 20
AC_TAB_H = 0.7               # tab height = recess depth (roof wall 1.6)
AC_CLEAR = 0.15              # per side


def make_static_aircon():
    """Roof A/C with a locating tab underneath (base on z=0, tab below)."""
    tx, ty = AC_TAB
    return make_aircon() + box(-tx, tx, -ty, ty, -AC_TAB_H, 0.01)


def ac_recess():
    tx, ty = AC_TAB[0] + AC_CLEAR, AC_TAB[1] + AC_CLEAR
    x, y = AC_POS
    return box(x - tx, x + tx, y - ty, y + ty, ROOF_Z - AC_TAB_H - 0.1, ROOF_Z + 1)


def _on_face(z0, z1, depth_in, depth_out):
    """Side-view quad on the raked front face (x = front_x(z))."""
    return [(front_x(z0) - depth_in, z0), (front_x(z0) + depth_out, z0),
            (front_x(z1) + depth_out, z1), (front_x(z1) - depth_in, z1)]


def make_static_cab():
    """Returns {'blue', 'black', 'white', 'gold'} solids in assembly coordinates;
    they touch but don't overlap, so they print as one multi-colour object."""
    shell = make_cab(static=True, details=False)
    windows = union([window_cut(kind, pts) for _n, kind, pts in window_list()])
    black, white = [], []
    # blue mount: the roof carried forward flat over the batter to the bar
    x0, xb, xf = SBAR_X
    # (filled right down to the windscreen top, so there's no pocket under the
    # bar: printed roof-down that pocket can't be supported from the bed)
    xw, zw = CAB_ROOF_FRONT
    mount = side_prism([(x0, roof_z(x0) - CAB_WALL * 0.6), (xw - 0.3, zw - CAB_WALL * 0.6),
                        (xw, zw), (xw, ROOF_Z), (x0, ROOF_Z)], -SBAR_Y, SBAR_Y)
    shell = shell + (mount - cab_inner() - windows)
    # solid fender ledges: hollow ones leave ceilings inside that roof-down
    # printing can only support from the cab itself
    shell = shell + ((fenders(inner=True) ^ cab_outer()) - windows)
    # slim black bar on its front, one long white lens across the face
    bz = ROOF_Z - SBAR_H
    bar = box(xb - 0.01, xf, -SBAR_Y, SBAR_Y, bz, ROOF_Z)
    lz, lw, lh = ROOF_Z - SBAR_H / 2, SBAR_Y - SBAR_CAP, SBAR_LENS_H / 2
    white.append(box(xf - 1.0, xf - LENS_RECESS, -lw, lw, lz - lh, lz + lh))
    bar = bar - box(xf - LENS_RECESS - 0.01, xf + 1, -lw, lw, lz - lh, lz + lh)
    black.append(bar)
    for s in (-1, 1):
        y = s * DUCT_POD_Y
        # headlight: black housing 0.8 into the wall + 0.8 proud, white lens
        house = side_prism(_on_face(LIGHT_Z - 2.6, LIGHT_Z + 2.6, 0.8, 0.8), y - 3.2, y + 3.2)
        lens = side_prism(_on_face(LIGHT_Z - 1.6, LIGHT_Z + 1.6, 0.4, 0.8 - LENS_RECESS), y - 2.2, y + 2.2)
        pocket = side_prism(_on_face(LIGHT_Z - 1.6, LIGHT_Z + 1.6, -(0.8 - LENS_RECESS) + 0.01, 3), y - 2.2, y + 2.2)
        black.append(house - pocket - lens)
        white.append(lens)
        # tail light: all black, 0.8 into the rear wall + 0.8 proud
        black.append(box(-91.8, -90.2, y - 2.5, y + 2.5, LIGHT_Z - 3.5, LIGHT_Z + 3.5))
    white = union(white)
    black = union(black) - white
    bx, by = BADGE_POS
    gold = logo_cross_section().extrude(LOGO_INLAY + 0.01).translate([bx, by, ROOF_Z - LOGO_INLAY])
    gold = gold ^ shell                          # inlay only (stays inside the roof)
    shell = shell - ac_recess()
    blue = shell - black - white - gold
    return {"blue": blue, "black": black, "white": white, "gold": gold}


def lay_flat_parts(parts, flip=False):
    """lay_flat() for several solids that must keep their relative positions."""
    parts = {k: (m.rotate([180, 0, 0]) if flip else m) for k, m in parts.items()}
    bb = union(list(parts.values())).bounding_box()
    t = [-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]]
    return {k: m.translate(t) for k, m in parts.items()}


# --------------------------------------------------------------------------
# Shelf-model interior (v0.8), modelled on the real N1200 cab: driver on the
# LEFT (+y) seat facing forward. Black interior printed as part of the hull:
# footwell at the front, both seats on a raised floor section, a centre
# console with cup holders between them, the driver's side panel on the left
# with a flat switch panel, gear and handbrake T-levers, and the two skid-steer
# levers in the driver's footwell. Rear: Engel-style fridge (white, separate,
# print-in-place lid hinged at the back) with a can-tops insert.
# Front: only the winch fairlead plate and hook show (winch is "inside").
# --------------------------------------------------------------------------
IN_X = (-89.4, 89.4)          # interior of the hull tub (blue rim walls ~1.5 mm)
IN_Y = 27.2
SKIN_Z = 62.5                 # black interior starts here (under the footwell skin)
PLINTH = (40.0, 72.0, 3.0)    # raised floor under the front seats: x0, x1, height
FOOTWELL = (72.0, 88.6, 3.5)  # x0, x1, depth below the floor
FOOT_Y = 25.6
SEAT_Y = 12.2                 # seat centres at +/-; driver = +y (left)
SEAT_W2 = 20.0                # ~440 mm
SEAT_X = 44.0
CONSOLE = (48.0, 71.5, 1.9, 83.0)          # x0, x1, half width, top z
SIDE_PANEL = (46.0, 71.5, 22.8, 26.6, 84.0)  # x0, x1, y0, y1, top z (driver's left)
STEER_X, STEER_DY = 80.5, 5.0              # skid-steer levers, either side of the driver's knees
FR = (18.0, 32.0, 17.4)        # Engel-style fridge body: depth (x), width (y), height
FR_POS = (-66.0, 0.0)
FR_WALL = 1.2
FR_LID_T = 2.0
FR_GAP = 0.4                   # print-in-place clearance (hinge + lid)
FR_PIN_R, FR_KNUCKLE_R = 0.75, 1.5
FR_CANS_T, FR_CANS_DROP = 2.0, 1.0   # can-tops insert thickness; sits this far below the rim
FR_RECESS = 0.6                # locating recess in the floor for the fridge
WINCH_PLATE = (54.5, 59.5, 8.0)    # z0, z1, half width (fairlead plate on the hull front)


def make_static_seat():
    """Same seat as the RC one, narrower (fits the console between) and with
    the pedestal shortened by the plinth height, so the cushion stays at the
    real ~450 mm above the main floor."""
    seat = make_seat()
    w = SEAT_W2 / SEAT_W
    seat = seat.scale([1, w, 1])
    drop = PLINTH[2]
    return (seat ^ box(-50, 50, -50, 50, drop, 100)).translate([0, 0, -drop])


def _lever(x, y, z0, z1, t=1.6, grip=(2.4, 2.4, 3.6), tee=False):
    """Square lever shaft with a grip (or a T-handle across x when tee)."""
    h = t / 2
    lv = box(x - h, x + h, y - h, y + h, z0, z1)
    if tee:
        lv = lv + box(x - 2.2, x + 2.2, y - 0.7, y + 0.7, z1 - 1.4, z1)
    else:
        gx, gy, gz = grip
        lv = lv + box(x - gx / 2, x + gx / 2, y - gy / 2, y + gy / 2, z1 - gz, z1)
    return lv


def make_interior_black():
    """Black interior (assembly coords): floor, footwell, raised floor, seats,
    consoles, levers - one solid, printed as part of the hull."""
    fz = LID_Z1
    fx0, fx1, fd = FOOTWELL
    px0, px1, ph = PLINTH
    core = box(IN_X[0], IN_X[1], -IN_Y, IN_Y, SKIN_Z, fz)
    core = core - box(fx0, fx1, -FOOT_Y, FOOT_Y, fz - fd, fz + 1)          # footwell
    core = core - box(FR_POS[0] - FR[0] / 2 - 0.15, FR_POS[0] + FR[0] / 2 + 0.15,
                      FR_POS[1] - FR[1] / 2 - 0.15, FR_POS[1] + FR[1] / 2 + 0.15,
                      fz - FR_RECESS, fz + 1)                               # fridge locating recess
    return union([core] + interior_fittings(fz - fd))


def interior_fittings(lever_z0):
    """Raised floor, seats, consoles and levers on a floor at LID_Z1 (shared by
    the shelf-model hull and the RC deck lid). lever_z0: footwell floor height."""
    fz = LID_Z1
    fx0 = FOOTWELL[0]
    px0, px1, ph = PLINTH
    pw = SIDE_PANEL[3]                     # raised floor stops clear of the cab's arch humps
    parts = [box(px0, fx0, -pw, pw, fz - 0.01, fz + ph)]                    # raised floor
    for y in (SEAT_Y, -SEAT_Y):
        parts.append(make_static_seat().translate([SEAT_X, y, fz + ph - 0.05]))
    cx0, cx1, cw, ctop = CONSOLE
    con = box(cx0, cx1, -cw, cw, fz + ph - 0.01, ctop)
    for x in (cx1 - 2.2, cx1 - 5.4):                                        # cup holders
        con = con - cyl_z(x, 0, ctop - 2.0, ctop + 1, 1.1, seg=24)
    parts.append(con)
    sx0, sx1, sy0, sy1, stop = SIDE_PANEL
    side = box(sx0, sx1, sy0, sy1, fz + ph - 0.01, stop)
    # flat switch panel: a raised plate with a row of switches along it
    side = side + box(sx0 + 2, sx1 - 9, sy0 + 0.6, sy1 - 0.6, stop - 0.01, stop + 0.3)
    for i in range(6):
        x = sx0 + 3.2 + i * 2.0
        side = side + box(x - 0.35, x + 0.35, (sy0 + sy1) / 2 - 0.5, (sy0 + sy1) / 2 + 0.5,
                          stop + 0.29, stop + 0.75)
    ym = (sy0 + sy1) / 2
    side = side + _lever(sx1 - 3.0, ym, stop - 0.01, stop + 7.0, t=1.2, tee=True)   # gear T-handle
    side = side + _lever(sx1 - 6.8, ym, stop - 0.01, stop + 5.5, t=1.2, tee=True)   # handbrake
    parts.append(side)
    for dy in (-STEER_DY, STEER_DY):                                         # skid-steer levers
        parts.append(_lever(STEER_X, SEAT_Y + dy, lever_z0 - 0.01, fz + 21.0))
    return parts


def make_winch_plate(inset=0.6):
    """Fairlead plate on the hull front (the winch itself is 'inside'), with
    the line coming out of the slot down to a hook - all black relief."""
    z0, z1, hw = WINCH_PLATE
    xf = 91.0
    plate = box(xf - inset, xf + 0.8, -hw, hw, z0, z1)
    zs = (z0 + z1) / 2
    plate = plate - box(xf + 0.3, xf + 1, -4.5, 4.5, zs - 0.6, zs + 0.6)   # fairlead slot
    line = box(xf - 0.01, xf + 0.6, -0.3, 0.3, z0 - 1.4, zs - 0.6)        # rope out of the slot
    eye = box(xf - 0.01, xf + 0.8, -0.9, 0.9, z0 - 2.6, z0 - 1.3) - box(xf - 1, xf + 1, -0.4, 0.4, z0 - 2.2, z0 - 1.7)
    shank = box(xf - 0.01, xf + 0.8, -0.4, 0.4, z0 - 3.8, z0 - 2.55)
    curl = box(xf - 0.01, xf + 0.8, -0.4, 1.6, z0 - 4.4, z0 - 3.75) + \
        box(xf - 0.01, xf + 0.8, 1.0, 1.6, z0 - 4.4, z0 - 3.1)
    return union([plate, line, eye, shank, curl])


def make_static_hull():
    """Returns {'blue': hull tub, 'black': interior + winch plate} in assembly
    coordinates; one 2-colour object, printed floor-down."""
    hull = make_hull(static=True)
    solid = HULL_OUTER ^ box(-120, 120, -60, 60, 0, RIM_Z)
    body = hull + solid
    body = body + box(-90.7, 90.7, -HULL_HALF + 0.3, HULL_HALF - 0.3, RIM_Z - 0.1, LID_Z1)
    black = make_interior_black() + make_winch_plate()
    for x in (-AXLE_X, AXLE_X):
        bore = cyl_y(-HULL_HALF - 5, HULL_HALF + 5, x, AXLE_Z, AX_BORE_R, 32)
        body, black = body - bore, black - bore
    blue = body - box(IN_X[0], IN_X[1], -IN_Y, IN_Y, SKIN_Z, 300) - black
    return {"blue": blue, "black": black}


def make_fridge_pip(open_lid=True, rc=False):
    """Engel-style fridge with a print-in-place lid hinged along its back
    (rear, -x) edge. Local: base on z=0, centred. Returns (body, lid).
    open_lid=True: lid standing straight up (how it prints - no overhangs);
    False: closed (for the assembly view)."""
    d, w, h = FR
    body = box(-d / 2, d / 2, -w / 2, w / 2, 0, h)
    floor_z = h - FR_CANS_DROP - FR_CANS_T                 # cans insert rests here
    body = body - box(-d / 2 + FR_WALL, d / 2 - FR_WALL, -w / 2 + FR_WALL, w / 2 - FR_WALL, floor_z, h + 1)
    body = body + box(-d / 2 + 0.15, d / 2 - 0.15, -w / 2 + 0.15, w / 2 - 0.15, -FR_RECESS, 0.01)  # locating tab
    if rc:
        # RC: USB-C charging slot straight down through the fridge floor to the
        # socket under the deck lid (the can-tops insert hides it), and the
        # fridge light: an LED in a thickened back wall, wire down the wall.
        ux, uy = RC_USB_SLOT
        body = body - box(-ux / 2, ux / 2, -uy / 2, uy / 2, -FR_RECESS - 1, floor_z + 0.01)
        bx0 = -d / 2 + FR_WALL - 0.01
        body = body + box(bx0, bx0 + FR_LED_BLOCK, -2.5, 2.5, floor_z - 0.01, h - 0.5)
        lx = bx0 + FR_LED_BLOCK
        body = body - box(lx - LED_POCKET[2], lx + 0.01, -LED_POCKET[0] / 2, LED_POCKET[0] / 2, h - 3.2, h - 1.6)
        body = body - cyl_z(lx - 0.7, 0, -FR_RECESS - 1, h - 2.4, 0.6, seg=12)
    for i in range(5):                                     # vents on the front face
        z = 3.0 + i * 1.6
        body = body - box(d / 2 - 0.4, d / 2 + 1, -w / 2 + 6, -w / 2 + 14, z, z + 0.7)
    # hinge: axis along y behind the top back edge
    ax, az = -d / 2 - 0.4, h + FR_GAP + FR_LID_T / 2
    kn_in = w / 2 - 4.5                                    # lid knuckle half length
    outer = cyl_y(kn_in + FR_GAP, w / 2, ax, az, FR_KNUCKLE_R, 32) + \
        cyl_y(-w / 2, -kn_in - FR_GAP, ax, az, FR_KNUCKLE_R, 32)
    brace = box(ax, -d / 2 + 0.5, kn_in + FR_GAP, w / 2, h - 2.0, az) + \
        box(ax, -d / 2 + 0.5, -w / 2, -kn_in - FR_GAP, h - 2.0, az)
    pin = cyl_y(-w / 2 + 0.5, w / 2 - 0.5, ax, az, FR_PIN_R, 24)
    body = body + outer + brace + pin
    # lid (closed position), its knuckle round the pin
    lid = box(-d / 2, d / 2 + 0.6, -w / 2, w / 2, h + FR_GAP, h + FR_GAP + FR_LID_T)
    lid = lid + box(d / 2 + 0.01, d / 2 + 0.6, -6, 6, h - 2.0, h + FR_GAP + 0.01)      # front latch lip
    lid = lid + cyl_y(-kn_in, kn_in, ax, az, FR_KNUCKLE_R, 32)
    lid = lid - cyl_y(kn_in, w, ax, az, FR_KNUCKLE_R + FR_GAP, 32) - cyl_y(-w, -kn_in, ax, az, FR_KNUCKLE_R + FR_GAP, 32)
    lid = lid - box(ax - 5, -d / 2 + 0.5 + FR_GAP, kn_in, w, h - 3, h + 5) - \
        box(ax - 5, -d / 2 + 0.5 + FR_GAP, -w, -kn_in, h - 3, h + 5)                   # clear the braces
    lid = lid - cyl_y(-w, w, ax, az, FR_PIN_R + FR_GAP, 24)                            # hole round the pin
    lid = lid - box(-d / 2 + 4, d / 2 - 4, -2.5, 2.5, h + FR_GAP + FR_LID_T - 0.4, h + 10)  # handle recess
    # body must clear the lid knuckle as it turns
    body = body - (cyl_y(-kn_in - FR_GAP / 2, kn_in + FR_GAP / 2, ax, az, FR_KNUCKLE_R + FR_GAP, 32) - pin)
    if open_lid:
        lid = lid.translate([-ax, 0, -az]).rotate([0, -90, 0]).translate([ax, 0, az])
    return body, lid


def make_can_tops(rc=False):
    """Thin insert that drops into the fridge: rows of can tops (rim + tab).
    rc=True: notched at the back for the fridge-light block."""
    d, w, _ = FR
    iw, idp = w - 2 * FR_WALL - 0.3, d - 2 * FR_WALL - 0.3
    base_t = FR_CANS_T - 0.6
    ins = box(-idp / 2, idp / 2, -iw / 2, iw / 2, 0, base_t)
    pitch, r = 3.0, 1.42
    nx, ny = int(idp // pitch), int(iw // pitch)
    for i in range(nx):
        for j in range(ny):
            x = (i - (nx - 1) / 2) * pitch
            y = (j - (ny - 1) / 2) * pitch
            can = cyl_z(x, y, base_t - 0.01, FR_CANS_T, r, seg=20) - cyl_z(x, y, FR_CANS_T - 0.25, FR_CANS_T + 1, r - 0.35, seg=20)
            can = can + box(x - 0.25, x + 0.65, y - 0.35, y + 0.35, FR_CANS_T - 0.26, FR_CANS_T - 0.05)
            ins = ins + can
    if rc:
        bx = -idp / 2 + FR_LED_BLOCK + 0.15
        ins = ins - box(-idp / 2 - 1, bx, -2.8, 2.8, -1, FR_CANS_T + 1)
    return ins


# RC deck lid with the interior on top (v0.8). The lid is still the sealed,
# gasketed, screwed-down deck; the black interior sits on it, so the
# footwell is at lid level (a recess would cut into the seal).
RC_USB_SLOT = (7.2, 13.2)      # x, y through lid + fridge floor for a USB-C plug
FR_LED_BLOCK = 1.6             # thickened fridge back wall holding the LED
RC_SPARE = (46.0, 0.0)         # spare wire hole, between the seat backs
USB_BOARD = (16.4, 2.0, 12.0)  # cradle under the lid: inner width (y), slot (x), depth


def make_usb_holder():
    """USB-C holder glued under the deck lid (assembly coords): a plate with the
    plug slot, and two grooved rails that hold a USB-C breakout board standing
    on its edge, socket facing up into the slot. Prints plate-down."""
    fx, fy = FR_POS
    bw, bt, bd = USB_BOARD
    ux, uy = RC_USB_SLOT
    plate = box(fx - 4.0, fx + 4.0, fy - bw / 2 - 1.6, fy + bw / 2 + 1.6, LID_Z0 - 1.2, LID_Z0)
    rails = union([box(fx - 4.0, fx + 4.0, *sorted((fy + sgn * bw / 2, fy + sgn * (bw / 2 + 1.6))),
                       LID_Z0 - bd, LID_Z0 - 1.19) for sgn in (-1, 1)])
    h = plate + rails
    h = h - box(fx - ux / 2, fx + ux / 2, fy - uy / 2, fy + uy / 2, LID_Z0 - 2, LID_Z0 + 1)
    h = h - box(fx - bt / 2, fx + bt / 2, fy - bw / 2 - 0.8, fy + bw / 2 + 0.8, LID_Z0 - bd - 1, LID_Z0 - 1.6)
    return h


def make_rc_lid():
    """RC deck lid (assembly coords, z 65..67) with the black interior on top."""
    lid = box(-90.7, 90.7, -HULL_HALF + 0.3, HULL_HALF - 0.3, LID_Z0, LID_Z1)
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            lid = lid + cyl_z(x, y, LID_Z1 - 0.1, LID_Z1 + 6.0, 3.0)
    lid = lid + union(interior_fittings(LID_Z1))
    fx, fy = FR_POS
    cut = []
    for x in (-BOLT_X, BOLT_X):
        for y in (-BOLT_Y, BOLT_Y):
            cut.append(cyl_z(x, y, LID_Z0 - 1, LID_Z1 + 7, 1.25, seg=20))   # M3 self-tap
    for front in (True, False):
        for s in (-1, 1):
            cut.append(cyl_z(duct_bottom_x(front), s * DUCT_DROP_Y, LID_Z0 - 1, LID_Z1 + 1, 1.9, seg=20))
    cut.append(cyl_z(RC_SPARE[0], RC_SPARE[1], LID_Z0 - 1, LID_Z1 + 4, 2.5, seg=24))
    ux, uy = RC_USB_SLOT
    cut.append(box(fx - ux / 2, fx + ux / 2, fy - uy / 2, fy + uy / 2, LID_Z0 - 1, LID_Z1 + 1))
    led_x = fx - FR[0] / 2 + FR_WALL + FR_LED_BLOCK - 0.7
    cut.append(cyl_z(led_x, fy, LID_Z0 - 1, LID_Z1 + 1, 1.2, seg=16))          # fridge light wire
    cut.append(box(fx - FR[0] / 2 - 0.15, fx + FR[0] / 2 + 0.15, fy - FR[1] / 2 - 0.15, fy + FR[1] / 2 + 0.15,
                   LID_Z1 - FR_RECESS, LID_Z1 + 1))                             # fridge locating recess
    return lid - union(cut)


def _d_section(r, flat, y0, y1):
    """D-section rod along y (axis at x=0, z=0), flat face on the -x side."""
    return cyl_y(y0, y1, 0, 0, r, 48) - box(-r - 1, -flat, y0 - 1, y1 + 1, -r - 1, r + 1)


AX_KEY_LEN = AX_SOCK + 0.5   # D-flat only on the ends that sit in the rims (+0.5 mm)
AX_PRINT_FLAT = 0.3          # shallow full-length flat on the far side, for bed grip


def make_axle():
    """Through-axle, centred on y=0, axis along y at x=z=0. Round through the
    hull so it turns freely in the bore; D-flat (on -x) only on the last
    AX_KEY_LEN at each end, where it keys into the rims. A 0.3 mm flat along
    the +x side lets it lie on the bed (it prints on that side)."""
    h = AX_LEN / 2
    rod = cyl_y(-h, h, 0, 0, AX_R, 48)
    rod = rod - box(AX_R - AX_PRINT_FLAT, AX_R + 1, -h - 1, h + 1, -AX_R - 1, AX_R + 1)
    for y0, y1 in ((-h - 1, -h + AX_KEY_LEN), (h - AX_KEY_LEN, h + 1)):
        rod = rod - box(-AX_R - 1, -AX_FLAT, y0, y1, -AX_R - 1, AX_R + 1)
    return rod


def make_rim():
    """One-piece rim: keyed barrel + wheel disc + small inner lip the soft TPU
    tyre stretches over, + D-socket for the through-axle. z=0 inner face."""
    w = TYRE_W
    rim = cyl_z(0, 0, 0, w, HUB_R, seg=96) + cyl_z(0, 0, 0, 0.8, HUB_R + 0.8, seg=96)
    for i in range(KEYS):
        rim = rim + box(HUB_R - 0.5, HUB_R + KEY_H, -KEY_W / 2, KEY_W / 2,
                        HUB_FLANGE_T, w - 0.6).rotate([0, 0, 360.0 / KEYS * i])
    cap = make_cap() - cyl_z(0, 0, CAP_T - 0.01, 10, 50)          # disc only, no spigot
    rim = rim + cap.rotate([180, 0, 0]).translate([0, 0, w + CAP_T])
    sock = _d_section(AX_R + AX_FIT, AX_FLAT + AX_FIT, 0, AX_SOCK + 0.3).rotate([90, 0, 0])
    sock = sock.translate([0, 0, -0.3 - sock.bounding_box()[2]])   # open at the inner face
    return rim - sock


def make_static_compact(dirs):
    stl_dir = os.path.join(dirs["stl"], "static")
    os.makedirs(stl_dir, exist_ok=True)
    tag = "STATIC shelf model"
    hullp = make_static_hull()
    hull = union(list(hullp.values()))
    fr_body, fr_lid = make_fridge_pip(open_lid=True)
    frc_body, frc_lid = make_fridge_pip(open_lid=False)
    cans = make_can_tops()
    cabp = make_static_cab()
    cab = union(list(cabp.values()))
    rim, tyre = make_rim(), make_tyre(STATIC_TYRE_EXT, STATIC_TYRE_RR, STATIC_TYRE_WALL)
    panes = [(n, k, make_pane(pts)) for n, k, pts in window_list()]

    # assembly (for the preview / view-only file)
    fpos = [FR_POS[0], FR_POS[1], LID_Z1]
    asm = {"hull": hull, "cab": cab,
           "aircon": make_static_aircon().translate([AC_POS[0], AC_POS[1], ROOF_Z]),
           "fridge": (frc_body + frc_lid).translate(fpos),
           "cans": cans.translate([fpos[0], fpos[1], fpos[2] + FR[2] - FR_CANS_DROP - FR_CANS_T])}
    for name, kind, pane in panes:
        asm["pane_" + name] = pane.transform(_frame(kind))
    for i, x in enumerate((-AXLE_X, AXLE_X)):
        for side, sgn, rot in (("l", 1, -90), ("r", -1, 90)):
            def put(m, z_off=0.0):
                return m.translate([0, 0, z_off]).rotate([rot, 0, 0]).translate(
                    [x, sgn * (WHEEL_Y0 + 0.5), AXLE_Z])
            asm["rim_%s%d" % (side, i)] = put(rim)
            asm["tyre_%s%d" % (side, i)] = put(tyre, HUB_FLANGE_T)
        asm["axle_%d" % i] = make_axle().translate([x, 0, AXLE_Z])
    clash = sum((asm["cab"] ^ asm[k]).volume() for k in asm if k.startswith(("rim_", "tyre_", "fridge", "cans"))) + \
        sum((asm["hull"] ^ asm[k]).volume() for k in asm if k.startswith(("tyre_", "fridge", "cans")))
    print("Static model clash check (should be ~0): %.2f mm3" % clash)

    BLUE, TPU_BLACK, GOLD, BLACK, PETG, WHITE = 1, 2, 3, 4, 5, 6
    flat = {
        "fridge": lay_flat(fr_body + fr_lid), "cans": lay_flat(cans),
        "rim": lay_flat(rim.rotate([180, 0, 0])), "tyre": lay_flat(tyre),
        "aircon": lay_flat(make_static_aircon()),
        "axle": lay_flat(make_axle().rotate([0, 90, 0])),           # printed on its full-length flat
    }
    for c, m in lay_flat_parts(cabp, flip=True).items():            # roof down, logo on the bed
        flat["cab_" + c] = m
    flat["cab"] = union([flat["cab_" + c] for c in cabp])
    for c, m in lay_flat_parts(hullp).items():                      # floor down
        flat["hull_" + c] = m
    flat["hull"] = union([flat["hull_" + c] for c in hullp])
    CAB_EXT = {"blue": BLUE, "black": BLACK, "white": WHITE, "gold": GOLD}
    hide = {"flush_into_infill": "1"}       # purge colour changes into hidden infill

    def plates_at(k):
        """All plates at uniform scale factor k (1.0 = 1:22). Grouped by colour so
        each plate has as few colour changes as possible."""
        S = {n: m.scale([k, k, k]) for n, m in flat.items()}
        cab_parts = [("Cab %s" % c, S["cab_" + c], CAB_EXT[c]) for c in ("blue", "black", "white", "gold")]
        hull_parts = [("Hull blue", S["hull_blue"], BLUE), ("Interior black", S["hull_black"], BLACK)]
        g = 4.0
        p1 = place([("Cab (roof down) - blue, black lights, white lenses, gold logo", S["cab"], 5, 5, BLUE,
                     dict(hide, enable_support="1", support_type="tree(auto)",
                          # the 4 wheel-arch humps inside the cab hang over the inside of
                          # the roof, so their supports have to start on the model
                          support_on_build_plate_only="0", __parts__=cab_parts))])
        p2 = place([("Hull + black interior + winch plate", S["hull"], 5, 5, BLUE,
                     dict(hide, __parts__=hull_parts))])
        rd = S["rim"].bounding_box()[3] - S["rim"].bounding_box()[0]
        items = [("Rim %d" % (i + 1), S["rim"], 5 + (i % 2) * (rd + g), 5 + (i // 2) * (rd + g), BLACK)
                 for i in range(4)]
        ax0 = 5 + 2 * (rd + g)
        items += [("Axle %s" % n, S["axle"], ax0 + j * 12, 5, BLACK, {"brim_type": "outer_only", "brim_width": "3"})
                  for j, n in enumerate(("front", "rear"))]
        p3 = place(items)
        fb = S["fridge"].bounding_box()
        p4 = place([("Fridge (print-in-place lid, prints open)", S["fridge"], 5, 5, WHITE),
                    ("Fridge can tops insert", S["cans"], 5 + (fb[3] - fb[0]) + g, 5, WHITE),
                    ("Roof aircon", S["aircon"], 5 + (fb[3] - fb[0]) + g, 5 + 34 * k + g, WHITE)])
        td = S["tyre"].bounding_box()[3] - S["tyre"].bounding_box()[0]
        p5 = place([("Tyre %d" % (i + 1), S["tyre"], 5 + (i % 2) * (td + g), 5 + (i // 2) * (td + g), TPU_BLACK,
                     {"wall_loops": "3", "sparse_infill_pattern": "gyroid", "sparse_infill_density": "5%",
                      "top_shell_layers": "4", "bottom_shell_layers": "5", "brim_type": "no_brim"})
                    for i in range(4)])
        pane_items, px, py, rowh = [], 5.0, 5.0, 0.0
        for name, kind, pane in panes:
            m = lay_flat(pane).scale([k, k, k])
            b = m.bounding_box()
            w_, h_ = b[3] - b[0], b[4] - b[1]
            if px + w_ > BED - 5:
                px, py, rowh = 5.0, py + rowh + g, 0.0
            pane_items.append((name, m, px, py, PETG, dict(PANE_CLEAR_SETTINGS)))
            px, rowh = px + w_ + g, max(rowh, h_)
        p6 = place(pane_items)
        return S, [("1 Cab - blue, black, white, gold PLA (AMS lite)", p1),
                   ("2 Hull + interior - blue + black PLA", p2),
                   ("3 Rims + axles - black PLA", p3),
                   ("4 Fridge, can tops, aircon - white PLA", p4),
                   ("5 Tyres - black soft TPU (75A)", p5),
                   ("6 Windows - translucent PETG", p6)]

    k, last = (22.0 / STATIC_SCALE if STATIC_SCALE else 1.0), None
    while k > 0.6:
        try:
            S, plates = plates_at(k)
            break
        except AssertionError as e:
            last = e
            k = round(k - 0.01, 3)
    else:
        raise SystemExit("static plates never fitted: %s" % last)
    scale_label = 22.0 / k
    L = (hull.bounding_box()[3] - hull.bounding_box()[0]) * k
    print("Static model scale factor %.2f -> about 1:%.0f, %.0f mm long" % (k, scale_label, L))
    for n, m in S.items():
        to_trimesh(m).export(os.path.join(stl_dir, "S_%s.stl" % n))
    for name, kind, pane in panes:
        to_trimesh(lay_flat(pane).scale([k, k, k])).export(
            os.path.join(stl_dir, "S_window_%s.stl" % name.replace(" ", "_")))
    proj = "SHERP N1200 %s %s 1-%.0f - A1 project (6 plates).3mf" % (VERSION, tag, scale_label)
    bambu_3mf.write_project(os.path.join(dirs["3mf"], proj), plates, "SHERP N1200 %s %s" % (VERSION, tag),
                            overrides={"enable_prime_tower": "0"})   # no tower: purge goes into infill
    print("3MF project:", proj)
    view = union(list(asm.values())).scale([k, k, k])
    vb = view.bounding_box()
    view = view.translate([128 - (vb[0] + vb[3]) / 2, 128 - (vb[1] + vb[4]) / 2, -vb[2]])
    bambu_3mf.write_project(os.path.join(dirs["3mf"], "SHERP N1200 %s %s - ASSEMBLED view only.3mf" % (VERSION, tag)),
                            [("Assembled - view only", [("SHERP N1200 shelf model", view, 1)])], "view")
    plate_layout_png(os.path.join(dirs["3mf"], proj), 1,
                     os.path.join(dirs["renders"], "static_plate1_layout.png"),
                     "Static shelf model - plate 1 on the A1 bed (256 x 256)")
    return asm, k


def plate_layout_png(path_3mf, plate_no, out_png, title):
    """Top-down picture of one plate, read back from the written project file."""
    import re
    import zipfile
    import xml.etree.ElementTree as ET
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    z = zipfile.ZipFile(path_3mf)
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    root = ET.fromstring(z.read("3D/3dmodel.model"))
    objs = {o.get("id"): o for o in root.find("m:resources", ns)}
    ms = z.read("Metadata/model_settings.config").decode()
    ext = {pid: int(e) for pid, e in re.findall(
        r'<part id="(\d+)" subtype="normal_part">\s*<metadata key="name" value="[^"]*"/>\s*'
        r'<metadata key="matrix" value="[^"]*"/>\s*<metadata key="extruder" value="(\d+)"/>', ms)}
    col = {1: "#1f5fbf", 2: "#161616", 3: "#d4a017", 4: "#161616", 5: "#bcd8e8", 6: "#e8e8e8"}
    plate = re.search(r'plater_id" value="%d".*?</plate>' % plate_no, ms, re.S).group(0)
    fig, ax = plt.subplots(figsize=(7, 7), dpi=110)
    ax.add_patch(plt.Rectangle((0, 0), BED, BED, fill=False, lw=2, ec="k"))
    for oid in re.findall(r'object_id" value="(\d+)"', plate):
        for c in objs[oid].find("m:components", ns):
            mesh = objs[c.get("objectid")].find("m:mesh", ns)
            v = np.array([[float(x.get("x")), float(x.get("y"))] for x in mesh.find("m:vertices", ns)])
            t = np.array([[int(x.get(k)) for k in ("v1", "v2", "v3")] for x in mesh.find("m:triangles", ns)])
            ax.add_collection(PolyCollection(v[t], facecolors=col[ext[c.get("objectid")]], edgecolors="none"))
    ax.set_xlim(-5, BED + 5)
    ax.set_ylim(-5, BED + 5)
    ax.set_aspect("equal")
    ax.set_title(title)
    fig.savefig(out_png, bbox_inches="tight")
    plt.close(fig)


def make_variant(static, dirs):
    tag = "STATIC display" if static else "RC-AirLoom"
    stl_dir = os.path.join(dirs["stl"], "static" if static else "rc")
    os.makedirs(stl_dir, exist_ok=True)
    p, asm = build(static)
    assembled = union(list(asm.values()))
    bb = assembled.bounding_box()
    print("Assembled size (mm): L %.1f  W %.1f  H %.1f" % (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]))

    # --- float check (RC version only) -----------------------------------
    pm = {
        "hull": printed_mass(p["hull"], PLA, 2.0), "cab": printed_mass(p["cab"], PLA),
        "lid": printed_mass(p["lid"], PLA), "gasket": printed_mass(p["gasket"], TPU),
        "4 hubs": 4 * printed_mass(p["hub"], PLA), "4 caps": 4 * printed_mass(p["cap"], PLA),
        "4 tyres": 4 * printed_mass(p["tyre"], TPU, 1.2),
        "roof + fridge": sum(printed_mass(p[k], PLA) for k in ("rack", "aircon", "beacon", "cans", "usb", "tray"))
        + printed_mass(union(list(p["fridge_pip"])), PLA),
    }
    total = sum(pm.values()) + (0 if static else sum(HARDWARE_G.values()))
    # RC tyres are sealed hollow (air bladders, like the real ones): they float
    # on their whole outside volume, so use the solid envelope here
    env = make_tyre()
    tyres_env = []
    for x in (-AXLE_X, AXLE_X):
        for sgn, rot in ((1, -90), (-1, 90)):
            tyres_env.append(env.translate([0, 0, HUB_FLANGE_T]).rotate([rot, 0, 0]).translate(
                [x, sgn * (WHEEL_Y0 + 0.5), AXLE_Z]))
    buoy = union([HULL_OUTER ^ box(-200, 200, -200, 200, -10, RIM_Z)] + tyres_env +
                 [asm[k] for k in asm if k.startswith(("hub_", "cap_"))])
    if RC_WINCH:
        buoy = buoy - box(*WINCH_POCKET)
    if static:
        print("Printed mass about %.0f g (no electronics)" % (total - pm["gasket"] - printed_mass(p["tray"], PLA)))
    else:
        wl = float_check(total, buoy)
        print("Mass: printed %.0f g + hardware %d g = %.0f g" % (sum(pm.values()), sum(HARDWARE_G.values()), total))
        print("Waterline z = %.1f mm -> freeboard to the gasket %.1f mm (%.0f mm real)" %
              (wl, RIM_Z - wl, (RIM_Z - wl) * SCALE))

    # --- printable parts ------------------------------------------------
    parts = {
        "01_hull_tub_print_floor_down": lay_flat(p["hull"]),
        "02_cab_print_roof_down": lay_flat(p["cab"], flip=True),
        "03_deck_lid_with_interior_BLACK": lay_flat(p["lid"]),
        "04_gasket_TPU": lay_flat(p["gasket"]),
        "05_wheel_hub_x4": lay_flat(p["hub"]),
        "06_tyre_x4_TPU": lay_flat(p["tyre"]),
        "07_wheel_cap_x4": lay_flat(p["cap"]),
        "08_roof_light_bar": lay_flat(p["rack"]),
        "09_roof_aircon": lay_flat(p["aircon"]),
        "10_beacon": lay_flat(p["beacon"]),
        "11_fridge_lid_prints_open_WHITE": lay_flat(union(list(p["fridge_pip"]))),
        "12_fridge_can_tops": lay_flat(p["cans"]),
        "18_usb_c_holder_under_lid": lay_flat(p["usb"], flip=True),
        "19_winch_fairlead_plate_and_hook_BLACK": lay_flat(make_winch_plate(inset=0.0).rotate([0, -90, 0])),
        "13_electronics_tray": lay_flat(p["tray"]),
        "14_logo_badge_plate_BLUE": lay_flat(p["badge_plate"]),
        "15_logo_badge_logo_GOLD": p["badge_logo"].translate([0, 0, -BADGE_T]),
    }
    for name, kind, pane in p["panes"]:
        parts["16_window_" + name.replace(" ", "_") + "_PETG"] = lay_flat(pane)
    if static:
        parts.pop("04_gasket_TPU")
        parts.pop("13_electronics_tray")
        parts["17_dummy_winch"] = lay_flat(p["winch"])
    for name, m in parts.items():
        tm = to_trimesh(m)
        b = m.bounding_box()
        tm.export(os.path.join(stl_dir, name + ".stl"))
        print("%-32s %6.1f x %6.1f x %6.1f  ok=%s" % (name, b[3] - b[0], b[4] - b[1], b[5] - b[2],
                                                    tm.is_watertight and m.status() == mf.Error.NoError))
    to_trimesh(assembled).export(os.path.join(stl_dir, "00_assembled_preview_DO_NOT_PRINT.stl"))

    P = parts
    BLUE, TPU_BLACK, GOLD, BLACK, PETG, WHITE = 1, 2, 3, 4, 5, 6
    badge_parts = [("Badge plate (blue)", P["14_logo_badge_plate_BLUE"], BLUE),
                   ("Sherp Australia logo (gold)", P["15_logo_badge_logo_GOLD"].translate(
                       [-(P["14_logo_badge_plate_BLUE"].bounding_box()[0] + BADGE[0] / 2), 0, BADGE_T]), GOLD)]
    pane_names = [k for k in P if k.startswith("16_window_")]
    pane_items, px, py, rowh = [], 6.0, 6.0, 0.0
    for k in pane_names:
        b = P[k].bounding_box()
        w, h = b[3] - b[0], b[4] - b[1]
        if px + w > BED - 6:
            px, py, rowh = 6.0, py + rowh + 4, 0.0
        pane_items.append((k[10:-5].replace("_", " "), P[k], px, py, PETG, dict(PANE_CLEAR_SETTINGS)))
        px, rowh = px + w + 4, max(rowh, h)
    plates = [
        ("1 Body - blue PLA", place([
            ("Hull tub", P["01_hull_tub_print_floor_down"], 10, 8, BLUE),
            ("Cab (roof down)", P["02_cab_print_roof_down"], 10, 76, BLUE,
             # the wheel-arch humps inside the cab hang over the inside of the
             # roof, so their supports have to start on the model
             {"enable_support": "1", "support_type": "tree(auto)",
              "support_on_build_plate_only": "0"})])),
        ("2 Logo badge, tray, fridge - blue, gold, white", place(
            [("Sherp Australia logo badge", union([q for _, q, _ in badge_parts]), 8, 6, BLUE,
              {"__parts__": badge_parts}),
             (("Dummy winch", P["17_dummy_winch"], 84, 6, BLUE) if static else
              ("Electronics tray", P["13_electronics_tray"], 84, 6, BLUE)),
             ("Fridge (print-in-place lid, prints open)", P["11_fridge_lid_prints_open_WHITE"], 8, 80, WHITE),
             ("Fridge can tops (covers the USB-C port)", P["12_fridge_can_tops"], 60, 80, WHITE)])),
        ("3 Wheels, roof gear, deck lid + interior - black PLA", place(
            [("Wheel hub %d" % (i + 1), P["05_wheel_hub_x4"], 8 + i * 42, 6, BLACK) for i in range(4)] +
            [("Wheel cap %d" % (i + 1), P["07_wheel_cap_x4"], 8 + i * 42, 50, BLACK) for i in range(4)] +
            [("Roof light bar", P["08_roof_light_bar"].rotate([0, 0, 90]), 8, 96, BLACK),
             ("Roof aircon", P["09_roof_aircon"].rotate([0, 0, 90]), 8, 112, BLACK),
             ("Beacon", P["10_beacon"], 60, 112, BLACK),
             ("Deck lid + interior", P["03_deck_lid_with_interior_BLACK"], 8, 150, BLACK),
             ("USB-C holder (glue under the lid)", P["18_usb_c_holder_under_lid"], 200, 150, BLACK),
             ("Winch fairlead plate + hook (glue on the nose)", P["19_winch_fairlead_plate_and_hook_BLACK"], 200, 180, BLACK)])),
        ("4 Tyres%s - black soft TPU (75A)" % ("" if static else " + gasket"), place(
            [("Tyre %d" % (i + 1), P["06_tyre_x4_TPU"], 30 + (i % 2) * 100, 6 + (i // 2) * 86, TPU_BLACK,
              {"wall_loops": "3", "sparse_infill_pattern": "gyroid", "sparse_infill_density": "5%",
               "top_shell_layers": "4", "bottom_shell_layers": "5", "brim_type": "no_brim"})
             for i in range(4)] +
            ([] if static else [("Gasket", P["04_gasket_TPU"], 8, 186, TPU_BLACK)]))),
        ("5 Windows - translucent PETG", place(pane_items)),
    ]
    proj = "SHERP N1200 %s %s - A1 project (5 plates, blue-gold-black, TPU, PETG).3mf" % (VERSION, tag)
    bambu_3mf.write_project(os.path.join(dirs["3mf"], proj), plates, "SHERP N1200 %s %s" % (VERSION, tag))
    print("3MF project:", proj, "(Bambu profiles included: %s)" % bambu_3mf.profiles_available())
    view = assembled.translate([128 - (bb[0] + bb[3]) / 2, 128 - (bb[1] + bb[4]) / 2, -bb[2]])
    bambu_3mf.write_project(os.path.join(dirs["3mf"], "SHERP N1200 %s %s - ASSEMBLED view only.3mf" % (VERSION, tag)),
                            [("Assembled - view only", [("SHERP N1200 assembled", view, 1)])],
                            "SHERP N1200 %s %s assembled" % (VERSION, tag))
    return asm


def logo_preview(out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path
    cs = logo_cross_section()
    fig, ax = plt.subplots(figsize=(6, 6), dpi=120)
    ax.add_patch(plt.Rectangle((-BADGE[1] / 2, -BADGE[0] / 2), BADGE[1], BADGE[0], color="#1f5fbf"))
    verts, codes = [], []
    for poly in cs.to_polygons():
        pts = [(-y, x) for x, y in poly]            # seen from above, front of the vehicle at the top
        verts += pts + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor="#d4a017", edgecolor="none"))
    ax.set_xlim(-34, 34)
    ax.set_ylim(-34, 34)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Roof logo badge, %d x %d mm (top of image = front of the vehicle)" % BADGE)
    fig.savefig(os.path.join(out_png, "logo_badge_top.png"), bbox_inches="tight")
    plt.close(fig)


def compare_sheet(here, out_png):
    """Spec-sheet drawing (sherpaustralia.com) next to the model renders."""
    from PIL import Image, ImageDraw
    ref = os.path.join(here, "reference", "sherpaustralia_n1200_dimensions.jpg")
    if not os.path.exists(ref):
        return
    src = Image.open(ref).convert("RGB")

    def cr(name, b):
        return Image.open(os.path.join(out_png, name)).convert("RGB").crop(b)
    sheet = Image.new("RGB", (1500, 900), "white")
    ImageDraw.Draw(sheet).text((20, 10), "SHERP N 1200 spec-sheet drawing (top) vs model %s (bottom)" % VERSION,
                               fill="black")
    sheet.paste(src.crop((88, 370, 225, 470)).resize((548, 400)), (20, 40))
    sheet.paste(src.crop((235, 370, 335, 470)).resize((400, 400)), (590, 40))
    sheet.paste(cr("side.png", (270, 190, 850, 640)).resize((548, 425)), (20, 460))
    sheet.paste(cr("front.png", (360, 190, 760, 640)).resize((356, 400)), (610, 460))
    sheet.paste(cr("iso_front.png", (250, 140, 860, 700)).resize((480, 440)), (1010, 240))
    sheet.save(os.path.join(out_png, "compare_drawing_vs_model.png"))


def render(asm, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    blue = "#1f5fbf"
    colours = {"hull": blue, "cab": blue, "lid": "#1c1c1c", "gasket": "#111111", "usb": "#1c1c1c",
               "cans": "#b8b8b8",
               "lightbar": "#1a1a1a", "aircon": "#1a1a1a", "beacon": "#e08a00",
               "fridge": "#f0f0f0", "seat_l": blue, "seat_r": blue, "tray": blue,
               "badge_plate": blue, "badge_logo": "#d4a017"}
    for k in asm:
        if k.startswith(("hub_", "cap_", "tyre_")):
            colours[k] = "#161616"
        if k.startswith("pane_"):
            colours[k] = "#bcd8e8"
    light = np.array([0.4, 0.3, 0.85])
    light /= np.linalg.norm(light)

    def meshes_of(items):
        return [(to_trimesh(m), colours.get(k, "#1c1c1c")) for k, m in items if not m.is_empty()]

    allk = list(asm.items())
    clip = box(-120, 120, -80, 0, -10, 200)
    body_cut = [(k, m ^ clip) for k, m in allk if not k.startswith(("hub_", "tyre_", "cap_"))]
    lifted = []
    for k, m in allk:
        if k in ("cab", "lid", "lightbar", "aircon", "beacon", "fridge", "seat_l", "seat_r"):
            m = m.translate([0, 0, 45])
        elif k == "gasket":
            m = m.translate([0, 0, 20])
        lifted.append((k, m))
    jobs = [("iso_front", 20, 35, allk, 150), ("iso_rear", 20, 215, allk, 150),
            ("side", 0, 90, allk, 150), ("front", 0, 0, allk, 150),
            ("cutaway", 8, 70, body_cut, 150), ("exploded_cab_off", 22, 35, lifted, 190)]
    for name, elev, azim, items, zmax in jobs:
        fig = plt.figure(figsize=(10, 7.5), dpi=110)
        ax = fig.add_subplot(111, projection="3d")
        # one collection for everything so faces are depth-sorted together
        all_tris, all_cols = [], []
        el, az = math.radians(elev), math.radians(azim)
        view = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        for tm, col in meshes_of(items):
            keep = (tm.face_normals @ view) > -1e-6          # back-face culling
            tris = tm.vertices[tm.faces][keep]
            shade = 0.45 + 0.55 * np.clip(tm.face_normals[keep] @ light, 0, 1)
            base = np.array(matplotlib.colors.to_rgb(col))
            all_tris.append(tris)
            all_cols.append(np.clip(base * shade[:, None], 0, 1))
        pc = Poly3DCollection(np.concatenate(all_tris), facecolors=np.concatenate(all_cols),
                              edgecolors="none", linewidths=0)
        pc.set_zsort("average")
        ax.add_collection3d(pc)
        ax.set_xlim(-80, 80); ax.set_ylim(-80, 80); ax.set_zlim(zmax - 160, zmax)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        ax.set_title("SHERP N 1200 - 1:%d AirLoom model %s (%s)" % (SCALE, VERSION, name))
        fig.tight_layout()
        fig.savefig(os.path.join(out_png, name + ".png"))
        plt.close(fig)


if __name__ == "__main__":
    main()
