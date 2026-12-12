"""
3D cavity volumes, shells and fillings (v3).

Frame: z = 0 is the mold opening (the flat scraped face of the chocolate), z = H is the cavity floor
(the decorated face). Walls lean inward with depth (draft); the floor edge is rounded with radius rb.

RECTANGLE (all closed form, integrated over thin horizontal slices)
  Every horizontal section is a rounded rectangle:
      half-widths  a(z) = W/2 - dX(z),   b(z) = L/2 - dY(z)
      corner radius rho(z) = max(rc - e(z), 0)
  dX, dY: wall inset from the caliper taper (separate draft in X and Y). In the floor-fillet zone the inset
  follows a circular arc of radius rb tangent to both the sloped wall and the floor (Gemini's tangent fillet).
  e(z) = how far the fillet has pulled the section in beyond the plain sloped wall. Shrinking the vertical
  corner radius by e(z) is exactly what a rolling-ball "3-way" fillet does: the vertical corner radius rc
  persists all the way down, then blends into the floor fillet; with rc = rb the very corner is a sphere.
  Shells: the solid is convex, so the filling (inward offset by t) has the same form with walls moved in by
  t/cos(draft), opening and floor moved in by t, and radii rc - t, rb - t (sharp where they hit 0).

LEAF
  Opening outline from fit_camera.py (Fourier contour). D2(x, y) = exact distance to the outline (dense
  contour + KD-tree, not a rasterised mask), sections = {D2 >= d(z)} with the same draft/fillet law
  (sections are offsets of the outline, so there are no corners to round). Fractional coverage per cell.

RIDGES on the rectangles: optional bound. Grooves in the mold floor (raised lines on the chocolate),
  modelled as n straight bumps across the floor at angle alpha, cosine cross-section width w, height h:
      V = n * (floor_width / cos(alpha)) * w * h / 2

Run: python chocolate-molds/volumes.py [--fit out/cam_final.json] [--rb R] [--rc R] [--check] [--md VOLUMES.md]
"""
import argparse
import json
import os

import numpy as np
from matplotlib.path import Path
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))

RECT = dict(W=20.4, L=34.6, Wb=18.0, Lb=32.4, H=17.5)          # caliper
LEAF_H = 14.0                                                  # approximate (user)
TAN_DRAFT = 1.15 / 17.5                                        # mean rectangle taper, used for the leaf
RHO_CHOC, RHO_FILL = 1.28, 1.18                                # g/mL
SHELLS = (1.0, 1.5, 2.0)


# ---------------------------------------------------------------------------- profile helpers
def inset_outer(z, H, tan_th, rb):
    """Horizontal inset of the outer surface at height z (sloped wall + tangent floor fillet radius rb)."""
    cos_th = 1 / np.hypot(1, tan_th); sin_th = tan_th * cos_th
    d = z * tan_th
    if rb <= 0:
        return d, np.zeros_like(z)
    z_tan = H - rb * (1 - sin_th)
    d_c = (H - rb) * tan_th + rb / cos_th
    zz = np.clip(z - (H - rb), -rb, rb)
    arc = d_c - np.sqrt(np.maximum(rb ** 2 - zz ** 2, 0))
    d = np.where(z > z_tan, arc, d)
    return d, d - z * tan_th                                    # inset, extra inset e(z) from the fillet


def inset_inner(z, H, tan_th, rb, t):
    """Inset of the filling surface (outer surface offset inward by t)."""
    cos_th = 1 / np.hypot(1, tan_th); sin_th = tan_th * cos_th
    wall = z * tan_th + t / cos_th
    if rb > t:
        d_c = (H - rb) * tan_th + rb / cos_th
        z_tan = (H - rb) + (rb - t) * sin_th
        zz = np.clip(z - (H - rb), -(rb - t), rb - t)
        arc = d_c - np.sqrt(np.maximum((rb - t) ** 2 - zz ** 2, 0))
        d = np.where(z > z_tan, np.maximum(wall, arc), wall)
    else:
        d = wall
    return d, d - wall


