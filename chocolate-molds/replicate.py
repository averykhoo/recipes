"""
Replicate / sanity-check the Gemini chocolate-mold analysis (gemini-neon-high-part3.py).

Usage (from anywhere; outputs go to ./out next to this file):
    C:\\Users\\avery\\anaconda3\\envs\\chocolate-molds\\python.exe chocolate-molds\\replicate.py [--refine]

Steps:
  1. Downscale photo_2026-12-11_21-30-05.jpg (1920x2560) to the 960x1280
     'input_file_0.jpeg' that all of Gemini's pixel constants refer to.
  2. Run Gemini's own main pipeline (plots + volume tables).
  3. Independent cross-checks:
       - rectangle: closed-form volume of a linearly tapered box (no fillets),
       - leaf + rectangle: 3D voxel erosion (EDT) shell/fill, a different
         method from Gemini's slice-offset integration.
  4. With --refine: re-run Gemini's perspective and leaf-shape optimizers starting
     from the published constants and report how far they drift (a fixed-point check:
     if the constants really came from these optimizers on this photo, drift is small).
"""
import argparse
import importlib.util
import os
import sys

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PHOTO = os.path.join(HERE, "photo_2026-12-11_21-30-05.jpg")
GEMINI = os.path.join(HERE, "gemini-neon-high-part3.py")


def load_gemini():
    spec = importlib.util.spec_from_file_location("gemini_part3", GEMINI)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_input():
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "input_file_0.jpeg")
    im = cv2.imread(PHOTO)
    assert im is not None, PHOTO
    small = cv2.resize(im, (960, 1280), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, small, [cv2.IMWRITE_JPEG_QUALITY, 95])
    return dst


def rect_closed_form(W1, L1, W2, L2, H):
    """Exact volume of a box whose width/length vary linearly from (W1,L1) to (W2,L2)."""
    return H * (W1 * L1 / 3 + W2 * L2 / 3 + (W1 * L2 + W2 * L1) / 6) / 1000.0  # mL


def voxel_volumes(mask_2d, H, draft, fillet_r, ts, vox):
    """Voxelize the drafted + filleted solid, then erode with a 3D EDT (independent method)."""
    dt2 = (distance_transform_edt(mask_2d) - 0.5) * vox
    tan_th = draft / H
    cos_th = 1 / np.hypot(1, tan_th)
    sin_th = tan_th * cos_th
    z_tang = H - fillet_r * (1 - sin_th)
    d_c = (H - fillet_r) * tan_th + fillet_r / cos_th
    nz = int(round(H / vox))
    pad = 4
    ny, nx = mask_2d.shape
    vol = np.zeros((nz + 2 * pad, ny + 2 * pad, nx + 2 * pad), bool)
    for k in range(nz):
        z = (k + 0.5) * vox
        if z > z_tang:
            d = d_c - np.sqrt(max(0.0, fillet_r ** 2 - (z - (H - fillet_r)) ** 2))
        else:
            d = z * tan_th
        vol[pad + k, pad:pad + ny, pad:pad + nx] = dt2 >= d
    v3 = vox ** 3 / 1000.0
    total = vol.sum() * v3
    dt3 = distance_transform_edt(vol) * vox  # distance to nearest outside voxel centre
    out = {"total_ml": total}
    for t in ts:
        # voxel centre is >= t from the surface; surface sits half a voxel outside
        fill = (dt3 - 0.5 * vox >= t).sum() * v3
        out[t] = {"shell_ml": total - fill, "fill_ml": fill}
    return out


