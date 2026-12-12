"""
Perspective-corrected, to-scale top-down render of the mold-top plane (Z = 0) from a saved fit_camera.py fit.

Every output pixel is a point (X, Y, 0) in world mm. It is pushed through the full fitted camera
(R, t, f, k1 radial distortion, principal point at the image centre: fit_camera.Model.project) into the
full-size original photo and sampled there with cv2.remap (bilinear). Nothing is warped by a homography:
the inverse map is the camera model itself, so lens distortion is removed too.

The fitted shapes are then drawn directly in world mm on the rectified image (1 px anti-aliased lines):
    red    = the 30 rectangle cavities (fitted W x L, rounded corners rc)
    green  = the 15 leaves (shared Fourier outline, leaf-mold pose)
    cyan   = rect-mold outline        orange = leaf-mold outline
    faint white grid every 10 mm (brighter every 50 mm), 50 mm scale bar, legend strip below the image.
The ruler lies on the TABLE (Z = 23.8 mm below the mold tops). In a Z = 0 rectification it is seen along
the camera rays, so it appears shifted (towards the camera nadir) and about 6% under-scale. Its model
inch ticks are marked (magenta) where they appear in this view.

Pixel convention: output pixel (i, j) has its centre at X = X0 + (j + 0.5)/S, Y = Y0 + (i + 0.5)/S.
Photo pixel centres are at integer coordinates (the same convention fit_camera uses with cv2.remap).

Writes:
    out/final_topdown.png               the render (image + legend strip below it)
    out/final_topdown.json              frame: X0, Y0, px/mm, size (to map pixels back to mm)
    out/zoom/topdown_<name>.png         4x nearest-neighbour crops with the shapes redrawn at 4x
and prints the verification: edge offsets measured in the rectified image along each shape's normal,
and per-cavity rectangle sizes / squareness measured from the rectified image.

Run (from chocolate-molds/): python render_topdown.py [--tag final] [--ppm 10] [--margin 10] [--no-ruler]
"""
import argparse
import json
import os

import cv2
import numpy as np

import fit_camera as fc

RED, GREEN, CYAN, ORANGE = (60, 60, 255), (60, 255, 60), (255, 255, 0), (0, 165, 255)   # BGR
MAGENTA = (255, 0, 255)
SH = 4                                   # sub-pixel bits for cv2 drawing


# ---------------------------------------------------------------------------- loading
def load_fit(tag):
    j = json.load(open(os.path.join(fc.OUT, f"cam_{tag}.json")))
    p = np.load(os.path.join(fc.OUT, f"cam_{tag}_p.npy"))
    img = cv2.imread(fc.PHOTO)                                     # BGR, full size
    model = fc.Model(img.shape, j.get("K", 16), j.get("free_size", True), j.get("k1_used", True), True)
    assert len(p) == model.n, (len(p), model.n)
    return model, model.unpack(p), img, j


# ---------------------------------------------------------------------------- world shapes (mm, Z = 0)
def shapes(model, d, n=1200):
    """Closed world-XY polylines: list of (name, colour, [arrays])."""
    rx, ry, _, _ = fc.rrect_points(np.linspace(0, 1, n, endpoint=False), d["WL"][0], d["WL"][1], d["rc"])
    x0, dx, y0, dy = d["rgrid"]
    rects = [np.column_stack([x0 + c * dx + rx, y0 + r * dy + ry]) for r in range(3) for c in range(10)]
    th = np.linspace(-np.pi, np.pi, n, endpoint=False)
    it = np.array([(1, r, c, t) for r in range(3) for c in range(5) for t in th])
    leaves = list(model.contour(d, it)[0].reshape(15, n, 2))
    boxes = []
    for kind in (2, 3):
        it = np.array([(kind, 0, 0, t) for t in np.linspace(0, 1, 4 * n, endpoint=False)])
        boxes.append(model.contour(d, it)[0])
    return [("rect cavities", RED, rects), ("leaves", GREEN, leaves),
            ("rect-mold outline", CYAN, [boxes[0]]), ("leaf-mold outline", ORANGE, [boxes[1]])]


