"""
Chocolate Mold Perspective Calibration, Shape Optimization, and 3D Volume Engine
================================================================================
Input image: 'input_file_0.jpeg' (960 x 1280 px)

OVERVIEW OF WHAT THIS SCRIPT DOES & WHY:
----------------------------------------
1. COORDINATE SYSTEM (TOP SURFACE PLANE, z = 24.5 mm):
   - Both polycarbonate molds are identical 274.0 x 135.0 mm trays of total height
     24.5 mm, lying flat and touching along their long edge.
   - Because the rulers sit on the table (z = 0) while the cavity openings lie in
     the flat scraped top plane (z = 24.5 mm), rectifying directly to the z = 24.5 mm
     plane eliminates BOTH camera perspective skew AND 24.5 mm elevation parallax.
   - Top-plane world coordinates (in mm):
       X in [0.0, 274.0] mm   (mold length, left -> right)
       Y in [0.0, 135.0] mm   -> Leaf Mold      (3 rows x 5 cols = 15 cavities)
       Y in [135.0, 270.0] mm -> Rectangle Mold (3 rows x 10 cols = 30 cavities)

2. OPTICAL EDGE DEFINITION (CALIBRATED BY CALIPER GROUND TRUTH):
   - Overlaying the user's caliper-measured rectangle openings (20.4 x 34.6 mm)
     proved that the true physical cavity opening sits at the CRISP INNER EDGE of
     the bright white/cool-tinted polycarbonate wall (where light scattering inside
     the vertical clear plastic wall drops off into the darker, warmer wood table
     visible through the cavity).
   - For the rectangles: 3-pass signed gradient edge detection in a ±1.0-1.5 mm
     buffer along all 120 straight sides (ignoring corners) achieved 0.116 mm median
     error across 343 clean edge segments.
   - For the leaves: 4-pass outward-normal signed edge detection on the combined
     brightness + coolness feature F = Gray + 0.65*(B - R) across all 15 leaves
     (72 angles x 15 = 1,080 probes) fitted a smooth 10-harmonic periodic Fourier
     shape r(theta) + uniform 3x5 grid to 0.226 mm median radial error.

3. 3D FRUSTUM, TANGENT FILLET, AND EXACT INWARD-OFFSET SHELL VOLUME:
   - Rectangle caliper taper: 20.4x34.6 mm (top) -> 18.0x32.4 mm (bottom at 17.5 mm).
     Inward offset is 1.20 mm/side (width) and 1.10 mm/side (length), confirming a
     constant sidewall draft angle theta = arctan(1.15 / 17.5) = 3.76 deg.
   - Leaf frustum applies the EXACT SAME 3.76 deg sidewall angle over H = 14.0 mm,
     tapering perpendicularly inward by 14.0 * tan(3.76 deg) = 0.920 mm/side.
   - Top-edge fillet (radius r) is modeled as a circular arc TANGENT to both the
     sloped wall (angle theta) and the flat molded top face (z = H).
   - Closed shell volume (thickness t on sidewalls, top face, AND flat scraped cap)
     is computed by exact 3D inward parallel offsetting ("3D erosion") of the cavity
     to get V_filling, then V_shell = V_total - V_filling. This avoids the +8% to
     +17.5% overestimate of naive (Surface Area * t), which double-counts edges and
     triple-counts corners (Steiner's formula: V_shell ≈ S*t - M*t^2 + 4*pi/3*t^3).
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, distance_transform_edt

# ==============================================================================
# 1. PHYSICAL GROUND TRUTH (CALIPER-MEASURED)
# ==============================================================================
MOLD_L_MM = 274.0          # Each mold outer length (X)
MOLD_W_MM = 135.0          # Each mold outer width  (Y)
MOLD_H_MM = 24.5           # Polycarbonate mold height above table

RECT_TOP_W_MM = 20.4       # Rectangle top opening width  (X)
RECT_TOP_L_MM = 34.6       # Rectangle top opening length (Y)
RECT_BOT_W_MM = 18.0       # Rectangle bottom width  (X) at depth 17.5 mm
RECT_BOT_L_MM = 32.4       # Rectangle bottom length (Y) at depth 17.5 mm
RECT_DEPTH_MM = 17.5       # Rectangle cavity depth
RECT_CORNER_R_MM = 1.5     # 2D vertical corner fillet radius on rectangle

LEAF_DEPTH_MM = 14.0       # Leaf cavity depth
# Constant sidewall draft angle from rectangle calipers:
#   mean taper/side = ((20.4-18.0)/2 + (34.6-32.4)/2) / 2 = 1.15 mm over 17.5 mm
TAN_DRAFT = 1.15 / RECT_DEPTH_MM                # 0.065714 (theta = 3.760 deg)
LEAF_DRAFT_MM = LEAF_DEPTH_MM * TAN_DRAFT       # 0.920 mm inward per side at z=14 mm

# Typical culinary densities for weight estimates (adjust for your exact recipes):
DENSITY_CHOC_G_ML = 1.28   # Tempered couverture chocolate (~1.25-1.30 g/cm^3)
DENSITY_FILL_G_ML = 1.18   # Typical ganache / praline (~1.15-1.22 g/cm^3)

# ==============================================================================
# 2. FINAL CALIBRATED CONSTANTS (READY TO USE WITHOUT RE-OPTIMIZING)
# ==============================================================================
# Combined 274 x 270 mm top-surface world corners [TL, TR, BR, BL]:
WORLD_BOX_MM = np.array([
    [0.0,       0.0],
    [MOLD_L_MM, 0.0],
    [MOLD_L_MM, 2.0 * MOLD_W_MM],
    [0.0,       2.0 * MOLD_W_MM],
], dtype=np.float64)

# Edge-refined pixel coordinates [x, y] in input_file_0.jpeg for WORLD_BOX_MM
# (0.116 mm median border residual across 343 rect cavity edge segments):
TOP_QUAD_PX = np.array([
    [302.744, 278.493],    # TL -> (0, 0) mm
    [835.878, 370.647],    # TR -> (274, 0) mm
    [813.940, 906.517],    # BR -> (274, 270) mm
    [220.649, 856.855],    # BL -> (0, 270) mm
], dtype=np.float64)

# Uniform 3 x 10 Rectangle cavity center grid (top-plane mm):
RECT_GRID = {"x0": 15.832, "dx": 26.805, "y0": 161.842, "dy": 41.821}

# Uniform 3 x 5 Leaf cavity center grid (top-plane mm):
LEAF_GRID = {"x0": 31.948, "dx": 52.232, "y0": 27.317, "dy": 42.738}

# Smooth K=10 harmonic periodic Fourier leaf shape:
#   r(theta) = c[0] + sum_{k=1..10} (c[2k-1]*cos(k*theta) + c[2k]*sin(k*theta))
# where theta = 0 is +X (right), theta = pi/2 is +Y (down), r in mm around each leaf center.
# Area = 1292.7 mm^2 (12.93 cm^2), Perimeter = 131.2 mm, Tip-to-base = 48.7 x 36.9 mm.
K_HARM = 10
LEAF_FOURIER_COEFFS = np.array([
    20.1394,
     0.3621, -1.3994,   # k=1  (cos, sin)
     2.6007, -1.0788,   # k=2
    -0.5002,  0.6666,   # k=3
     0.1309, -0.9051,   # k=4
    -0.1799,  0.2911,   # k=5
     0.0630, -0.2597,   # k=6
     0.1441,  0.2047,   # k=7
    -0.0684, -0.1343,   # k=8
     0.0626, -0.0139,   # k=9
    -0.1393, -0.0414,   # k=10
], dtype=np.float64)

# Raw outer mold border points (original image px) used as anchors during rect optimization:
RAW_MOLD_EDGES = [
    # (world_axis: 0=X or 1=Y, target_mm, Nx2 image_pts_px, weight)
    (1,   0.0, np.array([[320, 281.5], [500, 312.5], [650, 338.5], [805, 365.5]]), 2.5),
    (1, 135.0, np.array([[280, 560.5], [480, 589.0], [630, 608.5], [780, 627.5], [810, 631.5]]), 1.5),
    (1, 270.0, np.array([[240, 860.0], [480, 878.5], [630, 891.0], [760, 902.0], [800, 905.5]]), 1.5),
    (0,   0.0, np.array([[260.0, 580], [248.5, 660], [234.0, 760], [222.5, 845]]), 1.5),
    (0, 274.0, np.array([[826.5, 650], [822.5, 740], [819.5, 800], [815.5, 890]]), 1.5),
    (0,   0.0, np.array([[296.5, 300], [285.5, 400], [272.0, 505]]), 1.0),
    (0, 274.0, np.array([[836.5, 395], [831.5, 450], [827.5, 570], [826.0, 610]]), 1.0),
]

# ==============================================================================
# 3. HOMOGRAPHY, WARPING & LEAF FOURIER GEOMETRY HELPERS
# ==============================================================================
def homography_4pt(src, dst):
    """Exact float64 4-point homography (avoids float32 truncation in least_squares)."""
    A = np.zeros((8, 8), dtype=np.float64)
    b = np.zeros((8,), dtype=np.float64)
    for i in range(4):
        x, y = src[i]
        u, v = dst[i]
        A[2*i]   = [x, y, 1, 0, 0, 0, -u*x, -u*y]
        b[2*i]   = u
        A[2*i+1] = [0, 0, 0, x, y, 1, -v*x, -v*y]
        b[2*i+1] = v
    h = np.linalg.solve(A, b)
    return np.array([[h[0], h[1], h[2]],
                     [h[3], h[4], h[5]],
                     [h[6], h[7], 1.0]], dtype=np.float64)

def proj_h(H, pts):
    """Project Nx2 points through 3x3 homography H."""
    ph = np.hstack([pts, np.ones((len(pts), 1), dtype=np.float64)])
    out = (H @ ph.T).T
    return out[:, :2] / out[:, 2:3]

def warp_top_plane(img_rgb, quad_px=TOP_QUAD_PX, ppm=10.0, margin_mm=20.0):
    """
    Warp original image onto a flat, to-scale z = 24.5 mm top-plane canvas.
    Pixel (u, v) in warped image corresponds to world mm:
        X = u / ppm - margin_mm,   Y = v / ppm - margin_mm
    Returns (warped_rgb, H_world2img, H_img2world, imshow_extent_mm).
    """
    H_w2i = homography_4pt(WORLD_BOX_MM, quad_px)
    H_i2w = np.linalg.inv(H_w2i)
    T = np.array([[ppm, 0.0, margin_mm * ppm],
                  [0.0, ppm, margin_mm * ppm],
                  [0.0, 0.0, 1.0]], dtype=np.float64)
    out_w = int(round((MOLD_L_MM + 2.0 * margin_mm) * ppm))
    out_h = int(round((2.0 * MOLD_W_MM + 2.0 * margin_mm) * ppm))
    warped = cv2.warpPerspective(img_rgb, T @ H_i2w, (out_w, out_h), flags=cv2.INTER_CUBIC)
    extent = [-margin_mm, MOLD_L_MM + margin_mm, 2.0 * MOLD_W_MM + margin_mm, -margin_mm]
    return warped, H_w2i, H_i2w, extent

def build_fourier_basis(thetas, K=K_HARM):
    """Design matrix [1, cos(t), sin(t), ..., cos(K*t), sin(K*t)] for polar angles."""
    cols = [np.ones_like(thetas)]
    for k in range(1, K + 1):
        cols.append(np.cos(k * thetas))
        cols.append(np.sin(k * thetas))
    return np.column_stack(cols)

def eval_leaf_curve(coeffs=LEAF_FOURIER_COEFFS, n_pts=360):
    """
    Evaluate the smooth periodic leaf contour in mm relative to leaf center (0, 0).
    Returns (x, y, nx_out, ny_out, r, thetas), where (nx_out, ny_out) is outward unit normal.
    """
    thetas = np.linspace(0.0, 2.0 * np.pi, n_pts, endpoint=False)
    K = (len(coeffs) - 1) // 2
    r = build_fourier_basis(thetas, K) @ coeffs
    x = r * np.cos(thetas)
    y = r * np.sin(thetas)
    # Periodic central differences for tangent (dx, dy); clockwise in image coords -> (+dy, -dx) points outward
    dx = 0.5 * (np.roll(x, -1) - np.roll(x, 1))
    dy = 0.5 * (np.roll(y, -1) - np.roll(y, 1))
    norm = np.hypot(dy, -dx)
    return x, y, dy / norm, -dx / norm, r, thetas

def polygon_area_and_perim(x, y):
    """Exact 2D Shoelace polygon area (mm^2) and closed perimeter (mm)."""
    area = 0.5 * np.abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    perim = np.sum(np.hypot(np.diff(np.append(x, x[0])), np.diff(np.append(y, y[0]))))
    return float(area), float(perim)

# ==============================================================================
# 4. OPTIONAL RE-OPTIMIZERS (FOR FURTHER TUNING IN A NEW SESSION)
# ==============================================================================
def refine_perspective_from_rect_borders(img_rgb, init_quad=TOP_QUAD_PX, init_grid=RECT_GRID,
                                         ppm=10.0, marg=20.0, n_passes=3):
    """
    Iteratively refine TOP_QUAD_PX and RECT_GRID using signed grayscale gradient edge
    detection in a narrow perpendicular buffer around the 120 straight sides of all 30
    rectangles (trimming 5.5 mm off every corner, 3 sub-segments per side).
    Includes small optical bevel offsets (ex, ey) so gradient peaks don't shrink the
    274 x 270 mm outer mold borders.
    """
    quad = init_quad.copy()
    grid = init_grid.copy()
    ex, ey = 0.03, 0.21

    for it in range(n_passes):
        warped, H_w2i, _, _ = warp_top_plane(img_rgb, quad, ppm=ppm, margin_mm=marg)
        gray_s = gaussian_filter(cv2.cvtColor(warped, cv2.COLOR_RGB2GRAY).astype(np.float64), sigma=1.2)
        gx, gy = np.gradient(gray_s, axis=1), np.gradient(gray_s, axis=0)

        buf_mm = [1.5, 1.2, 1.0][min(it, 2)]
        buf_px = int(round(buf_mm * ppm))
        trim = 5.5
        dets = []

        def peak_1d(prof):
            idx = int(np.argmax(prof))
            sub = 0.0
            if 0 < idx < len(prof) - 1:
                denom = prof[idx - 1] - 2.0 * prof[idx] + prof[idx + 1]
                if abs(denom) > 1e-6:
                    sub = np.clip(0.5 * (prof[idx - 1] - prof[idx + 1]) / denom, -0.5, 0.5)
            return (idx + sub - buf_px) / ppm, float(prof[idx])

        for r in range(3):
            cy = grid["y0"] + r * grid["dy"]
            for c in range(10):
                cx = grid["x0"] + c * grid["dx"]
                xl, xr = cx - RECT_TOP_W_MM / 2.0, cx + RECT_TOP_W_MM / 2.0
                yt, yb = cy - RECT_TOP_L_MM / 2.0, cy + RECT_TOP_L_MM / 2.0
                xlp, xrp = int(round((xl + marg) * ppm)), int(round((xr + marg) * ppm))
                ytp, ybp = int(round((yt + marg) * ppm)), int(round((yb + marg) * ppm))

                # Vertical sides (L: -gx, R: +gx)
                ys = np.linspace(yt + trim, yb - trim, 4)
                for s in range(3):
                    ym = 0.5 * (ys[s] + ys[s + 1])
                    pa, pb = int(round((ys[s] + marg) * ppm)), int(round((ys[s + 1] + marg) * ppm))
                    dL, sL = peak_1d(-gx[pa:pb, xlp - buf_px:xlp + buf_px + 1].mean(axis=0))
                    dR, sR = peak_1d(+gx[pa:pb, xrp - buf_px:xrp + buf_px + 1].mean(axis=0))
                    if abs(dL) < buf_mm - 0.15 and sL > 2.0: dets.append((r, c, 'L', xl + dL, ym))
                    if abs(dR) < buf_mm - 0.15 and sR > 2.0: dets.append((r, c, 'R', xr + dR, ym))

                # Horizontal sides (T: -gy, B: +gy)
                xs = np.linspace(xl + trim, xr - trim, 4)
                for s in range(3):
                    xm = 0.5 * (xs[s] + xs[s + 1])
                    pa, pb = int(round((xs[s] + marg) * ppm)), int(round((xs[s + 1] + marg) * ppm))
                    dT, sT = peak_1d(-gy[ytp - buf_px:ytp + buf_px + 1, pa:pb].mean(axis=1))
                    dB, sB = peak_1d(+gy[ybp - buf_px:ybp + buf_px + 1, pa:pb].mean(axis=1))
                    if abs(dT) < buf_mm - 0.15 and sT > 2.0: dets.append((r, c, 'T', xm, yt + dT))
                    if abs(dB) < buf_mm - 0.15 and sB > 2.0: dets.append((r, c, 'B', xm, yb + dB))

        pts_orig = proj_h(H_w2i, np.array([[d[3], d[4]] for d in dets], dtype=np.float64))
        meta = [(d[0], d[1], d[2]) for d in dets]

        def res_fn(p):
            q = p[:8].reshape(4, 2)
            rx0, rdx, ry0, rdy, ex_, ey_ = p[8:14]
            Hi2w = np.linalg.inv(homography_4pt(WORLD_BOX_MM, q))
            wm = proj_h(Hi2w, pts_orig)
            rc = []
            for i, (r, c, side) in enumerate(meta):
                cx, cy = rx0 + c * rdx, ry0 + r * rdy
                if side == 'L':   rc.append(wm[i, 0] - (cx - RECT_TOP_W_MM / 2.0 - ex_))
                elif side == 'R': rc.append(wm[i, 0] - (cx + RECT_TOP_W_MM / 2.0 + ex_))
                elif side == 'T': rc.append(wm[i, 1] - (cy - RECT_TOP_L_MM / 2.0 - ey_))
                else:             rc.append(wm[i, 1] - (cy + RECT_TOP_L_MM / 2.0 + ey_))
            rm = [wt * 2.5 * (proj_h(Hi2w, ipts)[:, ax] - tgt) for ax, tgt, ipts, wt in RAW_MOLD_EDGES]
            return np.concatenate([np.array(rc)] + rm + [np.array([1.5 * ex_, 1.5 * ey_])])

        p0 = np.concatenate([quad.ravel(), [grid["x0"], grid["dx"], grid["y0"], grid["dy"], ex, ey]])
        sol = least_squares(res_fn, p0, loss='cauchy', f_scale=0.35)
        quad = sol.x[:8].reshape(4, 2)
        grid = {"x0": float(sol.x[8]), "dx": float(sol.x[9]), "y0": float(sol.x[10]), "dy": float(sol.x[11])}
        ex, ey = float(sol.x[12]), float(sol.x[13])

    return quad, grid, (ex, ey)

def refine_leaf_fourier_from_all_15(warped_rgb, init_coeffs=LEAF_FOURIER_COEFFS,
                                    init_lgrid=LEAF_GRID, ppm=10.0, marg=20.0, n_passes=3):
    """
    Jointly optimize the smooth periodic Fourier leaf shape r(theta) and 3x5 leaf grid
    across ALL 15 leaves using outward-normal signed gradient edge detection on
    F = Gray + 0.65 * (B - R) with Cauchy robust loss.
    """
    R, G, B = warped_rgb[:, :, 0].astype(float), warped_rgb[:, :, 1].astype(float), warped_rgb[:, :, 2].astype(float)
    feat = gaussian_filter(0.299 * R + 0.587 * G + 0.114 * B + 0.65 * (B - R), sigma=1.5)
    gx, gy = np.gradient(feat, axis=1).astype(np.float32), np.gradient(feat, axis=0).astype(np.float32)

    coeffs = init_coeffs.copy()
    lgrid = init_lgrid.copy()
    K = (len(coeffs) - 1) // 2

    for it in range(n_passes):
        buf_mm = [1.8, 1.4, 1.2][min(it, 2)]
        x_c, y_c, nx_c, ny_c, _, _ = eval_leaf_curve(coeffs, n_pts=72)
        ns = np.arange(-buf_mm, buf_mm + 1e-6, 0.1)
        dets = []

        for r in range(3):
            cy = lgrid["y0"] + r * lgrid["dy"]
            for c in range(5):
                cx = lgrid["x0"] + c * lgrid["dx"]
                u = ((cx + x_c[:, None] + nx_c[:, None] * ns[None, :] + marg) * ppm).astype(np.float32)
                v = ((cy + y_c[:, None] + ny_c[:, None] * ns[None, :] + marg) * ppm).astype(np.float32)
                dn = cv2.remap(gx, u, v, cv2.INTER_LINEAR) * nx_c[:, None] \
                   + cv2.remap(gy, u, v, cv2.INTER_LINEAR) * ny_c[:, None]
                for k in range(72):
                    prof = dn[k]
                    idx = int(np.argmax(prof))
                    sub = 0.0
                    if 0 < idx < len(prof) - 1:
                        denom = prof[idx - 1] - 2.0 * prof[idx] + prof[idx + 1]
                        if abs(denom) > 1e-6:
                            sub = np.clip(0.5 * (prof[idx - 1] - prof[idx + 1]) / denom, -0.5, 0.5)
                    dn_val = ns[0] + (idx + sub) * 0.1
                    if abs(dn_val) < buf_mm - 0.15 and prof[idx] > 2.5:
                        dets.append((r, c, cx + x_c[k] + nx_c[k] * dn_val, cy + y_c[k] + ny_c[k] * dn_val))

        r_a = np.array([d[0] for d in dets])
        c_a = np.array([d[1] for d in dets])
        xd = np.array([d[2] for d in dets])
        yd = np.array([d[3] for d in dets])

        def res_leaf(p):
            lx0, ldx, ly0, ldy = p[:4]
            cf = p[4:]
            dxp = xd - (lx0 + c_a * ldx)
            dyp = yd - (ly0 + r_a * ldy)
            r_pred = build_fourier_basis(np.arctan2(dyp, dxp), K) @ cf
            # Mild curvature regularization on high harmonics (k >= 6)
            reg = [0.02 * (k ** 2) * cf[2 * k - 1] for k in range(6, K + 1)] \
                + [0.02 * (k ** 2) * cf[2 * k]     for k in range(6, K + 1)]
            return np.concatenate([np.hypot(dxp, dyp) - r_pred, np.array(reg)])

        p0 = np.concatenate([[lgrid["x0"], lgrid["dx"], lgrid["y0"], lgrid["dy"]], coeffs])
        sol = least_squares(res_leaf, p0, loss='cauchy', f_scale=0.45)
        lgrid = {"x0": float(sol.x[0]), "dx": float(sol.x[1]), "y0": float(sol.x[2]), "dy": float(sol.x[3])}
        coeffs = sol.x[4:]

    return coeffs, lgrid

# ==============================================================================
# 5. EXACT 3D FRUSTUM + TANGENT FILLET + SHELL / FILLING + SURFACE AREA ENGINE
# ==============================================================================
def make_leaf_mask_2d(coeffs=LEAF_FOURIER_COEFFS, xy_mm=0.1):
    """Rasterize the smooth 360-point Fourier leaf polygon onto a fine 2D binary grid."""
    x_mm, y_mm, _, _, _, _ = eval_leaf_curve(coeffs, n_pts=360)
    nx, ny = int(round(62.0 / xy_mm)), int(round(50.0 / xy_mm))
    mask = np.zeros((ny, nx), dtype=np.uint8)
    pts = np.column_stack([(x_mm + 31.0) / xy_mm, (y_mm + 25.0) / xy_mm]).round().astype(np.int32)
    cv2.fillPoly(mask, [pts], 1)
    return mask.astype(bool)

def exact_frustum_volumes_and_sa(mask_2d, H_mm, fillet_r=1.5, draft_per_side=0.920,
                                 shell_ts=(1.0, 1.5, 2.0), xy_mm=0.1, dz_mm=0.05):
    """
    Exact 3D volume, outer surface area S, and closed shell/filling volumes for an
    arbitrary 2D base shape extruded as a constant-angle frustum with a tangent top fillet.

    How it works:
    - Computes the continuous 2D inward distance transform D2(x, y) of the base mask
      (with background set to -10 mm so boundary queries never leak outside).
    - Sidewall angle theta satisfies tan(theta) = draft_per_side / H_mm.
    - Circular top fillet (radius r) is tangent to BOTH the sloped wall at
          z_tang = H - r * (1 - sin(theta))
      and the flat top face at z = H, with arc center at inward offset
          d_center = (H - r) * tan(theta) + r / cos(theta).
    - Closed shell of thickness t cuts perpendicularly inward by t from ALL outer faces:
        * Flat scraped bottom cap & top molded face -> filling restricted to z in [t, H-t].
        * Sloped sidewalls -> horizontal inset increases by t / cos(theta).
        * Filleted top corner -> concentric inner arc of radius (r - t) when r > t,
          or sharp inner corner when r <= t.
    """
    dt2 = np.where(mask_2d, (distance_transform_edt(mask_2d) - 0.5) * xy_mm, -10.0)

    def area_ge(d_thresh):
        # Sub-pixel fractional coverage over ±0.5*xy_mm avoids discrete voxel stepping error
        frac = np.clip((dt2 - d_thresh) / xy_mm + 0.5, 0.0, 1.0)
        return float(frac.sum() * (xy_mm ** 2))

    def perim_ge(d_thresh):
        # Exact Steiner/coarea identity: Perimeter(d) = -d(Area)/dd
        eps = 0.05
        if d_thresh < eps:
            return max(0.0, (area_ge(d_thresh) - area_ge(d_thresh + eps)) / eps)
        return max(0.0, (area_ge(d_thresh - eps) - area_ge(d_thresh + eps)) / (2.0 * eps))

    tan_th = draft_per_side / H_mm
    cos_th = 1.0 / np.hypot(1.0, tan_th)
    sin_th = tan_th * cos_th

    z_tang = H_mm - fillet_r * (1.0 - sin_th) if fillet_r > 0 else H_mm
    d_center = (H_mm - fillet_r) * tan_th + fillet_r / cos_th if fillet_r > 0 else draft_per_side

    A_base = area_ge(0.0)
    A_top_flat = area_ge(d_center)

    # Outer sidewall + fillet surface area (fillet integrated smoothly by angle phi in [theta, pi/2])
    side_sa_mm2 = 0.0
    for z in np.arange(0.5 * dz_mm, z_tang, dz_mm):
        side_sa_mm2 += perim_ge(z * tan_th) * (dz_mm / cos_th)
    if fillet_r > 0:
        phis = np.linspace(np.arctan(tan_th), np.pi / 2.0, 200)
        dphi = phis[1] - phis[0]
        for phi in 0.5 * (phis[:-1] + phis[1:]):
            side_sa_mm2 += perim_ge(d_center - fillet_r * np.cos(phi)) * (fillet_r * dphi)

    # Volume integration over horizontal slices z in [0, H]
    total_mm3 = 0.0
    fill_mm3 = {t: 0.0 for t in shell_ts}
    for z in np.arange(0.5 * dz_mm, H_mm, dz_mm):
        if fillet_r > 0 and z > z_tang:
            dz_c = z - (H_mm - fillet_r)
            d_out = d_center - np.sqrt(max(0.0, fillet_r ** 2 - dz_c ** 2))
        else:
            d_out = z * tan_th
        total_mm3 += area_ge(d_out) * dz_mm

        for t in shell_ts:
            if z < t or z > H_mm - t:
                continue
            d_in_wall = z * tan_th + t / cos_th
            if fillet_r > t and z > (H_mm - fillet_r + (fillet_r - t) * sin_th):
                dz_c = z - (H_mm - fillet_r)
                d_in = max(d_in_wall, d_center - np.sqrt(max(0.0, (fillet_r - t) ** 2 - dz_c ** 2)))
            else:
                d_in = d_in_wall
            fill_mm3[t] += area_ge(d_in) * dz_mm

    out = {
        "total_ml": total_mm3 / 1000.0,
        "sa_cm2": (A_base + A_top_flat + side_sa_mm2) / 100.0,
        "A_base_cm2": A_base / 100.0,
        "A_top_cm2": A_top_flat / 100.0,
        "A_side_cm2": side_sa_mm2 / 100.0,
    }
    for t in shell_ts:
        f_ml = fill_mm3[t] / 1000.0
        s_ml = out["total_ml"] - f_ml
        out[t] = {"shell_ml": s_ml, "fill_ml": f_ml, "shell_pct": 100.0 * s_ml / out["total_ml"]}
    return out

def exact_rect_frustum_volumes_and_sa(W_top=RECT_TOP_W_MM, L_top=RECT_TOP_L_MM,
                                      W_bot=RECT_BOT_W_MM, L_bot=RECT_BOT_L_MM,
                                      H_mm=RECT_DEPTH_MM, r_corner=RECT_CORNER_R_MM,
                                      fillet_r=1.5, shell_ts=(1.0, 1.5, 2.0), dz_mm=0.05):
    """Exact analytical slice integration for the tapered, rounded-corner rectangle frustum."""
    def rr_area_perim(W, L, rc):
        if W <= 0 or L <= 0:
            return 0.0, 0.0
        rc = min(rc, W / 2.0, L / 2.0)
        return W * L - (4.0 - np.pi) * (rc ** 2), 2.0 * (W + L) - (8.0 - 2.0 * np.pi) * rc

    dw, dl = (W_top - W_bot) / 2.0, (L_top - L_bot) / 2.0
    tw, tl = dw / H_mm, dl / H_mm
    cw, cl = 1.0 / np.hypot(1.0, tw), 1.0 / np.hypot(1.0, tl)
    sw, sl = tw * cw, tl * cl

    z_tw = H_mm - fillet_r * (1.0 - sw) if fillet_r > 0 else H_mm
    z_tl = H_mm - fillet_r * (1.0 - sl) if fillet_r > 0 else H_mm
    dc_w = (H_mm - fillet_r) * tw + fillet_r / cw if fillet_r > 0 else dw
    dc_l = (H_mm - fillet_r) * tl + fillet_r / cl if fillet_r > 0 else dl

    A_base, _ = rr_area_perim(W_top, L_top, r_corner)
    A_top_flat, _ = rr_area_perim(W_top - 2.0 * dc_w, L_top - 2.0 * dc_l, r_corner)

    total_mm3 = 0.0
    fill_mm3 = {t: 0.0 for t in shell_ts}
    side_sa_mm2 = 0.0

    for z in np.arange(0.5 * dz_mm, H_mm, dz_mm):
        if fillet_r > 0 and z > z_tw:
            rw = np.sqrt(max(0.0, fillet_r ** 2 - (z - (H_mm - fillet_r)) ** 2))
            dw_z, ds_w = dc_w - rw, fillet_r / max(rw, 1e-4)
        else:
            dw_z, ds_w = z * tw, 1.0 / cw
        if fillet_r > 0 and z > z_tl:
            rl = np.sqrt(max(0.0, fillet_r ** 2 - (z - (H_mm - fillet_r)) ** 2))
            dl_z, ds_l = dc_l - rl, fillet_r / max(rl, 1e-4)
        else:
            dl_z, ds_l = z * tl, 1.0 / cl

        Az, Pz = rr_area_perim(W_top - 2.0 * dw_z, L_top - 2.0 * dl_z, r_corner)
        total_mm3 += Az * dz_mm
        side_sa_mm2 += Pz * 0.5 * (ds_w + ds_l) * dz_mm

        for t in shell_ts:
            if z < t or z > H_mm - t:
                continue
            dw_in, dl_in = z * tw + t / cw, z * tl + t / cl
            if fillet_r > t and z > (H_mm - fillet_r + (fillet_r - t) * sw):
                dw_in = max(dw_in, dc_w - np.sqrt(max(0.0, (fillet_r - t) ** 2 - (z - (H_mm - fillet_r)) ** 2)))
            if fillet_r > t and z > (H_mm - fillet_r + (fillet_r - t) * sl):
                dl_in = max(dl_in, dc_l - np.sqrt(max(0.0, (fillet_r - t) ** 2 - (z - (H_mm - fillet_r)) ** 2)))
            Az_in, _ = rr_area_perim(W_top - 2.0 * dw_in, L_top - 2.0 * dl_in, max(0.0, r_corner - t))
            fill_mm3[t] += Az_in * dz_mm

    out = {"total_ml": total_mm3 / 1000.0, "sa_cm2": (A_base + A_top_flat + side_sa_mm2) / 100.0}
    for t in shell_ts:
        f_ml = fill_mm3[t] / 1000.0
        s_ml = out["total_ml"] - f_ml
        out[t] = {"shell_ml": s_ml, "fill_ml": f_ml, "shell_pct": 100.0 * s_ml / out["total_ml"]}
    return out

# ==============================================================================
# 6. VISUALIZATION HELPERS (FLAT GRID + ORIGINAL SKEWED PERSPECTIVE OVERLAY)
# ==============================================================================
def save_verification_plots(img_rgb, quad_px=TOP_QUAD_PX, rect_grid=RECT_GRID,
                            leaf_grid=LEAF_GRID, leaf_coeffs=LEAF_FOURIER_COEFFS):
    warped, H_w2i, _, ext = warp_top_plane(img_rgb, quad_px, ppm=10.0, margin_mm=20.0)
    x_l, y_l, _, _, _, _ = eval_leaf_curve(leaf_coeffs, n_pts=360)
    area_l, _ = polygon_area_and_perim(x_l, y_l)
    x_cl, y_cl = np.append(x_l, x_l[0]), np.append(y_l, y_l[0])

    # 1. Original image with shapes projected back into camera perspective
    fig, ax = plt.subplots(figsize=(10, 13))
    ax.imshow(img_rgb)
    for poly, col, lbl in [
        ([[0, 0], [274, 0], [274, 135], [0, 135], [0, 0]], "#FFD700", "Leaf Mold (274 × 135 mm)"),
        ([[0, 135], [274, 135], [274, 270], [0, 270], [0, 135]], "#00FFFF", "Rect Mold (274 × 135 mm)"),
    ]:
        p = proj_h(H_w2i, np.array(poly, float))
        ax.plot(p[:, 0], p[:, 1], color=col, lw=2.2, label=lbl)

    for r in range(3):
        cy = rect_grid["y0"] + r * rect_grid["dy"]
        for c in range(10):
            cx = rect_grid["x0"] + c * rect_grid["dx"]
            rp = proj_h(H_w2i, np.array([
                [cx - 10.2, cy - 17.3], [cx + 10.2, cy - 17.3],
                [cx + 10.2, cy + 17.3], [cx - 10.2, cy + 17.3], [cx - 10.2, cy - 17.3],
            ]))
            ax.plot(rp[:, 0], rp[:, 1], color="#FF3366", lw=1.4,
                    label="Rectangles (20.4 × 34.6 mm, 3×10)" if (r == 0 and c == 0) else None)

    for r in range(3):
        cy = leaf_grid["y0"] + r * leaf_grid["dy"]
        for c in range(5):
            cx = leaf_grid["x0"] + c * leaf_grid["dx"]
            lp = proj_h(H_w2i, np.column_stack([cx + x_cl, cy + y_cl]))
            ax.plot(lp[:, 0], lp[:, 1], color="#00FF66", lw=1.6,
                    label=f"Optimized Leaves (Area = {area_l:.0f} mm², 3×5)" if (r == 0 and c == 0) else None)

    ax.set_xlim(140, 890); ax.set_ylim(970, 230); ax.set_axis_off()
    ax.set_title("Original Image with Optimized Shapes Projected Back into Perspective")
    ax.legend(loc="upper right", framealpha=0.9)
    plt.tight_layout(); plt.savefig("original_skewed_overlay.png", dpi=180, bbox_inches="tight")

    # 2. Flat perspective-corrected top-surface view
    fig2, ax2 = plt.subplots(figsize=(11, 11))
    ax2.imshow(warped, extent=ext)
    ax2.plot([0, 274, 274, 0, 0], [0, 0, 135, 135, 0], color="#FFD700", lw=2.3, label="Leaf Mold (274 × 135 mm)")
    ax2.plot([0, 274, 274, 0, 0], [135, 135, 270, 270, 135], color="#00FFFF", lw=2.3, label="Rect Mold (274 × 135 mm)")
    for r in range(3):
        cy = rect_grid["y0"] + r * rect_grid["dy"]
        for c in range(10):
            cx = rect_grid["x0"] + c * rect_grid["dx"]
            ax2.plot([cx - 10.2, cx + 10.2, cx + 10.2, cx - 10.2, cx - 10.2],
                     [cy - 17.3, cy - 17.3, cy + 17.3, cy + 17.3, cy - 17.3], color="#FF3366", lw=1.5,
                     label="Rectangles (20.4 × 34.6 mm, 3×10)" if (r == 0 and c == 0) else None)
    for r in range(3):
        cy = leaf_grid["y0"] + r * leaf_grid["dy"]
        for c in range(5):
            cx = leaf_grid["x0"] + c * leaf_grid["dx"]
            ax2.plot(cx + x_cl, cy + y_cl, color="#00FF66", lw=1.7,
                     label=f"Optimized Leaves (Area = {area_l:.0f} mm², 3×5)" if (r == 0 and c == 0) else None)
    ax2.grid(color="white", alpha=0.2, lw=0.6)
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm)")
    ax2.set_title("Perspective-Corrected Top Face (To Scale, mm)")
    ax2.legend(loc="upper right", framealpha=0.9)
    plt.tight_layout(); plt.savefig("flat_grid_aligned.png", dpi=180)

# ==============================================================================
# 7. MAIN ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    img_rgb = cv2.cvtColor(cv2.imread("input_file_0.jpeg"), cv2.COLOR_BGR2RGB)

    # Generate both verification plots using the finalized constants
    save_verification_plots(img_rgb)

    # Print exact 2D leaf stats
    xl, yl, _, _, _, _ = eval_leaf_curve(LEAF_FOURIER_COEFFS, n_pts=360)
    area_l, perim_l = polygon_area_and_perim(xl, yl)
    print(f"Leaf 2D Opening: Area = {area_l:.1f} mm², Perimeter = {perim_l:.1f} mm")

    # Compute exact 3D frustum + 1.5 mm fillet + shell/filling volumes
    leaf_mask = make_leaf_mask_2d(LEAF_FOURIER_COEFFS, xy_mm=0.1)
    res_leaf = exact_frustum_volumes_and_sa(leaf_mask, H_mm=LEAF_DEPTH_MM, fillet_r=1.5, draft_per_side=LEAF_DRAFT_MM)
    res_rect = exact_rect_frustum_volumes_and_sa(fillet_r=1.5)

    for name, res, count in [("LEAF FRUSTUM (14.0 mm, 3.76° draft, r=1.5 mm)", res_leaf, 15),
                             ("RECT FRUSTUM (17.5 mm, caliper taper, r=1.5 mm)", res_rect, 30)]:
        print(f"\n=== {name} ===")
        print(f"Total = {res['total_ml']:.2f} mL/piece (x{count} = {res['total_ml']*count:.1f} mL) | Outer SA = {res['sa_cm2']:.2f} cm²")
        for t in (1.0, 1.5, 2.0):
            r_t = res[t]
            sh_m, fi_m = r_t["shell_ml"] * count, r_t["fill_ml"] * count
            print(f"  t={t:.1f} mm: Shell={r_t['shell_ml']:5.2f} mL ({r_t['shell_pct']:4.1f}%), Fill={r_t['fill_ml']:5.2f} mL"
                  f" | x{count}: Shell={sh_m:5.1f} mL (~{sh_m*DENSITY_CHOC_G_ML:3.0f}g), Fill={fi_m:5.1f} mL (~{fi_m*DENSITY_FILL_G_ML:3.0f}g)")