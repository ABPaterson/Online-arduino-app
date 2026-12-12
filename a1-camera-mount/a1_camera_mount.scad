// Bambu Lab A1 - top-of-Z-tower camera arm + tool tray
// Rear mounted, short stiff box-section arm, camera hangs under the tip.
// All sizes in mm. MEASURE YOUR TOWER TOP and edit tower_w / tower_d first.
//
// Axes as installed:  +X = right (towards the Z tower side),
//                     +Y = towards the BACK of the printer, +Z = up.
// Origin = centre of the top of the Z tower.

/* [Z tower (measure these!)] */
tower_w   = 62;   // tower width, left-right (X)
tower_d   = 96;   // tower depth, front-back (Y)
fit       = 0.5;  // clearance per side (add felt/tape if loose)

/* [Sleeve that slides over the tower] */
wall      = 4;    // sleeve wall thickness
skirt     = 45;   // how far the sleeve reaches down the tower
top_t     = 5;    // top plate thickness

/* [Tray on top] */
lip_h     = 14;   // tray lip height above the top plate
lip_t     = 3;    // tray lip wall thickness

/* [Arm] */
arm_reach = 110;  // camera centre distance left of the sleeve's left face
arm_w     = 30;   // arm width (Y)  - original was ~20 square tube
arm_h_tip = 36;   // arm height at the tip (root height = skirt + top_t)

/* [Camera pad] */
pad_d     = 92;   // pad diameter (Tapo C200-style dome ~86 mm base)
pad_t     = 7;    // pad thickness
slot_w    = 3.4;  // M3 bolt slots
slot_r1   = 14;   // slot inner radius
slot_r2   = 38;   // slot outer radius
center_hole = 6.6;// 1/4"-20 camera bolt clearance

$fn = 72;

// derived
ox = tower_w/2 + fit + wall;   // outer half-width of sleeve
oy = tower_d/2 + fit + wall;   // outer half-depth of sleeve
z_bot = -skirt;                // build plate level
arm_h_root = skirt + top_t;
beam_y0 = oy - wall;           // beam overlaps sleeve back wall
beam_y1 = beam_y0 + arm_w;
pad_x = -ox - arm_reach;
pad_y = oy + pad_d/2 + 2;      // camera sits fully behind the tower's back face
beam_x0 = pad_x;
beam_x1 = ox;

module sleeve() {
    difference() {
        translate([-ox, -oy, z_bot]) cube([2*ox, 2*oy, skirt + top_t]);
        translate([-(tower_w/2+fit), -(tower_d/2+fit), z_bot - 1])
            cube([tower_w + 2*fit, tower_d + 2*fit, skirt + 1]);
    }
}

module tray() {
    // lip walls around the whole top (tower footprint + the arm root)
    y1 = beam_y1;
    difference() {
        translate([-ox, -oy, top_t]) cube([2*ox, y1 + oy, lip_h]);
        translate([-ox + lip_t, -oy + lip_t, top_t]) cube([2*ox - 2*lip_t, y1 + oy - 2*lip_t, lip_h + 1]);
    }
    // fill top plate under the part of the tray that sits over the beam
    translate([-ox, oy - 0.01, 0]) cube([2*ox, y1 - oy + 0.01, top_t]);
}

// Tapered solid box beam: flat bottom on the bed, top slopes down to the tip.
module beam() {
    hull() {
        translate([beam_x1 - 1, beam_y0, z_bot]) cube([1, arm_w, arm_h_root]);
        translate([-ox, beam_y0, z_bot]) cube([1, arm_w, arm_h_root]); // full height along the sleeve
        translate([beam_x0, beam_y0, z_bot]) cube([1, arm_w, arm_h_tip]);
    }
}

module pad() {
    translate([pad_x, pad_y, z_bot]) cylinder(d = pad_d, h = pad_t);
    // web joining pad to beam, full pad thickness
    translate([pad_x - pad_d/2 + 6, beam_y1 - 1, z_bot]) cube([pad_d - 12, pad_y - beam_y1 + 1, pad_t]);
    // stiffening fin on top of the pad/beam junction
    translate([pad_x - 4, beam_y1 - 1, z_bot])
        rotate([90, 0, 90]) linear_extrude(height = 8)
            polygon([[0, 0], [pad_d/2 - 4, 0], [0, arm_h_tip]]);
}

module pad_holes() {
    translate([pad_x, pad_y, z_bot - 1]) {
        cylinder(d = center_hole, h = pad_t + 2);
        for (a = [0:60:359]) rotate(a + 30)
            hull() {
                translate([slot_r1, 0, 0]) cylinder(d = slot_w, h = pad_t + 2, $fn = 24);
                translate([slot_r2, 0, 0]) cylinder(d = slot_w, h = pad_t + 2, $fn = 24);
            }
    }
    // cable notch at the pad edge
    translate([pad_x - pad_d/2 - 1, pad_y - 6, z_bot - 1]) cube([10, 12, pad_t + 2]);
}

module ziptie_slots() {
    for (x = [pad_x + pad_d/2 + 15, -ox - 10, 0])
        translate([x, beam_y0 - 1, z_bot + 6]) cube([5, arm_w + 2, 3.5]);
}

difference() {
    union() {
        sleeve();
        tray();
        beam();
        pad();
    }
    pad_holes();
    ziptie_slots();
    // keep the tower cavity clear of the beam
    translate([-(tower_w/2+fit), -(tower_d/2+fit), z_bot - 1])
        cube([tower_w + 2*fit, tower_d + 2*fit, skirt + 1]);
}