def ruler_apparent(model, d, every=8):
    """Model ruler ticks (table plane, Z = Z_RULER) and the points where their camera rays cross Z = 0."""
    tick_px, tick_idx, _, _ = fc.load_ruler()
    x0r, ang, org = d["ruler"]
    u = np.array([np.sin(ang), np.cos(ang)])
    idx = np.arange(0, int(tick_idx.max()) + 1, every)
    W = np.array([x0r, 0.0]) + (org + idx * fc.TICK_MM)[:, None] * u
    C = model.cam_centre(d)
    s = (0.0 - C[2]) / (fc.Z_RULER - C[2])
    return idx, W, C[:2] + s * (W - C[:2]), s


# ---------------------------------------------------------------------------- rectification
def rectify(model, d, img, X0, Y0, S, w, h):
    X = X0 + (np.arange(w) + 0.5) / S
    Y = Y0 + (np.arange(h) + 0.5) / S
    out = np.zeros((h, w, 3), np.uint8)
    mapx = np.empty((h, w), np.float32); mapy = np.empty((h, w), np.float32)
    for i0 in range(0, h, 256):                                    # in row blocks to bound memory
        i1 = min(h, i0 + 256)
        XX, YY = np.meshgrid(X, Y[i0:i1])
        uv = model.project(d, np.column_stack([XX.ravel(), YY.ravel(), np.zeros(XX.size)]))
        mapx[i0:i1] = uv[:, 0].reshape(XX.shape); mapy[i0:i1] = uv[:, 1].reshape(XX.shape)
    out = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(40, 40, 40))
    return out, mapx, mapy


def to_px(P, X0, Y0, S, zoom=1, ox=0, oy=0):
    """World mm -> (zoomed) output pixel coords, fixed-point for cv2 drawing."""
    q = np.column_stack([(P[:, 0] - X0) * S - ox, (P[:, 1] - Y0) * S - oy])     # pixel units, centre = +0.5
    q = q * zoom - 0.5
    return (q * (1 << SH)).round().astype(np.int32)


def draw_shapes(im, shp, X0, Y0, S, zoom=1, ox=0, oy=0):
    for _, col, polys in shp:
        for P in polys:
            cv2.polylines(im, [to_px(P, X0, Y0, S, zoom, ox, oy)], True, col, 1, cv2.LINE_AA, shift=SH)


def draw_grid(im, X0, Y0, S, w, h):
    ov = im.copy()
    for k, axis in ((0, "x"), (1, "y")):
        lo, hi = (X0, X0 + w / S) if axis == "x" else (Y0, Y0 + h / S)
        for v in np.arange(np.ceil(lo / 10) * 10, hi, 10):
            pix = (v - (X0 if axis == "x" else Y0)) * S - 0.5
            major = abs(v % 50) < 1e-6
            col = (255, 255, 255) if major else (200, 200, 200)
            if axis == "x":
                a, b = (pix, 0), (pix, h - 1)
            else:
                a, b = (0, pix), (w - 1, pix)
            A = tuple(int(round(c * (1 << SH))) for c in a); B = tuple(int(round(c * (1 << SH))) for c in b)
            cv2.line(ov, A, B, col, 1, cv2.LINE_AA, shift=SH)
            if major:
                lab = f"{int(v)}"
                pos = (int(pix) + 3, 14) if axis == "x" else (3, int(pix) - 3)
                cv2.putText(ov, lab, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.35, im, 0.65, 0, dst=im)