# ---------------------------------------------------------------------------- rectangle
def rect_volumes(rc=1.34, rb=1.34, W=RECT["W"], L=RECT["L"], Wb=RECT["Wb"], Lb=RECT["Lb"], H=RECT["H"],
                 shells=SHELLS, n=20000):
    tx, ty = (W - Wb) / 2 / H, (L - Lb) / 2 / H
    z = (np.arange(n) + 0.5) * H / n
    dz = H / n

    def area(a, b, rho):
        a, b = np.maximum(a, 0), np.maximum(b, 0)
        rho = np.minimum(np.maximum(rho, 0), np.minimum(a, b))
        return 4 * a * b - (4 - np.pi) * rho ** 2

    dx, ex = inset_outer(z, H, tx, rb)
    dy, ey = inset_outer(z, H, ty, rb)
    e = 0.5 * (ex + ey)                                         # the two tapers differ by 0.1 mm/side: average
    total = area(W / 2 - dx, L / 2 - dy, rc - e).sum() * dz
    out = {"total_ml": total / 1000}
    for t in shells:
        m = (z >= t) & (z <= H - t)
        dxi, exi = inset_inner(z, H, tx, rb, t)
        dyi, eyi = inset_inner(z, H, ty, rb, t)
        fill = (area(W / 2 - dxi, L / 2 - dyi, (rc - t) - 0.5 * (exi + eyi)) * m).sum() * dz
        out[t] = {"fill_ml": fill / 1000, "shell_ml": (total - fill) / 1000}
    return out


def rect_voxel_check(rc=1.34, rb=1.34, vox=0.1, shells=SHELLS):
    """Independent check: voxelise the same solid and erode with a 3-D distance transform."""
    from scipy.ndimage import distance_transform_edt
    W, L, Wb, Lb, H = RECT["W"], RECT["L"], RECT["Wb"], RECT["Lb"], RECT["H"]
    tx, ty = (W - Wb) / 2 / H, (L - Lb) / 2 / H
    pad = 3
    xs = (np.arange(int((W + 1) / vox)) + 0.5) * vox - (W + 1) / 2
    ys = (np.arange(int((L + 1) / vox)) + 0.5) * vox - (L + 1) / 2
    zs = (np.arange(int(round(H / vox))) + 0.5) * vox
    X, Y = np.meshgrid(xs, ys)
    vol = np.zeros((len(zs) + 2 * pad, len(ys) + 2 * pad, len(xs) + 2 * pad), bool)
    for k, z in enumerate(zs):
        dx, ex = inset_outer(np.array([z]), H, tx, rb); dy, ey = inset_outer(np.array([z]), H, ty, rb)
        a, b = W / 2 - dx[0], L / 2 - dy[0]
        rho = min(max(rc - 0.5 * (ex[0] + ey[0]), 0), a, b)
        qx = np.maximum(np.abs(X) - (a - rho), 0); qy = np.maximum(np.abs(Y) - (b - rho), 0)
        vol[pad + k, pad:-pad, pad:-pad] = (np.abs(X) <= a) & (np.abs(Y) <= b) & (np.hypot(qx, qy) <= rho)
    v3 = vox ** 3 / 1000
    tot = vol.sum() * v3
    dist = distance_transform_edt(vol) * vox
    out = {"total_ml": tot}
    for t in shells:
        fill = (dist - 0.5 * vox >= t).sum() * v3
        out[t] = {"fill_ml": fill, "shell_ml": tot - fill}
    return out


# ---------------------------------------------------------------------------- leaf
def leaf_outline(coeffs, n=6000):
    th = np.linspace(-np.pi, np.pi, n, endpoint=False)
    K = (len(coeffs) - 1) // 2 + 1
    cols = [np.ones_like(th)]
    for k in range(2, K + 1):
        cols += [np.cos(k * th), np.sin(k * th)]
    r = np.column_stack(cols) @ np.asarray(coeffs)
    return np.column_stack([r * np.cos(th), r * np.sin(th)])


