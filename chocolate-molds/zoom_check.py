"""
Close-up visual check of a fit_camera.py fit: 6-8x nearest-neighbour crops with the model drawn on top.
    red = rectangle cavities, green = leaves, cyan = rect mold outline, orange = leaf mold outline,
    magenta dots = edge detections (orange dots: edges with a visible wall band > 0.5 mm),
    ruler: magenta rings = detected ticks, yellow dots = model ticks.
Usage: python chocolate-molds/zoom_check.py <tag>     (tag of a saved fit, e.g. k1_boxes)
"""
import os, sys
import cv2
import numpy as np
import fit_camera as fc

def main(tag, extra_args):
    f = fc.run(**extra_args, verbose=False)
    m, d = f["model"], f["d"]
    def where(X, Y):
        return m.project(d, np.array([[X, Y, 0.0]]))[0]
    rg = d["rgrid"]; lp = d["lpose"]
    spots = {
        "rect_r0c0_top": where(rg[0], rg[2] - 17.3),
        "rect_r0c1_top": where(rg[0] + rg[1], rg[2] - 17.3),
        "rect_r1c0_top": where(rg[0], rg[2] + rg[3] - 17.3),
        "rect_r1c3_left": where(rg[0] + 3 * rg[1] - 10.2, rg[2] + rg[3]),
        "rect_r2c9_corner": where(rg[0] + 9 * rg[1] + 10.2, rg[2] + 2 * rg[3] + 17.3),
        "rectmold_BL": where(*(d["rbox"][:2] + [-d["rbox"][2] / 2, d["rbox"][3] / 2])),
        "rectmold_BR": where(*(d["rbox"][:2] + [d["rbox"][2] / 2, d["rbox"][3] / 2])),
        "rectmold_TL": where(*(d["rbox"][:2] + [-d["rbox"][2] / 2, -d["rbox"][3] / 2])),
        "rectmold_TR": where(*(d["rbox"][:2] + [d["rbox"][2] / 2, -d["rbox"][3] / 2])),
        "rect_r0c9_top": where(rg[0] + 9 * rg[1], rg[2] - 17.3),
        "leafmold_TL": where(lp[0] + d["lbox"][0] - d["lbox"][2] / 2, lp[2] + d["lbox"][1] - d["lbox"][3] / 2),
        "leafmold_TR": where(lp[0] + d["lbox"][0] + d["lbox"][2] / 2, lp[2] + d["lbox"][1] - d["lbox"][3] / 2),
        "leafmold_left_mid": where(lp[0] + d["lbox"][0] - d["lbox"][2] / 2, lp[2] + d["lbox"][1]),
        "seam_mid": where(137.0, 135.0),
        "seam_right": where(270.0, 135.0),
        "leaf_r0c0": where(lp[0], lp[2] - 17.0),
        "leaf_r2c4": where(lp[0] + 4 * lp[1], lp[2] + 2 * lp[3] + 17.0),
        "ruler_top": f["ticks"][0][2],
        "ruler_bottom": f["ticks"][0][-3],
    }
    os.makedirs(os.path.join(fc.OUT, "zoom"), exist_ok=True)
    half, S = 32, 8
    for name, c in spots.items():
        x0, y0 = int(c[0]) - half, int(c[1]) - half
        fc.draw(f, os.path.join(fc.OUT, "zoom", f"{tag}_{name}.png"), crop=(x0, y0, x0 + 2 * half, y0 + 2 * half), scale=S)
    print("wrote", len(spots), "crops to", os.path.join(fc.OUT, "zoom"))

if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "check"
    kw = dict(use_k1=True)
    saved = os.path.join(fc.OUT, f"cam_{tag}.json")
    if os.path.exists(saved):  # reproduce the saved fit's settings (K, size, k1, max_w)
        import json
        j = json.load(open(saved))
        kw = dict(K=j.get("K", 16), free_size=j.get("free_size", True), use_k1=j.get("k1_used", True),
                  max_w=j.get("max_w", 99.0))
    print("zoom_check fit settings:", kw)
    main(tag, kw)
