"""
v3 calibration: pinhole camera + metric scale from the steel ruler, all fitted in the ORIGINAL photo.

World frame (mm): X right along the molds, Y "down" the photo, Z INTO the table (right-handed).
    Z = 0      mold top plane (cavity openings)
    Z = +23.8  ruler's top surface (table at 24.5, ruler ~0.7 mm thick)
Camera: x_c = R X + t,  u = f x_c/z_c + c  (principal point fixed at the image centre, square pixels),
        optional radial k1 on normalised coords.

Observations, all residuals in photo pixels:
    * cavity opening edges: projected model contour -> 1-D search along the IMAGE normal within an
      image-space buffer for the outward dark->bright peak (point-to-line residuals)
    * ruler: left edge points (point-to-line) and 1/8" tick positions (along-line), tick spacing 3.175 mm.
Unknowns: f, R, t, [k1], ruler line (x, angle, tick origin), rect grid (x0, dx, y0, dy) + corner radius rc
          [+ W, L if --free-size], leaf mold pose (x0, dx, y0, dy, rotation) + leaf Fourier shape (no k=1),
          mold outlines: rect mold centre, W, L, corner R (from its sides + four corner arcs; straight top = seam
          and straight bottom = tape are not used); leaf mold centre, W, corner R (L fixed at 135: seam hidden).

Each edge point is tagged with the width w (mm) of cavity wall the camera can see below it:
    w = depth * (tan(draft) - n . (C - P)_xy / h_cam)
(w > 0: wall face visible, so a floor / wall-foot edge may compete with the rim; w < 0: rim occludes).

Run: python chocolate-molds/fit_camera.py [--K 16] [--fixed-size] [--no-k1] [--max-w 99]
"""
import argparse
import importlib.util
import json
import os

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PHOTO = os.path.join(HERE, "photo_2026-12-11_21-30-05.jpg")

