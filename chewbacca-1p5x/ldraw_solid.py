"""LDraw part -> watertight 1.5x solid (mm, Z up).

LDraw parts are surface models: studs just rest on faces and edges don't
always share corners, so they can't be printed as they are. Each part is
shrink-wrapped (CGAL alpha wrap, 0.01 mm offset) into one closed solid, then
its volume is compared with an independent voxel fill. A mismatch means the
wrap leaked inside or closed over a cavity, so a different wrap size is tried.

Set LDRAW to a folder holding the LDraw library (parts/ and p/, or flat).
"""
import os
from functools import lru_cache
import manifold3d as m3
import numpy as np
import pymeshlab
import trimesh
from scipy import ndimage

SCALE = 1.5
LDU = 0.4
ALPHAS = [float(a) for a in os.environ.get("ALPHAS", ".4 .55 .7 1.0 1.4 .25").split()]  # tried in order; below .4 mostly leaks
LIB = os.environ.get("LDRAW", "ldraw")


@lru_cache(None)
def index():
    out = {}
    for r, _, fs in os.walk(LIB):
        for f in fs:
            p = os.path.join(r, f)
            k = os.path.relpath(p, LIB).replace(os.sep, "/").lower()
            for pre in ("parts/", "p/"):
                if k.startswith(pre):
                    k = k[len(pre):]
                    break
            out.setdefault(k, p)
    return out


@lru_cache(None)
def triangles(name):
    k = name.lower().replace("\\", "/")
    p = index().get("48/" + k) or index().get(k)      # 48-sided curves instead of 16 where LDraw has them
    if p is None:
        raise FileNotFoundError(name)
    T = []
    for line in open(p, errors="replace"):
        t = line.split()
        if len(t) >= 15 and t[0] == "1":
            v = np.array(t[2:14], float)
            T.append(triangles(" ".join(t[14:])) @ v[3:].reshape(3, 3).T + v[:3])
        elif t and t[0] == "3":
            T.append(np.array(t[2:11], float).reshape(1, 3, 3))
        elif t and t[0] == "4":
            T.append(np.array(t[2:14], float).reshape(4, 3)[np.array([[0, 1, 2], [0, 2, 3]])])
    return np.concatenate(T) if T else np.zeros((0, 3, 3))


def raw(part):
    t = triangles(part + ".dat") * LDU * SCALE
    # LDraw is Y-down; (x,y,z)->(x,z,-y) is a pure rotation, so left/right parts keep their hand
    return np.stack([t[:, :, 0], t[:, :, 2], -t[:, :, 1]], 2)


def voxel_volume(t):
    h = 0.25 if np.ptp(t.reshape(-1, 3), axis=0).max() < 60 else 0.4
    lo = t.reshape(-1, 3).min(0)
    g = np.zeros(np.floor(np.ptp(t.reshape(-1, 3), axis=0) / h).astype(int) + 4, bool)
    for tri in t:
        e = np.linalg.norm(tri - np.roll(tri, 1, 0), axis=1).max()
        m = int(np.ceil(e / (h * .6))) + 1
        i, j = np.mgrid[0:m + 1, 0:m + 1]
        q = i + j <= m
        a, b = (i[q] / m)[:, None], (j[q] / m)[:, None]
        p = tri[0] * (1 - a - b) + tri[1] * a + tri[2] * b
        g[tuple((np.floor((p - lo) / h).astype(int) + 1).T)] = True
    f = ndimage.binary_fill_holes(g)
    return (f.sum() - .5 * (f & ~ndimage.binary_erosion(f)).sum()) * h ** 3


def solid(part, tol=0.04):
    """-> (Manifold, volume / voxel volume). Raises if no wrap size agrees within tol."""
    t = raw(part)
    want = voxel_volume(t)
    tm = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    tm.merge_vertices(digits_vertex=4)
    tm.update_faces(tm.nondegenerate_faces())
    v, f = trimesh.remesh.subdivide_to_size(tm.vertices, tm.faces, 1.5, max_iter=20)
    best = None
    for alpha in ALPHAS:
        ms = pymeshlab.MeshSet()
        ms.add_mesh(pymeshlab.Mesh(v, f))
        ms.generate_alpha_wrap(alpha=pymeshlab.PureValue(alpha), offset=pymeshlab.PureValue(.01))
        c = ms.current_mesh()
        m = m3.Manifold(m3.Mesh(c.vertex_matrix().astype(np.float32), c.face_matrix().astype(np.uint32))).simplify(.008)
        r = m.volume() / want
        if best is None or abs(r - 1) < abs(best[1] - 1):
            best = (m, r, alpha)
        if abs(r - 1) <= tol:
            break
    if abs(best[1] - 1) > tol:
        raise ValueError(f"{part}: no clean solid, best volume ratio {best[1]:.2f}")
    return best