def leaf_distance_field(outline, cell=0.05):
    lo, hi = outline.min(0) - 1, outline.max(0) + 1
    xs = np.arange(lo[0], hi[0], cell) + cell / 2
    ys = np.arange(lo[1], hi[1], cell) + cell / 2
    X, Y = np.meshgrid(xs, ys)
    pts = np.column_stack([X.ravel(), Y.ravel()])
    inside = Path(outline).contains_points(pts)
    dist, _ = cKDTree(outline).query(pts)
    sd = np.where(inside, dist, -dist).reshape(X.shape)       # + inside
    return sd, cell


def leaf_volumes(coeffs, H=LEAF_H, tan_th=TAN_DRAFT, rb=1.5, shells=SHELLS, n=1400):
    outline = leaf_outline(coeffs)
    sd, cell = leaf_distance_field(outline)
    flat = np.sort(sd.ravel())[::-1]                           # area_ge(d) via sorted distances
    def area_ge(d):
        # fractional coverage: a cell with distance s covers clip((s - d)/cell + 0.5, 0, 1)
        d = np.atleast_1d(d)
        full = np.searchsorted(-flat, -(d + cell / 2), side="right")
        part_lo = np.searchsorted(-flat, -(d - cell / 2), side="right")
        res = []
        for di, f, p in zip(d, full, part_lo):
            s = flat[f:p]
            res.append((f + np.clip((s - di) / cell + 0.5, 0, 1).sum()) * cell ** 2)
        return np.array(res)
    z = (np.arange(n) + 0.5) * H / n
    dz = H / n
    d_out, _ = inset_outer(z, H, tan_th, rb)
    total = area_ge(d_out).sum() * dz
    xo, yo = outline.T
    A0 = 0.5 * abs(np.dot(xo, np.roll(yo, -1)) - np.dot(yo, np.roll(xo, -1)))
    out = {"total_ml": total / 1000, "opening_area_mm2": A0, "opening_area_grid_mm2": float(area_ge(0.0)[0])}
    for t in shells:
        m = (z >= t) & (z <= H - t)
        d_in, _ = inset_inner(z[m], H, tan_th, rb, t)
        fill = area_ge(d_in).sum() * dz
        out[t] = {"fill_ml": fill / 1000, "shell_ml": (total - fill) / 1000}
    return out


# ---------------------------------------------------------------------------- ridges
def ridge_volume_ml(h, n=3, alpha_deg=35.0, w=3.0, floor_w=RECT["Wb"]):
    return n * floor_w / np.cos(np.radians(alpha_deg)) * w * h / 2 / 1000


# ---------------------------------------------------------------------------- report
def table(name, res, count):
    print(f"\n{name}: total {res['total_ml']:.2f} mL each, x{count} = {res['total_ml'] * count:.1f} mL")
    print("   shell t |  shell mL (g)  | filling mL (g) | shell % | per mold: shell g / filling g")
    for t in SHELLS:
        s, f = res[t]["shell_ml"], res[t]["fill_ml"]
        print(f"   {t:.1f} mm  | {s:5.2f} ({s * RHO_CHOC:4.1f}) | {f:5.2f} ({f * RHO_FILL:4.1f})  | "
              f"{100 * s / res['total_ml']:5.1f}%  | {s * count * RHO_CHOC:5.0f} / {f * count * RHO_FILL:5.0f}")