def rect_mask(W, L, rc, vox):
    nx, ny = int(round((W + 4) / vox)), int(round((L + 4) / vox))
    xs = (np.arange(nx) + 0.5) * vox - (W + 4) / 2
    ys = (np.arange(ny) + 0.5) * vox - (L + 4) / 2
    X, Y = np.meshgrid(xs, ys)
    qx = np.maximum(np.abs(X) - (W / 2 - rc), 0)
    qy = np.maximum(np.abs(Y) - (L / 2 - rc), 0)
    inside_core = (np.abs(X) <= W / 2) & (np.abs(Y) <= L / 2)
    return inside_core & (np.hypot(qx, qy) <= rc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refine", action="store_true", help="also run Gemini's optimizers (slow)")
    ap.add_argument("--vox", type=float, default=0.1, help="voxel size (mm) for the cross-check (0.2 is faster but off by ~0.15 mL)")
    args = ap.parse_args()

    import matplotlib
    matplotlib.use("Agg")

    inp = make_input()
    os.chdir(OUT)  # Gemini's script reads/writes relative to cwd
    g = load_gemini()
    img = cv2.cvtColor(cv2.imread(inp), cv2.COLOR_BGR2RGB)
    assert img.shape[:2] == (1280, 960), img.shape

    print("=== 1. Gemini pipeline (published constants) ===")
    g.save_verification_plots(img)
    xl, yl, *_ = g.eval_leaf_curve(g.LEAF_FOURIER_COEFFS, 360)
    A, P = g.polygon_area_and_perim(xl, yl)
    print(f"Leaf opening: area {A:.1f} mm^2, perimeter {P:.1f} mm   (Gemini: 1292.8 / 131.2)")
    leaf_mask = g.make_leaf_mask_2d(g.LEAF_FOURIER_COEFFS, xy_mm=0.1)
    res_leaf = g.exact_frustum_volumes_and_sa(leaf_mask, H_mm=g.LEAF_DEPTH_MM, fillet_r=1.5,
                                              draft_per_side=g.LEAF_DRAFT_MM)
    res_rect = g.exact_rect_frustum_volumes_and_sa(fillet_r=1.5)
    ts = (1.0, 1.5, 2.0)
    for name, r in (("leaf", res_leaf), ("rect", res_rect)):
        print(f"{name}: total {r['total_ml']:.2f} mL, SA {r['sa_cm2']:.2f} cm^2, "
              + ", ".join(f"t={t}: shell {r[t]['shell_ml']:.2f}/fill {r[t]['fill_ml']:.2f}" for t in ts))

    print("\n=== 2. Independent cross-checks ===")
    cf = rect_closed_form(g.RECT_TOP_W_MM, g.RECT_TOP_L_MM, g.RECT_BOT_W_MM, g.RECT_BOT_L_MM, g.RECT_DEPTH_MM)
    print(f"rect closed form, sharp corners & no fillet: {cf:.2f} mL "
          f"(Gemini's model removes ~0.03 mL corner rounding + ~0.05 mL top fillet -> expect ~{cf - 0.08:.2f})")

    vox = args.vox
    # Leaf mask at voxel resolution (same Fourier contour)
    lm = g.make_leaf_mask_2d(g.LEAF_FOURIER_COEFFS, xy_mm=vox)
    vl = voxel_volumes(lm, g.LEAF_DEPTH_MM, g.LEAF_DRAFT_MM, 1.5, ts, vox)
    # Rect: model as uniform draft 1.15 mm/side (Gemini uses 1.20/1.10 separately; tiny difference)
    rm = rect_mask(g.RECT_TOP_W_MM, g.RECT_TOP_L_MM, g.RECT_CORNER_R_MM, vox)
    vr = voxel_volumes(rm, g.RECT_DEPTH_MM, 1.15, 1.5, ts, vox)
    for name, gem, vx in (("leaf", res_leaf, vl), ("rect", res_rect, vr)):
        print(f"{name} voxel ({vox} mm): total {vx['total_ml']:.2f} vs Gemini {gem['total_ml']:.2f} mL")
        for t in ts:
            print(f"   t={t}: shell {vx[t]['shell_ml']:.2f} vs {gem[t]['shell_ml']:.2f}, "
                  f"fill {vx[t]['fill_ml']:.2f} vs {gem[t]['fill_ml']:.2f}")

    if args.refine:
        print("\n=== 3. Re-run Gemini's optimizers from the published constants ===")
        quad, grid, bevel = g.refine_perspective_from_rect_borders(img)
        print("TOP_QUAD_PX drift (px):\n", np.round(quad - g.TOP_QUAD_PX, 3))
        print("RECT_GRID new:", {k: round(v, 3) for k, v in grid.items()}, " old:", g.RECT_GRID,
              " bevel:", np.round(bevel, 3))
        warped, *_ = g.warp_top_plane(img, g.TOP_QUAD_PX)
        coeffs, lgrid = g.refine_leaf_fourier_from_all_15(warped)
        xn, yn, *_ = g.eval_leaf_curve(coeffs, 360)
        An, Pn = g.polygon_area_and_perim(xn, yn)
        print("LEAF_GRID new:", {k: round(v, 3) for k, v in lgrid.items()}, " old:", g.LEAF_GRID)
        print(f"Leaf area after refine: {An:.1f} mm^2 (published {A:.1f}), perimeter {Pn:.1f} (published {P:.1f})")
        print("max |coeff drift|:", np.abs(coeffs - g.LEAF_FOURIER_COEFFS).max().round(4))
        mask_n = g.make_leaf_mask_2d(coeffs, xy_mm=0.1)
        rn = g.exact_frustum_volumes_and_sa(mask_n, H_mm=g.LEAF_DEPTH_MM, fillet_r=1.5,
                                            draft_per_side=g.LEAF_DRAFT_MM)
        print(f"Leaf total with refined shape: {rn['total_ml']:.2f} mL (published {res_leaf['total_ml']:.2f})")

    print(f"\nPlots written to {OUT}")


if __name__ == "__main__":
    sys.exit(main())
