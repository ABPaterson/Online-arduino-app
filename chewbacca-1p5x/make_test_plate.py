"""Fit-test plate: 5 clearances x 8 parts at 1.5x, for a Bambu A1 in PLA.

Clearance is applied per object with Bambu Studio's own X-Y contour/hole
compensation, so the same number can be reused on every part of the full set.
Usage: LDRAW=<ldraw folder> python make_test_plate.py [out.3mf]
"""
import sys
import manifold3d as m3
import numpy as np
import bambu_3mf as B
from ldraw_solid import solid

LEVELS = [0.00, 0.05, 0.10, 0.15, 0.20]   # mm taken off every surface
# part, short name, print orientation
PARTS = [("3003", "Brick 2x2", "up"), ("3023b", "Plate 1x2", "up"), ("73230", "Brick axle hole", "up"),
         ("61252", "Clip", "side-x"), ("78257", "Bar handles", "side"),
         ("22890", "Ball", "side"), ("14418", "Socket", "side"), ("4519", "Axle", "axle")]
GAP_X, PITCH_Y = 7.0, 37.0


def orient(m, how):
    if how == "side":                       # rounds print as true circles, joints don't split along layers
        m = m.rotate((90, 0, 0))
    elif how == "side-x":
        m = m.rotate((0, 90, 0)).rotate((0, 0, 90))
    elif how == "axle":                     # 45 deg = no overhang; shave the two edges it lies on
        m = m.rotate((45, 0, 0))
    b = m.bounding_box()
    m = m.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
    if how == "axle":
        m = m.trim_by_plane((0, 0, 1), 0.45).translate((0, 0, -0.45)).rotate((0, 0, 90))
    return m


def mark(m, how, n):
    """n small dots (level 1..5) in a flat face; n notches along the top of an axle."""
    b = m.bounding_box()
    pos = [(i - (n - 1) / 2) * 2.0 for i in range(n)]
    if how == "up":                         # front wall, just above the bottom edge
        cut = [m3.Manifold.cylinder(1.0, .65, .65, 20).rotate((90, 0, 0)).translate((x, b[1] + .5, 2.4)) for x in pos]
    elif how != "axle":                     # plate's side wall, which prints facing up
        ys = plate_band(m)
        cut = [m3.Manifold.cylinder(1.0, .65, .65, 20).translate((x + ys[0], ys[1], b[5] - .5)) for x in pos]
    else:
        cut = [m3.Manifold.cube((9, .8, 2), True).translate((0, p * 1.25, b[5] + .3)) for p in pos]
    return m - m3.Manifold.batch_boolean(cut, m3.OpType.Add)


def plate_band(m):
    """Centre of the biggest flat area just under the top of a side-printed part."""
    z = m.bounding_box()[5] - .2
    from shapely.geometry import Polygon
    ps = max((Polygon(p) for p in m.slice(z).to_polygons()), key=lambda p: p.area)
    # the 1x plate edge is a 4.8 x 12+ mm rectangle; studs/joints stick out of it, so use the widest rows
    x0, y0, x1, y1 = ps.bounds
    ys = np.linspace(y0 + .05, y1 - .05, 60)
    from shapely.geometry import LineString
    w = np.array([ps.intersection(LineString([(x0 - 1, y), (x1 + 1, y)])).length for y in ys])
    good = ys[w > .7 * np.median(w[w > .5 * w.max()])]
    y = (good.min() + good.max()) / 2
    row = ps.intersection(LineString([(x0 - 1, y), (x1 + 1, y)]))
    return row.centroid.x, y


def build():
    base = []
    for pid, name, how in PARTS:
        m, r, _ = solid(pid)
        base.append((pid, name, how, orient(m, how)))
    widths = [(b := m.bounding_box())[3] - b[0] for *_, m in base]
    x0 = (B.BED - sum(widths) - GAP_X * (len(base) - 1)) / 2
    objs = []
    for li, c in enumerate(LEVELS):
        x = x0
        y = B.BED / 2 + (li - 2) * PITCH_Y
        for (pid, name, how, m), w in zip(base, widths):
            h = m.bounding_box()[5]
            if how != "up":                 # slicer compensation is X-Y only: match it in Z
                m = m.scale((1, 1, (h - 2 * c) / h))
            m = mark(m, how, li + 1)
            st = {"xy_contour_compensation": f"{-c:.2f}", "xy_hole_compensation": f"{c:.2f}"}
            if how.startswith("side"):
                st.update(enable_support="1", support_type="tree(auto)", support_on_build_plate_only="1")
            objs.append((f"{li+1} dot - {name} ({pid}) clearance {c:.2f}", m.translate((x + w / 2, y, 0)), 1, st))
            x += w + GAP_X
    return objs


if __name__ == "__main__":
    objs = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "test.3mf"
    B.write_project(out, [("Fit test - 5 clearances", objs)], "Chewbacca 1.5x fit test", {"wall_loops": "3"})
    lo = np.min([o[1].bounding_box()[:3] for o in objs], 0)
    hi = np.max([o[1].bounding_box()[3:] for o in objs], 0)
    print(len(objs), "objects, extents", lo.round(1), hi.round(1), "bad:", [o[0] for o in objs if o[1].status() != m3.Error.NoError or len(o[1].decompose()) != 1])