_spec = importlib.util.spec_from_file_location("gemini", os.path.join(HERE, "gemini-neon-high-part3.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

RECT_W, RECT_L, RECT_D = G.RECT_TOP_W_MM, G.RECT_TOP_L_MM, G.RECT_DEPTH_MM
LEAF_D = G.LEAF_DEPTH_MM
TAN_DRAFT = G.TAN_DRAFT
Z_RULER = 24.5 - 0.7
TICK_MM = 25.4 / 8


# ============================================================================ shapes
def rrect_points(s, W, L, rc):
    """Rounded rectangle centred at 0; s in [0,1) runs clockwise (image coords) from the top-edge middle.
    Returns x, y and the outward unit normal nx, ny."""
    rc = float(np.clip(rc, 1e-4, min(W, L) / 2 - 1e-4))
    a, b = W / 2 - rc, L / 2 - rc
    arc = 0.5 * np.pi * rc
    segs = [a, arc, 2 * b, arc, 2 * a, arc, 2 * b, arc, a]
    edges = np.cumsum([0] + segs)
    t = (np.asarray(s, float) % 1.0) * edges[-1]
    x, y, nx, ny = (np.empty_like(t) for _ in range(4))
    corners = [((a, -b), -np.pi / 2), ((a, b), 0.0), ((-a, b), np.pi / 2), ((-a, -b), np.pi)]
    seg = np.clip(np.searchsorted(edges, t, side="right") - 1, 0, 8)
    for i in range(9):
        m = seg == i
        u = t[m] - edges[i]
        if i in (0, 8):
            x[m], y[m], nx[m], ny[m] = (u if i == 0 else -a + u), -L / 2, 0, -1
        elif i == 2: x[m], y[m], nx[m], ny[m] = W / 2, -b + u, 1, 0
        elif i == 4: x[m], y[m], nx[m], ny[m] = a - u, L / 2, 0, 1
        elif i == 6: x[m], y[m], nx[m], ny[m] = -W / 2, b - u, -1, 0
        else:
            (cx, cy), th0 = corners[(i - 1) // 2]
            th = th0 + u / rc
            x[m], y[m], nx[m], ny[m] = cx + rc * np.cos(th), cy + rc * np.sin(th), np.cos(th), np.sin(th)
    return x, y, nx, ny


def fourier_basis(th, K, deriv=False):
    """[1, cos2t, sin2t, ..., cosKt, sinKt]  (k = 1 omitted: it only slides the centre)."""
    cols = [np.zeros_like(th) if deriv else np.ones_like(th)]
    for k in range(2, K + 1):
        if deriv:
            cols += [-k * np.sin(k * th), k * np.cos(k * th)]
        else:
            cols += [np.cos(k * th), np.sin(k * th)]
    return np.column_stack(cols)


def leaf_shape(lc, th):
    """Leaf contour in the leaf-mold frame: points and outward unit normals."""
    K = (len(lc) + 1) // 2
    r = fourier_basis(th, K) @ lc
    dr = fourier_basis(th, K, deriv=True) @ lc
    x, y = r * np.cos(th), r * np.sin(th)
    tx, ty = dr * np.cos(th) - r * np.sin(th), dr * np.sin(th) + r * np.cos(th)   # d/dtheta (ccw in math, cw in image)
    nrm = np.hypot(tx, ty)
    return x, y, ty / nrm, -tx / nrm


def leaf_coeffs_from_gemini(K):
    x, y, *_ = G.eval_leaf_curve(G.LEAF_FOURIER_COEFFS, 4000)
    A = 0.5 * (x * np.roll(y, -1) - np.roll(x, -1) * y)
    cx = ((x + np.roll(x, -1)) * A).sum() / (3 * A.sum())
    cy = ((y + np.roll(y, -1)) * A).sum() / (3 * A.sum())
    th = np.arctan2(y - cy, x - cx)
    c, *_ = np.linalg.lstsq(fourier_basis(th, K), np.hypot(x - cx, y - cy), rcond=None)
    return c, (cx, cy)


def polygon_area_perim(x, y):
    return G.polygon_area_and_perim(x, y)


# ============================================================================ model
class Model:
    def __init__(self, img_shape, K=16, free_size=False, use_k1=False, boxes=True):
        h, w = img_shape[:2]
        self.c = np.array([(w - 1) / 2.0, (h - 1) / 2.0])
        self.K, self.free_size, self.use_k1, self.boxes = K, free_size, use_k1, boxes
        self.layout = [("f", 1), ("rvec", 3), ("tvec", 3), ("k1", 1),
                       ("ruler", 3),                                    # x at Y=0, angle, tick origin (mm)
                       ("rgrid", 4), ("rc", 1), ("WL", 2),
                       ("lpose", 5), ("lc", 2 * K - 1),
                       # outer mold outlines (rounded rectangles on the top plane): centre x, y, W, L, corner R.
                       # rbox in world coords; lbox in the leaf-mold frame (origin = first leaf centre, rotated)
                       ("rbox", 5), ("lbox", 5)]
        self.slices, i = {}, 0
        for name, n in self.layout:
            self.slices[name] = slice(i, i + n); i += n
        self.n = i

    def unpack(self, p):
        d = {k: p[s] for k, s in self.slices.items()}
        d["f"] = float(d["f"][0]); d["k1"] = float(d["k1"][0]) if self.use_k1 else 0.0
        d["rc"] = float(d["rc"][0])
        d["R"] = cv2.Rodrigues(d["rvec"].reshape(3, 1))[0]
        if not self.free_size:
            d["WL"] = np.array([RECT_W, RECT_L])
        return d

    def fixed_mask(self):
        m = np.zeros(self.n, bool)
        if not self.use_k1: m[self.slices["k1"]] = True
        if not self.free_size: m[self.slices["WL"]] = True
        if not self.boxes:
            m[self.slices["rbox"]] = True; m[self.slices["lbox"]] = True
        # leaf mold: its seam (bottom) side is not observed, so its length (along Y) and centre Y trade off:
        # fix L = 135. The rect mold's length is FREE: its four visible corner arcs pin both ends.
        m[self.slices["lbox"].start + 3] = True
        # gauge: the world origin is the rectangle grid's first centre (Gemini's value), axes along the grid
        m[self.slices["rgrid"].start + 0] = True
        m[self.slices["rgrid"].start + 2] = True
        return m

    def project(self, d, XYZ):
        Xc = XYZ @ d["R"].T + d["tvec"]
        xn = Xc[:, :2] / Xc[:, 2:3]
        if d["k1"]:
            xn = xn * (1 + d["k1"] * (xn ** 2).sum(1, keepdims=True))
        return self.c + d["f"] * xn

    def cam_centre(self, d):
        return -d["R"].T @ d["tvec"]

    # ---- cavity contours on the top plane (Z = 0)
    def contour(self, d, items):
        """items: (kind 0 rect / 1 leaf, row, col, s). Returns world XY, outward normal, cavity centre."""
        kind, row, col, s = items.T
        P = np.zeros((len(items), 2)); Nn = np.zeros_like(P); C = np.zeros_like(P)
        m = kind == 0
        if m.any():
            x0, dx, y0, dy = d["rgrid"]
            x, y, nx, ny = rrect_points(s[m], d["WL"][0], d["WL"][1], d["rc"])
            C[m] = np.column_stack([x0 + col[m] * dx, y0 + row[m] * dy])
            P[m] = C[m] + np.column_stack([x, y]); Nn[m] = np.column_stack([nx, ny])
        m = kind == 1
        if m.any():
            x0, dx, y0, dy, phi = d["lpose"]
            cph, sph = np.cos(phi), np.sin(phi)
            Rm = np.array([[cph, -sph], [sph, cph]])
            g = np.column_stack([col[m] * dx, row[m] * dy]) @ Rm.T
            C[m] = np.array([x0, y0]) + g
            x, y, nx, ny = leaf_shape(d["lc"], s[m])
            P[m] = C[m] + np.column_stack([x, y]) @ Rm.T
            Nn[m] = np.column_stack([nx, ny]) @ Rm.T
        m = kind == 2
        if m.any():
            cx, cy, W, L, rb = d["rbox"]
            x, y, nx, ny = rrect_points(s[m], W, L, abs(rb))
            C[m] = [cx, cy]; P[m] = C[m] + np.column_stack([x, y]); Nn[m] = np.column_stack([nx, ny])
        m = kind == 3
        if m.any():
            x0, dx, y0, dy, phi = d["lpose"]
            cph, sph = np.cos(phi), np.sin(phi)
            Rm = np.array([[cph, -sph], [sph, cph]])
            cx, cy, W, L, rb = d["lbox"]
            x, y, nx, ny = rrect_points(s[m], W, L, abs(rb))
            C[m] = np.array([x0, y0]) + np.array([cx, cy]) @ Rm.T
            P[m] = C[m] + np.column_stack([x, y]) @ Rm.T
            Nn[m] = np.column_stack([nx, ny]) @ Rm.T
        return P, Nn, C

    def contour_Z(self, d, items, P):
        """All contours lie on the mold top plane Z = 0. (A separate leaf-mold height is NOT identifiable:
        a smaller leaf mold nearer the camera looks the same, so the fit collapses. Both molds are 24.5 mm.)"""
        return np.zeros((len(P), 1))

    def wall_band(self, d, P, Nn, depth):
        Cc = self.cam_centre(d)
        h = -Cc[2]                                   # camera height above the top plane (Z is into the table)
        return depth * (TAN_DRAFT - ((Cc[:2] - P) * Nn).sum(1) / h)


# ============================================================================ observations
def feature_grads(img_rgb, sigma=1.0, leaf_feature="cool"):
    R, Gc, B = [img_rgb[:, :, i].astype(np.float32) for i in range(3)]
    gray = 0.299 * R + 0.587 * Gc + 0.114 * B
    out = {}
    leaf_f = gray + 0.65 * (B - R) if leaf_feature == "cool" else gray
    for k, f in {0: gray, 1: leaf_f}.items():   # rect: gray; leaf: gray + coolness (Gemini) by default
        fs = gaussian_filter(f, sigma)
        out[k] = (np.gradient(fs, axis=1).astype(np.float32), np.gradient(fs, axis=0).astype(np.float32))
    out[2] = out[3] = out[0]
    return out


def all_items(n_rect=150, n_leaf=180, n_box=1200, boxes=True):
    s = (np.arange(n_rect) + 0.5) / n_rect
    items = [(0, r, c, si) for r in range(3) for c in range(10) for si in s]
    th = np.linspace(-np.pi, np.pi, n_leaf, endpoint=False)
    items += [(1, r, c, t) for r in range(3) for c in range(5) for t in th]
    if boxes:
        sb = (np.arange(n_box) + 0.5) / n_box
        items += [(2, 0, 0, si) for si in sb] + [(3, 0, 0, si) for si in sb]
    return np.array(items, float)


RBOX_ARC_NX = 0.3   # rect-mold outline: keep corner-arc points whose outward normal has |nx| >= this


def box_side_ok(items, Nn):
    """Which mold-outline points to search for an edge.
    Rect mold: drop its straight top side (the seam with the leaf mold: no clean edge) AND its straight bottom
    side (the tape measure lies along it: the detector locked onto bands inside the flange, 4-13 px short of the
    silhouette). Its four rounded CORNERS are kept: all four stand clear against the table / ruler, and the two
    top ones are what fixes the mold's length (before, L was fixed at 135 and the top sat ~12 px too high).
    Leaf mold: drop its bottom (seam) side, as before."""
    ok = np.ones(len(items), bool)
    straight_tb = (np.abs(Nn[:, 1]) > 0.3) & (np.abs(Nn[:, 0]) < RBOX_ARC_NX)
    ok &= ~((items[:, 0] == 2) & straight_tb)
    ok &= ~((items[:, 0] == 3) & (Nn[:, 1] > 0.3))
    return ok


def detect(model, d, items, grads, buf_px, step=0.25, min_peak=2.0):
    P, Nn, _ = model.contour(d, items)
    Z0 = model.contour_Z(d, items, P)
    p0 = model.project(d, np.hstack([P, Z0]))
    p1 = model.project(d, np.hstack([P + 0.05 * Nn, Z0]))
    n_img = p1 - p0
    n_img /= np.linalg.norm(n_img, axis=1, keepdims=True)
    ns = np.arange(-buf_px, buf_px + 1e-9, step)
    keep, Q, NI = [], [], []
    side_ok = box_side_ok(items, Nn)
    for kind in (0, 1, 2, 3):
        m = np.where((items[:, 0] == kind) & side_ok)[0]
        if not len(m):
            continue
        gx, gy = grads[kind]
        bscale = 1.6 if kind >= 2 else 1.0           # mold borders start further off -> wider search
        nsk = ns * bscale
        u = (p0[m, :1] + n_img[m, :1] * nsk).astype(np.float32)
        v = (p0[m, 1:] + n_img[m, 1:] * nsk).astype(np.float32)
        prof = cv2.remap(gx, u, v, cv2.INTER_LINEAR) * n_img[m, :1] + cv2.remap(gy, u, v, cv2.INTER_LINEAR) * n_img[m, 1:]
        if kind >= 2:
            prof = -prof                              # bright mold -> darker table going outward
            # take the OUTERMOST strong peak (the silhouette), not the strongest: the leaf mold has an
            # inner lip on its top face that is often the stronger edge
            strong = prof > 0.5 * prof.max(1, keepdims=True)
            locmax = np.zeros_like(strong)
            locmax[:, 1:-1] = (prof[:, 1:-1] >= prof[:, :-2]) & (prof[:, 1:-1] >= prof[:, 2:])
            cand = strong & locmax
            j_out = len(ns) - 1 - np.argmax(cand[:, ::-1], axis=1)
            j = np.where(cand.any(1), j_out, prof.argmax(1))
        else:
            j = prof.argmax(1)
        jj = np.clip(j, 1, len(ns) - 2); ar = np.arange(len(m))
        a, b, c = prof[ar, jj - 1], prof[ar, jj], prof[ar, jj + 1]
        den = a - 2 * b + c
        sub = np.where(np.abs(den) > 1e-6, np.clip(0.5 * (a - c) / np.where(den == 0, 1, den), -0.5, 0.5), 0.0)
        off = (ns[0] + (jj + sub) * step) * bscale
        ok = (j > 0) & (j < len(ns) - 1) & (b > min_peak) & (np.abs(off) < (buf_px - 0.5) * bscale)
        keep.append(m[ok]); Q.append(p0[m[ok]] + n_img[m[ok]] * off[ok, None]); NI.append(n_img[m[ok]])
    k = np.concatenate(keep); o = np.argsort(k)
    return items[k][o], np.concatenate(Q)[o], np.concatenate(NI)[o]


def load_ruler():
    z = np.load(os.path.join(OUT, "ruler_ticks.npz"))
    q = z["quarter_index"]            # (really 1/8" index; see ruler_ticks.py)
    good = q <= 83                    # ticks past the tape measure are ambiguous to number
    tick_px, tick_idx = z["pts"][good], q[good].astype(float)
    c, dv = z["edge_c"], z["edge_dir"]
    edge_px = c[None] + np.linspace(-560, 600, 40)[:, None] * dv[None]   # samples of the fitted edge line
    return tick_px, tick_idx, edge_px, dv


# ============================================================================ initialisation
def init_params(model, img_shape, f0=1700.0):
    p = np.zeros(model.n)
    H = G.homography_4pt(G.WORLD_BOX_MM, 2 * G.TOP_QUAD_PX + 0.5)
    Kinv = np.linalg.inv(np.array([[f0, 0, model.c[0]], [0, f0, model.c[1]], [0, 0, 1]]))
    A = Kinv @ H
    lam = 1 / np.linalg.norm(A[:, 0])
    if (lam * A[:, 2])[2] < 0:
        lam = -lam
    r1, r2, t = lam * A[:, 0], lam * A[:, 1], lam * A[:, 2]
    U, _, Vt = np.linalg.svd(np.column_stack([r1, r2, np.cross(r1, r2)]))
    R = U @ Vt
    p[model.slices["f"]] = f0
    p[model.slices["rvec"]] = cv2.Rodrigues(R)[0].ravel()
    p[model.slices["tvec"]] = t
    p[model.slices["rgrid"]] = [G.RECT_GRID["x0"], G.RECT_GRID["dx"], G.RECT_GRID["y0"], G.RECT_GRID["dy"]]
    p[model.slices["rc"]] = 1.5
    p[model.slices["WL"]] = [RECT_W, RECT_L]
    lc, (lcx, lcy) = leaf_coeffs_from_gemini(model.K)
    p[model.slices["lpose"]] = [G.LEAF_GRID["x0"] + lcx, G.LEAF_GRID["dx"], G.LEAF_GRID["y0"] + lcy, G.LEAF_GRID["dy"], 0.0]
    p[model.slices["lc"]] = lc
    p[model.slices["ruler"]] = [-8.0, 0.0, 0.0]
    p[model.slices["rbox"]] = [137.0, 202.5, 274.0, 135.0, 3.0]
    lx0, ly0 = p[model.slices["lpose"]][[0, 2]]
    p[model.slices["lbox"]] = [137.0 - lx0, 67.5 - ly0, 274.0, 135.0, 3.0]
    return p


def init_ruler(model, p, tick_px, tick_idx, edge_px):
    """Back-project ruler observations onto the table plane with the initial camera to seed the ruler line."""
    d = model.unpack(p)
    def backproject(px):
        xn = (px - model.c) / d["f"]
        rays = np.column_stack([xn, np.ones(len(px))]) @ d["R"]      # world directions
        Cc = model.cam_centre(d)
        s = (Z_RULER - Cc[2]) / rays[:, 2]
        return Cc[None, :2] + s[:, None] * rays[:, :2]
    E = backproject(edge_px)
    A = np.polyfit(E[:, 1], E[:, 0], 1)                               # X = a*Y + b
    ang = np.arctan(A[0])
    T = backproject(tick_px)
    u = np.array([np.sin(ang), np.cos(ang)])
    along = (T - np.array([A[1], 0.0])) @ u
    origin = np.median(along - tick_idx * TICK_MM)
    p[model.slices["ruler"]] = [A[1], ang, origin]
    return p


# ============================================================================ fit
def residuals_factory(model, fixed, p_full0, obs, weights):
    items, Q, NI, tick_px, tick_idx, edge_px, tick_dir_img = obs
    K = model.K

    def ruler_world(d, along):
        x0, ang, org = d["ruler"]
        u = np.array([np.sin(ang), np.cos(ang)])
        XY = np.array([x0, 0.0]) + along[:, None] * u
        return np.column_stack([XY, np.full(len(along), Z_RULER)])

    def res(pf):
        p = p_full0.copy(); p[~fixed] = pf
        d = model.unpack(p)
        P, _, _ = model.contour(d, items)
        pr = model.project(d, np.hstack([P, model.contour_Z(d, items, P)]))
        r_edge = ((Q - pr) * NI).sum(1)
        # ruler ticks: along-line residual only
        pt = model.project(d, ruler_world(d, d["ruler"][2] + tick_idx * TICK_MM))
        r_tick = ((tick_px - pt) @ tick_dir_img) * weights["tick"]
        # ruler edge: distance of observed edge samples to the projected edge line
        a = model.project(d, ruler_world(d, np.array([-50.0])))[0]
        b = model.project(d, ruler_world(d, np.array([350.0])))[0]
        nvec = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
        r_redge = ((edge_px - a) @ nvec) * weights["redge"]
        lc = d["lc"]
        r_reg = np.concatenate([weights["reg"] * k ** 2 * lc[2 * k - 3:2 * k - 1] for k in range(2, K + 1)])
        return np.concatenate([r_edge, r_tick, r_redge, r_reg])
    return res


def run(K=16, free_size=True, use_k1=True, max_w=99.0, buffers=(10, 7, 5, 4, 4),
        reg=0.002, verbose=True, holdout=None, boxes=True, tick_w=1.0, leaf_feature="cool"):
    img = cv2.cvtColor(cv2.imread(PHOTO), cv2.COLOR_BGR2RGB)
    model = Model(img.shape, K, free_size, use_k1, boxes)
    p = init_params(model, img.shape)
    tick_px, tick_idx, edge_px, tick_dir = load_ruler()
    p = init_ruler(model, p, tick_px, tick_idx, edge_px)
    grads = feature_grads(img, leaf_feature=leaf_feature)
    items0 = all_items(boxes=boxes)
    fixed = model.fixed_mask()
    weights = {"tick": tick_w, "redge": 0.5, "reg": reg}
    for it, buf in enumerate(buffers):
        d = model.unpack(p)
        items, Q, NI = detect(model, d, items0, grads, buf)
        P, Nn, _ = model.contour(d, items)
        depth = np.where(items[:, 0] == 0, RECT_D, LEAF_D)
        w = model.wall_band(d, P, Nn, depth)
        use = w <= max_w
        if holdout is not None:
            use &= ~holdout(items)
        obs = (items[use], Q[use], NI[use], tick_px, tick_idx, edge_px, tick_dir)
        res = residuals_factory(model, fixed, p, obs, weights)
        sol = least_squares(res, p[~fixed], loss="cauchy", f_scale=0.5, x_scale="jac")
        p[~fixed] = sol.x
        if verbose:
            r = res(sol.x)
            ne = use.sum(); nt = len(tick_px)
            print(f"pass {it}: buf {buf:>4}px  edges used {ne}  median|r| edges {np.median(np.abs(r[:ne])):.3f}px  "
                  f"ticks rms {np.sqrt(np.mean(r[ne:ne+nt]**2)):.3f}px  f {model.unpack(p)['f']:.1f}")
    d = model.unpack(p)
    # final residuals for ALL detections (incl. excluded / held-out) for diagnostics
    items, Q, NI = detect(model, d, items0, grads, buffers[-1])
    P, Nn, _ = model.contour(d, items)
    pr = model.project(d, np.hstack([P, model.contour_Z(d, items, P)]))
    r_all = ((Q - pr) * NI).sum(1)
    w_all = model.wall_band(d, P, Nn, np.where(items[:, 0] == 0, RECT_D, LEAF_D))
    w_all[items[:, 0] >= 2] = np.nan
    return dict(model=model, p=p, d=d, img=img, items=items, Q=Q, res=r_all, w=w_all, nrm=Nn,
                ticks=(tick_px, tick_idx, edge_px, tick_dir))


# ============================================================================ reporting
def px_per_mm(model, d, XY):
    Z = np.zeros((len(XY), 1))
    a = model.project(d, np.hstack([XY, Z])); b = model.project(d, np.hstack([XY + [0.5, 0], Z]))
    return 2 * np.linalg.norm(b - a, axis=1)


def summary(f):
    model, d, items, res, w = f["model"], f["d"], f["items"], f["res"], f["w"]
    Cc = model.cam_centre(d)
    th = np.linspace(-np.pi, np.pi, 4000, endpoint=False)
    x, y, *_ = leaf_shape(d["lc"], th)
    A, P = polygon_area_perim(x, y)
    out = dict(f=d["f"], k1=d["k1"], cam_centre_mm=Cc.round(1).tolist(), rc=d["rc"], W=float(d["WL"][0]),
               L=float(d["WL"][1]), rgrid=np.round(d["rgrid"], 3).tolist(), lpose=np.round(d["lpose"], 4).tolist(),
               leaf_area=A, leaf_perim=P, leaf_bbox=[float(np.ptp(x)), float(np.ptp(y))],
               leaf_fourier_K=model.K, leaf_fourier_coeffs=d["lc"].tolist(),
               note="leaf r(theta) = c0 + sum_{k=2..K} c_cos,k cos(k theta) + c_sin,k sin(k theta); theta=0 is +X, +Y is down")
    print(f"f = {d['f']:.1f} px (S24 Ultra 1x main cam ~1700)  k1 = {d['k1']:.4f}")
    print(f"camera centre (mm, Z into table) = {Cc.round(1)}  -> {-Cc[2]:.0f} mm above the mold tops")
    print(f"rect: rc {d['rc']:.3f} mm  W x L {d['WL'][0]:.3f} x {d['WL'][1]:.3f}  grid {np.round(d['rgrid'], 3)}")
    print(f"leaf pose x0,dx,y0,dy,rot {np.round(d['lpose'][:4], 3)} {np.degrees(d['lpose'][4]):.3f} deg")
    print(f"leaf area {A:.1f} mm2  perimeter {P:.1f} mm  bbox {np.ptp(x):.2f} x {np.ptp(y):.2f} mm")
    if model.boxes:
        for key, name, kind in (("rbox", "rect mold", 2), ("lbox", "leaf mold", 3)):
            cx, cy, W, L, rb = d[key]
            m = items[:, 0] == kind
            nx, ny = f["nrm"][:, 0], f["nrm"][:, 1]
            arc = (np.abs(nx) <= 0.7) & (np.abs(ny) <= 0.7)
            sides = {"T": ny < -0.7, "B": ny > 0.7, "L": nx < -0.7, "R": nx > 0.7,
                     "TLarc": arc & (nx < 0) & (ny < 0), "TRarc": arc & (nx > 0) & (ny < 0),
                     "BRarc": arc & (nx > 0) & (ny > 0), "BLarc": arc & (nx < 0) & (ny > 0)}
            per = "  ".join(f"{k}:{np.median(res[m & v]):+.2f}px(n={int((m & v).sum())})" for k, v in sides.items() if (m & v).sum() > 10)
            print(f"{name} outline: {W:.2f} x {L:.2f} mm{' (L fixed)' if key == 'lbox' else ''}, corner R {abs(rb):.2f} mm, "
                  f"centre ({cx:.2f}, {cy:.2f})  median|res| {np.median(np.abs(res[m])):.2f}px  per side {per}")
            v = np.round(d[key], 3); v[4] = abs(v[4])      # corner R enters the model as abs(); store it positive
            out[key] = v.tolist()
    for kind, name in ((0, "rect"), (1, "leaf")):
        m = items[:, 0] == kind
        for lo, hi in ((-99, 0), (0, 0.5), (0.5, 1.0), (1.0, 99)):
            mm = m & (w > lo) & (w <= hi)
            if mm.sum() > 20:
                print(f"  {name} wall band w in ({lo:>3},{hi:>3}] mm: n={mm.sum():4d}  median signed res "
                      f"{np.median(res[mm]):+.2f}px  median|res| {np.median(np.abs(res[mm])):.2f}px")
    return out


def residual_map(f):
    items, res = f["items"], f["res"]
    s = items[:, 3]
    side = np.select([s < 0.125, s < 0.375, s < 0.625, s < 0.875], ["T", "R", "B", "L"], "T")
    print("per-rectangle median signed residual (px) T/R/B/L (+ = edge found outside the model):")
    for r_ in range(3):
        cells = []
        for c_ in range(10):
            v = []
            for sd in "TRBL":
                m = (items[:, 0] == 0) & (items[:, 1] == r_) & (items[:, 2] == c_) & (side == sd)
                v.append(f"{np.median(res[m]):+.1f}" if m.sum() > 5 else " nan")
            cells.append("/".join(v))
        print("  " + "  ".join(cells))


def draw(f, path, crop=None, scale=1, show_dets=True):
    model, d = f["model"], f["d"]
    im = cv2.cvtColor(f["img"], cv2.COLOR_RGB2BGR)
    x0, y0 = 0, 0
    if crop is not None:
        x0, y0, x1, y1 = crop
        im = im[y0:y1, x0:x1]
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST if scale > 2 else cv2.INTER_CUBIC)
    SH = 4
    T = lambda pts: (((pts - [x0, y0] + 0.5) * scale - 0.5) * (1 << SH)).round().astype(np.int32)
    s = np.linspace(0, 1, 600, endpoint=False)
    rx, ry, _, _ = rrect_points(s, d["WL"][0], d["WL"][1], d["rc"])
    for r_ in range(3):
        for c_ in range(10):
            ctr = d["rgrid"][[0, 2]] + [c_ * d["rgrid"][1], r_ * d["rgrid"][3]]
            P = np.column_stack([ctr[0] + rx, ctr[1] + ry, np.zeros_like(rx)])
            cv2.polylines(im, [T(model.project(d, P))], True, (60, 60, 255), 1, cv2.LINE_AA, shift=SH)
    items = np.array([(1, r_, c_, t) for r_ in range(3) for c_ in range(5) for t in np.linspace(-np.pi, np.pi, 600, endpoint=False)])
    P, _, _ = model.contour(d, items)
    pl = model.project(d, np.hstack([P, model.contour_Z(d, items, P)])).reshape(15, 600, 2)
    for poly in pl:
        cv2.polylines(im, [T(poly)], True, (60, 255, 60), 1, cv2.LINE_AA, shift=SH)
    if model.boxes:
        for kind, col in ((2, (255, 255, 0)), (3, (0, 215, 255))):
            it = np.array([(kind, 0, 0, t) for t in np.linspace(0, 1, 3000, endpoint=False)])
            P, _, _ = model.contour(d, it)
            cv2.polylines(im, [T(model.project(d, np.hstack([P, np.zeros((len(P), 1))])))], True, col, 1, cv2.LINE_AA, shift=SH)
    if show_dets:
        for q, w in zip(f["Q"], f["w"]):
            col = (0, 200, 255) if w > 0.5 else (255, 0, 255)
            cv2.circle(im, tuple(T(q[None])[0]), max(1, scale // 2) << SH, col, -1, cv2.LINE_AA, shift=SH)
    tick_px, tick_idx, edge_px, _ = f["ticks"]
    x0r, ang, org = d["ruler"]
    u = np.array([np.sin(ang), np.cos(ang)])
    along = org + tick_idx * TICK_MM
    W = np.column_stack([np.array([x0r, 0.0]) + along[:, None] * u, np.full(len(along), Z_RULER)])
    for q, m in zip(tick_px, model.project(d, W)):
        cv2.circle(im, tuple(T(q[None])[0]), max(2, scale) << SH, (255, 0, 255), 1, cv2.LINE_AA, shift=SH)
        cv2.circle(im, tuple(T(m[None])[0]), max(1, scale // 2) << SH, (0, 255, 255), -1, cv2.LINE_AA, shift=SH)
    cv2.imwrite(path, im)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=16)
    ap.add_argument("--fixed-size", action="store_true", help="force rect openings to the caliper 20.4 x 34.6")
    ap.add_argument("--no-k1", dest="k1", action="store_false", help="no radial distortion term")
    ap.add_argument("--max-w", type=float, default=99.0, help="ignore edges with a visible wall band wider than this (mm)")
    ap.add_argument("--reg", type=float, default=0.002)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    a.free_size = not a.fixed_size
    f = run(K=a.K, free_size=a.free_size, use_k1=a.k1, max_w=a.max_w, reg=a.reg)
    out = summary(f)
    residual_map(f)
    tag = a.tag or f"K{a.K}{'_fixed' if a.fixed_size else ''}{'_k1' if a.k1 else ''}"
    draw(f, os.path.join(OUT, f"cam_{tag}_overview.png"), crop=(250, 500, 1750, 1900), scale=1, show_dets=False)
    np.save(os.path.join(OUT, f"cam_{tag}_p.npy"), f["p"])
    with open(os.path.join(OUT, f"cam_{tag}.json"), "w") as fh:
        json.dump(dict(out, K=a.K, free_size=a.free_size, k1_used=a.k1, max_w=a.max_w), fh, indent=1)
    return f


if __name__ == "__main__":
    main()