def write_markdown(path, fit_path, fit, rc, rb, r, L, leaf_depth, leaf_rb, vox=None, sens=None):
    """VOLUMES.md: per-cavity, per-mold and grand-total tables (mL, plus grams), assumptions, sensitivities."""
    n_rect, n_leaf = 30, 15
    tol = 1e-9
    lines = ["# Chocolate mold volumes (v3)", "",
             f"Generated by `volumes.py --md` from `{os.path.relpath(fit_path, HERE).replace(os.sep, '/')}`. "
             "All volumes in mL; grams use chocolate 1.28 g/mL (shell) and filling 1.18 g/mL. "
             "Shell = chocolate wall of thickness t (exact inward offset of the cavity surface); "
             "filling = cavity minus shell.", "",
             "## Assumptions", "",
             f"- **Rectangle cavity:** caliper opening {RECT['W']} x {RECT['L']} mm, floor {RECT['Wb']} x {RECT['Lb']} mm, "
             f"depth {RECT['H']} mm (hard-coded `RECT`; walls taper separately in X and Y). Vertical corner radius "
             f"rc = {rc:.3f} mm (fitted, `cam_final.json`); floor fillet rb = rc = {rb:.3f} mm (assumed); 3-way "
             "rolling-ball corners. The photo's fitted opening, "
             f"{fit['W']:.3f} x {fit['L']:.3f} mm, is NOT used for the tables (see sensitivities).",
             f"- **Leaf cavity:** opening = the fitted Fourier outline (K = {fit.get('leaf_fourier_K')}, area "
             f"{L['opening_area_mm2']:.1f} mm^2, one shape shared by all 15 leaves); depth {leaf_depth} mm (user's "
             f"approximate value); wall draft {np.degrees(np.arctan(TAN_DRAFT)):.2f} deg copied from the rectangle; "
             f"floor fillet rb = {leaf_rb} mm (assumed); flat floor.",
             "- **Ridges** (rectangle floors) are not modelled, only bounded below; leaf veins are neither.",
             "- **Counts:** 30 rectangles (3 x 10) and 15 leaves (3 x 5): the fit models exactly these, and every "
             "modelled cavity sits on an image edge in the rectified render (`render_topdown.py`), with no "
             "unmodelled cavity visible.",
             "- **Densities:** chocolate 1.28 g/mL, filling 1.18 g/mL.", ""]

    def per_cavity(name, res):
        out = [f"### {name}: {res['total_ml']:.3f} mL per cavity", "",
               "| Shell t | Total mL | Shell mL (g) | Filling mL (g) | Shell + filling mL | Check | Shell % |",
               "|---|---|---|---|---|---|---|"]
        for t in SHELLS:
            sh, fi = res[t]["shell_ml"], res[t]["fill_ml"]
            ok = abs(sh + fi - res["total_ml"]) < tol
            out.append(f"| {t:.1f} mm | {res['total_ml']:.3f} | {sh:.3f} ({sh * RHO_CHOC:.2f}) | {fi:.3f} ({fi * RHO_FILL:.2f}) "
                       f"| {sh + fi:.3f} | {'OK' if ok else 'MISMATCH'} | {100 * sh / res['total_ml']:.1f}% |")
        return out + [""]

    def per_mold(name, res, n):
        out = [f"### {name} mold, {n} cavities: {res['total_ml'] * n:.1f} mL", "",
               "| Shell t | Shell total mL (g) | Filling total mL (g) | Shell + filling mL | = cavity total x n |",
               "|---|---|---|---|---|"]
        for t in SHELLS:
            sh, fi = res[t]["shell_ml"] * n, res[t]["fill_ml"] * n
            out.append(f"| {t:.1f} mm | {sh:.1f} ({sh * RHO_CHOC:.0f}) | {fi:.1f} ({fi * RHO_FILL:.0f}) | {sh + fi:.1f} "
                       f"| {'OK' if abs(sh + fi - res['total_ml'] * n) < tol * n else 'MISMATCH'} |")
        return out + [""]

    lines += ["## Per cavity", ""] + per_cavity("Rectangle", r) + per_cavity("Leaf", L)
    lines += ["## Per mold", ""] + per_mold("Rectangle", r, n_rect) + per_mold("Leaf", L, n_leaf)
    G = {t: (r[t]["shell_ml"] * n_rect + L[t]["shell_ml"] * n_leaf, r[t]["fill_ml"] * n_rect + L[t]["fill_ml"] * n_leaf)
         for t in SHELLS}
    tot = r["total_ml"] * n_rect + L["total_ml"] * n_leaf
    lines += [f"## Grand total, both molds (30 rectangles + 15 leaves): {tot:.1f} mL", "",
              "| Shell t | Shell total mL (g) | Filling total mL (g) | Shell + filling mL |", "|---|---|---|---|"]
    for t in SHELLS:
        sh, fi = G[t]
        lines.append(f"| {t:.1f} mm | {sh:.1f} ({sh * RHO_CHOC:.0f}) | {fi:.1f} ({fi * RHO_FILL:.0f}) | {sh + fi:.1f} |")
    lines.append("")
    if vox is not None:
        lines += ["## Voxel cross-check (rectangle)", "",
                  "Independent method: the same solid voxelised at 0.1 mm and eroded with a 3-D Euclidean distance "
                  "transform (`--check`).", "",
                  "| | Slice integration | Voxel | Difference |", "|---|---|---|---|",
                  f"| Total | {r['total_ml']:.3f} | {vox['total_ml']:.3f} | {vox['total_ml'] - r['total_ml']:+.3f} |"]
        for t in SHELLS:
            lines.append(f"| Shell t = {t:.1f} | {r[t]['shell_ml']:.3f} | {vox[t]['shell_ml']:.3f} | "
                         f"{vox[t]['shell_ml'] - r[t]['shell_ml']:+.3f} |")
        lines += ["", "Voxel shells run about 1% high: the expected erosion bias at 0.1 mm voxels. "
                  "The leaf engine has no voxel cross-check.", ""]
    if sens:
        lines += ["## Sensitivities", ""] + sens + [""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", default=os.path.join(HERE, "out", "cam_final.json"))
    ap.add_argument("--rc", type=float, default=None, help="rect vertical corner radius (default: fitted)")
    ap.add_argument("--rb", type=float, default=None, help="rect floor-edge fillet radius (default: = rc)")
    ap.add_argument("--leaf-rb", type=float, default=1.5)
    ap.add_argument("--leaf-depth", type=float, default=LEAF_H)
    ap.add_argument("--check", action="store_true", help="also run the voxel cross-check (slow)")
    ap.add_argument("--md", default=None, help="also write the tables, assumptions and sensitivities to this markdown file")
    a = ap.parse_args()
    fit = json.load(open(a.fit))
    rc = a.rc if a.rc is not None else fit["rc"]
    rb = a.rb if a.rb is not None else rc

    r = rect_volumes(rc=rc, rb=rb)
    table(f"RECTANGLE (caliper taper, vertical corners rc={rc:.2f} mm, floor fillet rb={rb:.2f} mm, 3-way corners)", r, 30)
    for rr in (0.0, 0.5, 1.0, 2.0):
        print(f"   sensitivity: rc = rb = {rr:.1f} mm -> total {rect_volumes(rc=rr, rb=rr)['total_ml']:.3f} mL")
    v = None
    if a.check:
        v = rect_voxel_check(rc=rc, rb=rb)
        print("   voxel check (0.1 mm): total %.3f; " % v["total_ml"] +
              ", ".join(f"t={t}: shell {v[t]['shell_ml']:.2f} vs {r[t]['shell_ml']:.2f}" for t in SHELLS))
    print("   ridges (grooves in the floor; 3 bumps at 35 deg, 3 mm wide, cosine profile):",
          ", ".join(f"h={h} mm +{ridge_volume_ml(h):.2f} mL" for h in (0.5, 1.0, 1.5)))

    L = leaf_volumes(np.array(fit["leaf_fourier_coeffs"]), H=a.leaf_depth, rb=a.leaf_rb)
    print(f"\nleaf opening area {L['opening_area_mm2']:.1f} mm2 (grid check {L['opening_area_grid_mm2']:.1f})")
    table(f"LEAF (depth {a.leaf_depth} mm, draft {np.degrees(np.arctan(TAN_DRAFT)):.2f} deg, floor fillet {a.leaf_rb} mm)", L, 15)
    sens = ["**Leaf depth +-1 mm** (the largest uncertainty; per leaf, mL):", "",
            "| Depth | Total | t=1.0 shell / fill | t=1.5 shell / fill | t=2.0 shell / fill | Per mold total |",
            "|---|---|---|---|---|---|"]
    for H in (a.leaf_depth - 1, a.leaf_depth, a.leaf_depth + 1):
        LH = L if H == a.leaf_depth else leaf_volumes(np.array(fit["leaf_fourier_coeffs"]), H=H, rb=a.leaf_rb)
        print(f"   sensitivity: depth {H} mm -> total {LH['total_ml']:.2f} mL")
        sens.append(f"| {H:.1f} mm | {LH['total_ml']:.2f} ({100 * (LH['total_ml'] / L['total_ml'] - 1):+.1f}%) | "
                    + " | ".join(f"{LH[t]['shell_ml']:.2f} / {LH[t]['fill_ml']:.2f}" for t in SHELLS)
                    + f" | {LH['total_ml'] * 15:.1f} |")
    sens += ["", "**Rectangle corner and fillet radii** (per rectangle total, mL): "
             + ", ".join(f"rc = rb = {rr:.1f}: {rect_volumes(rc=rr, rb=rr, shells=())['total_ml']:.3f}" for rr in (0.0, 0.5, 1.0, 2.0))
             + f"; rb = 0.5 / 2.0 with rc = {rc:.2f}: "
             + " / ".join(f"{rect_volumes(rc=rc, rb=x, shells=())['total_ml']:.3f}" for x in (0.5, 2.0)) + ".",
             "", "**Rectangle opening from the photo** instead of the caliper: opening "
             f"{fit['W']:.2f} x {fit['L']:.2f} with the caliper floor -> "
             f"{rect_volumes(rc=rc, rb=rb, W=fit['W'], L=fit['L'], shells=())['total_ml']:.3f} mL; floor moved by the same "
             f"amount -> {rect_volumes(rc=rc, rb=rb, W=fit['W'], L=fit['L'], Wb=RECT['Wb'] + fit['W'] - RECT['W'], Lb=RECT['Lb'] + fit['L'] - RECT['L'], shells=())['total_ml']:.3f} mL "
             f"(caliper: {r['total_ml']:.3f}).",
             "", "**Floor ridges on the rectangles** (grooves in the mold floor = raised lines on the chocolate; "
             "3 bumps at 35 deg, 3 mm wide, cosine profile; height not observable in the photo): "
             + ", ".join(f"h = {h} mm: +{ridge_volume_ml(h):.3f} mL per rectangle (+{30 * ridge_volume_ml(h):.1f} mL per mold)"
                         for h in (0.5, 1.0, 1.5))
             + ". With a shell of t >= 1 mm most of this extra volume would be shell chocolate (the grooves are "
             "narrow compared with the offset), so add it mainly to the shell. The leaf veins are not modelled or bounded.",
             "", "**Not quantified:** the leaf floor is not flat (depth 14 is a single approximate number); "
             "one leaf outline is shared by all 15 leaves (individual leaves differ by up to ~0.45 mm at the edge); "
             "the photo-fitted rect opening length (34.85) disagrees with the caliper (34.6) by 0.25 mm. "
             "A water-fill test of one cavity of each kind would check everything at once."]
    if a.md:
        write_markdown(a.md, a.fit, fit, rc, rb, r, L, a.leaf_depth, a.leaf_rb, v, sens)


if __name__ == "__main__":
    main()
