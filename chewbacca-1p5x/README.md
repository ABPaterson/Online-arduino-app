# Chewbacca (set 75371) at 1.5x: fit-test plate

| File | What it does |
|---|---|
| `ldraw_solid.py` | Turns an LDraw part into a watertight 1.5x solid and checks its volume |
| `make_test_plate.py` | Builds the 5-clearance fit-test project for a Bambu A1 |
| `bambu_3mf.py` | Bambu Studio project writer (one PLA slot), uses `../sherp-n1200-model/bbl_profiles` |

    pip install numpy scipy trimesh networkx shapely manifold3d pymeshlab
    LDRAW=/path/to/ldraw python make_test_plate.py test.3mf

Clearance is Bambu's per-object `xy_contour_compensation` (-c) and
`xy_hole_compensation` (+c). Parts printed on their side are also scaled in Z by
the same amount. Test-sliced in Bambu Studio 2.09.02.65: 4 h 23 min, 80 g.

Inside corners get a fillet of up to about 0.2 mm (0.35 mm on the clip) from the
shrink-wrap step.

Shapes are from the LDraw Parts Library, CC BY 4.0, https://www.ldraw.org.