def legend_strip(w, S, ruler_scale, extent):
    hgt = 190
    L = np.full((hgt, w, 3), 255, np.uint8)
    fnt, sc = cv2.FONT_HERSHEY_SIMPLEX, 0.7
    # scale bar: 50 mm, ticks every 10 mm
    x0, y0 = 30, 40
    cv2.rectangle(L, (x0, y0), (x0 + int(50 * S), y0 + 8), (0, 0, 0), -1)
    for k in range(6):
        xx = x0 + int(round(10 * k * S))
        cv2.line(L, (xx, y0 - 6), (xx, y0 + 14), (0, 0, 0), 1)
    cv2.putText(L, f"50 mm  ({S:g} px/mm; grid 10 mm)", (x0 + int(50 * S) + 15, y0 + 10), fnt, sc, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(L, f"Orthographic top-down view of the mold-top plane Z=0, rectified through the fitted camera "
                   f"(f, R, t, k1). Scale {S:g} px/mm. X {extent[0]:g}..{extent[1]:g} mm, Y {extent[2]:g}..{extent[3]:g} mm.",
                (30, 85), fnt, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    items = [("rect cavities (30)", RED), ("leaves (15)", GREEN), ("rect-mold outline", CYAN),
             ("leaf-mold outline", ORANGE), ("ruler inch ticks (apparent)", MAGENTA)]
    xx = 30
    for lab, col in items:
        cv2.line(L, (xx, 120), (xx + 40, 120), col, 3, cv2.LINE_AA)
        cv2.putText(L, lab, (xx + 50, 126), fnt, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
        xx += 60 + cv2.getTextSize(lab, fnt, 0.6, 1)[0][0] + 25
    cv2.putText(L, f"Ruler / tape caveat: both lie on the table, ~23.8 mm below Z=0. Here they appear shifted towards the camera "
                   f"nadir and under-scale (x{ruler_scale:.3f}: 1 inch shows as {25.4 * ruler_scale:.1f} mm). Do not measure with them.",
                (30, 165), fnt, 0.55, (0, 0, 160), 1, cv2.LINE_AA)
    return L


# ---------------------------------------------------------------------------- verification
def edge_offsets(rect_bgr, shp_world, model, d, X0, Y0, S, buf_mm=1.0):
    """Search the rectified image along each shape's outward normal (same features and polarities as
    fit_camera.detect) and return signed offsets in mm (+ = image edge outside the drawn shape)."""
    rgb = cv2.cvtColor(rect_bgr, cv2.COLOR_BGR2RGB)
    grads = fc.feature_grads(rgb, sigma=1.0 * S / 4.4)            # ~1 photo px of smoothing
    res = {}
    n = 150
    s = (np.arange(n) + 0.5) / n
    th = np.linspace(-np.pi, np.pi, 180, endpoint=False)
    sets = {0: np.array([(0, r, c, si) for r in range(3) for c in range(10) for si in s]),
            1: np.array([(1, r, c, t) for r in range(3) for c in range(5) for t in th]),
            2: np.array([(2, 0, 0, t) for t in (np.arange(1200) + 0.5) / 1200]),
            3: np.array([(3, 0, 0, t) for t in (np.arange(1200) + 0.5) / 1200])}
    ns = np.arange(-buf_mm, buf_mm + 1e-9, 0.02)
    for kind, items in sets.items():
        P, Nn, _ = model.contour(d, items)
        ok = fc.box_side_ok(items, Nn)                             # same observable sides as the fit
        P, Nn, items = P[ok], Nn[ok], items[ok]
        gx, gy = grads[kind]
        b = 1.6 if kind >= 2 else 1.0
        u = ((P[:, :1] + Nn[:, :1] * ns * b - X0) * S - 0.5).astype(np.float32)
        v = ((P[:, 1:] + Nn[:, 1:] * ns * b - Y0) * S - 0.5).astype(np.float32)
        prof = cv2.remap(gx, u, v, cv2.INTER_LINEAR) * Nn[:, :1] + cv2.remap(gy, u, v, cv2.INTER_LINEAR) * Nn[:, 1:]
        if kind >= 2:
            prof = -prof
            strong = prof > 0.5 * prof.max(1, keepdims=True)
            loc = np.zeros_like(strong)
            loc[:, 1:-1] = (prof[:, 1:-1] >= prof[:, :-2]) & (prof[:, 1:-1] >= prof[:, 2:])
            cand = strong & loc
            j = np.where(cand.any(1), len(ns) - 1 - np.argmax(cand[:, ::-1], axis=1), prof.argmax(1))
        else:
            j = prof.argmax(1)
        jj = np.clip(j, 1, len(ns) - 2); ar = np.arange(len(j))
        a_, b_, c_ = prof[ar, jj - 1], prof[ar, jj], prof[ar, jj + 1]
        den = a_ - 2 * b_ + c_
        sub = np.where(np.abs(den) > 1e-6, np.clip(0.5 * (a_ - c_) / np.where(den == 0, 1, den), -0.5, 0.5), 0)
        o = (ns[0] + (jj + sub) * (ns[1] - ns[0])) * b
        good = (j > 0) & (j < len(ns) - 1) & (b_ > 2.0 / S * 4.4 / 2)
        res[kind] = o[good], items[good]
    return res


def rect_measure(rect_bgr, d, X0, Y0, S, buf_mm=0.6):
    """Per cavity, from the RECTIFIED IMAGE ONLY: detect the four straight sides (rim edge, gray gradient,
    brighter outward, like the fit), fit a line to each side and report width, length, side angles."""
    gray = cv2.cvtColor(rect_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(gray, (0, 0), S / 4.4)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 8
    W, L, rc = d["WL"][0], d["WL"][1], d["rc"]
    x0, dx, y0, dy = d["rgrid"]
    ns = np.arange(-buf_mm, buf_mm + 1e-9, 0.02)
    rows = []
    for r in range(3):
        for c in range(10):
            cx, cy = x0 + c * dx, y0 + r * dy
            lines = {}
            for side, (nx, ny) in {"T": (0, -1), "B": (0, 1), "L": (-1, 0), "R": (1, 0)}.items():
                half_span = (W / 2 - rc - 1.0) if ny else (L / 2 - rc - 1.0)
                tt = np.linspace(-half_span, half_span, 60)
                if ny:
                    px, py = cx + tt, np.full_like(tt, cy + ny * L / 2)
                else:
                    px, py = np.full_like(tt, cx + nx * W / 2), cy + tt
                u = ((px[:, None] + nx * ns - X0) * S - 0.5).astype(np.float32)
                v = ((py[:, None] + ny * ns - Y0) * S - 0.5).astype(np.float32)
                prof = cv2.remap(gx, u, v, cv2.INTER_LINEAR) * nx + cv2.remap(gy, u, v, cv2.INTER_LINEAR) * ny
                j = prof.argmax(1)
                k = (j > 0) & (j < len(ns) - 1)
                jj = np.clip(j, 1, len(ns) - 2); ar = np.arange(len(j))
                a_, b_, c_ = prof[ar, jj - 1], prof[ar, jj], prof[ar, jj + 1]
                den = a_ - 2 * b_ + c_
                sub = np.where(np.abs(den) > 1e-6, np.clip(0.5 * (a_ - c_) / np.where(den == 0, 1, den), -0.5, 0.5), 0)
                off = (ns[0] + (jj + sub) * (ns[1] - ns[0]))[k]
                # robust line fit: position along the normal as a linear function of tt
                A = np.column_stack([np.ones(k.sum()), tt[k]])
                for _ in range(3):
                    coef, *_ = np.linalg.lstsq(A, off, rcond=None)
                    rr = off - A @ coef
                    keep = np.abs(rr) < max(3 * 1.4826 * np.median(np.abs(rr)), 0.03)
                    A, off = A[keep], off[keep]
                lines[side] = coef                                  # (offset at centre, slope)
            Wm = W + lines["R"][0] + lines["L"][0]
            Lm = L + lines["T"][0] + lines["B"][0]
            # side direction angles (deg) relative to the grid axes; outward offset slope -> tilt
            ang = {sd: np.degrees(np.arctan(lines[sd][1])) for sd in lines}
            # corner angles: e.g. top side tilt vs right side tilt (sign conventions: tilt of each side as a
            # rotation; for a perfect rectangle all four rotations are equal)
            rot = {"T": -ang["T"], "B": ang["B"], "L": ang["L"], "R": -ang["R"]}
            rows.append(dict(r=r, c=c, W=Wm, L=Lm, rot=rot, side=lines,
                             ctr=(cx + (lines["R"][0] - lines["L"][0]) / 2, cy + (lines["B"][0] - lines["T"][0]) / 2),
                             dev90=max(rot.values()) - min(rot.values())))
    return rows


def crop_zoom(rect_bgr, shp, X0, Y0, S, centre_mm, half_mm, path, zoom=4):
    cx, cy = (centre_mm[0] - X0) * S, (centre_mm[1] - Y0) * S
    hp = int(round(half_mm * S))
    ox, oy = int(round(cx)) - hp, int(round(cy)) - hp
    sub = rect_bgr[max(oy, 0):oy + 2 * hp, max(ox, 0):ox + 2 * hp]
    big = cv2.resize(sub, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_NEAREST)
    draw_shapes(big, shp, X0, Y0, S, zoom, max(ox, 0), max(oy, 0))
    # 1 mm ticks along the top edge of the crop for scale
    for k in range(int(2 * half_mm) + 1):
        xx = int(round(k * S * zoom))
        cv2.line(big, (xx, 0), (xx, 10 if k % 5 else 22), (255, 255, 255), 1)
    cv2.putText(big, f"{zoom}x of {S:g} px/mm render; top ticks = 1 mm", (6, big.shape[0] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(path, big)


# ---------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="final")
    ap.add_argument("--ppm", type=float, default=10.0, help="output scale, px per mm (round number)")
    ap.add_argument("--margin", type=float, default=10.0, help="mm around both molds")
    ap.add_argument("--no-ruler", dest="ruler", action="store_false", help="don't widen the crop for the ruler")
    a = ap.parse_args()
    S = a.ppm
    model, d, img, j = load_fit(a.tag)
    shp = shapes(model, d)
    boxes = np.vstack(shp[2][2] + shp[3][2])
    lo, hi = boxes.min(0) - a.margin, boxes.max(0) + a.margin
    idx, ruler_tab, ruler_app, rscale = ruler_apparent(model, d)
    if a.ruler:
        # include the ruler's inch edge (and ticks) if it costs at most ~25 mm of extra width
        rx = ruler_app[:, 0].min() - 8.0
        if lo[0] - rx <= 25:
            lo[0] = min(lo[0], rx)
    X0, Y0 = np.floor(lo[0]), np.floor(lo[1])
    X1, Y1 = np.ceil(hi[0]), np.ceil(hi[1])
    w, h = int(round((X1 - X0) * S)), int(round((Y1 - Y0) * S))
    print(f"frame X {X0:g}..{X1:g} mm, Y {Y0:g}..{Y1:g} mm at {S:g} px/mm -> {w} x {h} px")
    rect, mapx, mapy = rectify(model, d, img, X0, Y0, S, w, h)
    inside = (mapx >= 0) & (mapx <= img.shape[1] - 1) & (mapy >= 0) & (mapy <= img.shape[0] - 1)
    print(f"photo coverage: {100 * inside.mean():.2f}% of output pixels map inside the photo")
    jac = np.hypot(mapx[h // 2, w // 2 + 1] - mapx[h // 2, w // 2], mapy[h // 2, w // 2 + 1] - mapy[h // 2, w // 2])
    print(f"photo px per output px at the centre: {jac:.3f} (photo ~{jac * S:.2f} px/mm there)")

    # ---- verification on the clean rectified image (before anything is drawn on it)
    off = edge_offsets(rect, shp, model, d, X0, Y0, S)
    names = {0: "rect cavities", 1: "leaves", 2: "rect-mold outline (sides + corner arcs)", 3: "leaf-mold outline (no seam side)"}
    print("edge offsets in the rectified image (image edge minus drawn shape, along the outward normal):")
    for k, (o, _) in off.items():
        print(f"  {names[k]:40s} n={len(o):5d}  median {np.median(o):+.3f} mm  median|.| {np.median(np.abs(o)):.3f} mm"
              f"  ({np.median(np.abs(o)) * S:.2f} render px)")
    rows = rect_measure(rect, d, X0, Y0, S)
    Wm = np.array([r_["W"] for r_ in rows]); Lm = np.array([r_["L"] for r_ in rows])
    dev = np.array([r_["dev90"] for r_ in rows])
    print(f"rect cavities measured in the rectified image (straight parts of the rim edge, line fits):")
    print(f"  W {Wm.mean():.3f} +- {Wm.std():.3f} mm (min {Wm.min():.3f}, max {Wm.max():.3f}); model {d['WL'][0]:.3f}")
    print(f"  L {Lm.mean():.3f} +- {Lm.std():.3f} mm (min {Lm.min():.3f}, max {Lm.max():.3f}); model {d['WL'][1]:.3f}")
    print(f"  squareness: spread of the four side rotations per cavity: median {np.median(dev):.3f} deg, max {dev.max():.3f} deg")
    allrot = np.array([list(r_["rot"].values()) for r_ in rows])
    print(f"  mean side rotation vs the grid axes: {allrot.mean():+.3f} deg (std {allrot.std():.3f})")
    # lattice of the measured cavity centres: a residual perspective would make the pitch vary across the image
    rc_ = np.array([(r_["r"], r_["c"]) for r_ in rows], float)
    Cm = np.array([r_["ctr"] for r_ in rows])
    A = np.column_stack([np.ones(30), rc_[:, 1], rc_[:, 0]])
    coef, *_ = np.linalg.lstsq(A, Cm, rcond=None)
    colv, rowv = coef[1], coef[2]
    lres = Cm - A @ coef
    A2 = np.column_stack([A, rc_[:, 1] ** 2, rc_[:, 0] * rc_[:, 1]])
    q2, *_ = np.linalg.lstsq(A2, Cm, rcond=None)
    print(f"  centre lattice: column pitch {np.linalg.norm(colv):.3f} mm (model {d['rgrid'][1]:.3f}), row pitch "
          f"{np.linalg.norm(rowv):.3f} mm (model {d['rgrid'][3]:.3f}), angle between them "
          f"{np.degrees(np.arccos(colv @ rowv / np.linalg.norm(colv) / np.linalg.norm(rowv))):.3f} deg, "
          f"residual rms {np.sqrt((lres ** 2).sum(1).mean()):.3f} mm; quadratic (pitch-drift) terms "
          f"max |{np.abs(q2[3:]).max():.3f}| mm per col^2 / row*col")
    print("  per-cavity W (mm), rows 0-2:"); [print("   ", " ".join(f"{v:6.2f}" for v in Wm[r * 10:(r + 1) * 10])) for r in range(3)]
    print("  per-cavity L (mm), rows 0-2:"); [print("   ", " ".join(f"{v:6.2f}" for v in Lm[r * 10:(r + 1) * 10])) for r in range(3)]
    # every modelled cavity sits on an image edge (counts: 30 rect + 15 leaves, all matched)
    for kind, nr, nc in ((0, 3, 10), (1, 3, 5)):
        o, it = off[kind]
        per = [np.median(np.abs(o[(it[:, 1] == r) & (it[:, 2] == c)])) for r in range(nr) for c in range(nc)]
        print(f"  {names[kind]}: {nr * nc} modelled, per-cavity median |edge offset| {min(per):.3f}..{max(per):.3f} mm")
    for r_ in rows:
        if r_["c"] in (0, 9) or (r_["r"] == 1 and r_["c"] in (3, 5)):
            print(f"    r{r_['r']}c{r_['c']}: W {r_['W']:.3f}  L {r_['L']:.3f}  side rot T/R/B/L "
                  + "/".join(f"{r_['rot'][s]:+.2f}" for s in "TRBL"))

    # ---- annotate
    out = rect.copy()
    draw_grid(out, X0, Y0, S, w, h)
    draw_shapes(out, shp, X0, Y0, S)
    inside_r = (ruler_app[:, 0] > X0) & (ruler_app[:, 1] > Y0) & (ruler_app[:, 1] < Y1)
    for k, P in zip(idx[inside_r], ruler_app[inside_r]):
        q = to_px(P[None], X0, Y0, S)[0]
        cv2.circle(out, tuple(q), 4 << SH, MAGENTA, 1, cv2.LINE_AA, shift=SH)
        cv2.putText(out, f'{k // 8}"', (int(q[0] / (1 << SH)) - 34, int(q[1] / (1 << SH)) + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, MAGENTA, 1, cv2.LINE_AA)
    # scale bar inside the image too (top margin, over the table, white on dark)
    bx, by = 20, 55
    cv2.rectangle(out, (bx - 6, by - 26), (bx + int(50 * S) + 6, by + 14), (0, 0, 0), -1)
    cv2.rectangle(out, (bx, by), (bx + int(50 * S), by + 6), (255, 255, 255), -1)
    cv2.putText(out, f"50 mm   {S:g} px/mm", (bx, by - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    final = np.vstack([out, legend_strip(w, S, rscale, (X0, X1, Y0, Y1))])
    path = os.path.join(fc.OUT, f"{a.tag}_topdown.png")
    cv2.imwrite(path, final)
    meta = dict(tag=a.tag, px_per_mm=S, X0_mm=X0, Y0_mm=Y0, X1_mm=X1, Y1_mm=Y1, width_px=w, height_px=h,
                legend_strip_px=final.shape[0] - h,
                pixel_convention="pixel (i, j) centre at X = X0 + (j + 0.5)/S, Y = Y0 + (i + 0.5)/S; legend strip below row h",
                ruler_apparent_scale=rscale)
    json.dump(meta, open(os.path.join(fc.OUT, f"{a.tag}_topdown.json"), "w"), indent=1)
    print(f"wrote {path}  ({final.shape[1]} x {final.shape[0]} px incl. legend; image {w} x {h} px)")
    print(f"ruler: apparent scale in this Z=0 view x{rscale:.4f} (1 inch -> {25.4 * rscale:.2f} mm); "
          f"apparent inch-edge X {ruler_app[:, 0].min():.1f}..{ruler_app[:, 0].max():.1f} mm (true X on the table "
          f"{ruler_tab[:, 0].min():.1f}..{ruler_tab[:, 0].max():.1f})")

    # ---- 4x crops
    zd = os.path.join(fc.OUT, "zoom"); os.makedirs(zd, exist_ok=True)
    cx, cy, Wb, Lb, Rb = d["rbox"]
    x0, dx, y0, dy = d["rgrid"]
    lp = d["lpose"]
    th = np.linspace(-np.pi, np.pi, 2000, endpoint=False)
    lx, ly, _, _ = fc.leaf_shape(d["lc"], th)
    spots = {
        "rectmold_TR": ((cx + Wb / 2 - 3, cy - Lb / 2 + 3), 9),
        "rectmold_BL": ((cx - Wb / 2 + 3, cy + Lb / 2 - 3), 9),
        "rect_r0c9": ((x0 + 9 * dx, y0), 20),                       # the whole cavity
        "rect_r0c9_TR": ((x0 + 9 * dx + d["WL"][0] / 2 - 1, y0 - d["WL"][1] / 2 + 1), 5),
        "leaf_r0c0": ((lp[0], lp[2]), 27),
        "leaf_r0c0_tip": ((lp[0] + lx[np.argmax(np.hypot(lx, ly))], lp[2] + ly[np.argmax(np.hypot(lx, ly))]), 6),
    }
    for name, (c_mm, half) in spots.items():
        crop_zoom(rect, shp, X0, Y0, S, c_mm, half, os.path.join(zd, f"topdown_{name}.png"))
    print(f"wrote {len(spots)} crops to {zd} (topdown_*.png)")


if __name__ == "__main__":
    main()
