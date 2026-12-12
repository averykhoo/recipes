"""
Choose the leaf Fourier order K (and check the leaf edge feature) by hold-out: fit with one leaf column
left out, then score the median |residual| of fresh edge detections on the held-out leaves (which the
leaf shape never saw; their positions come from the fitted grid).
Run: python chocolate-molds/holdout_K.py
"""
import numpy as np
import fit_camera as fc

def score(K, col, reg=0.002, feature="cool"):
    hold = lambda items: (items[:, 0] == 1) & (items[:, 2] == col)
    f = fc.run(K=K, reg=reg, holdout=hold, verbose=False, leaf_feature=feature)
    m = hold(f["items"])
    th = np.linspace(-np.pi, np.pi, 4000, endpoint=False)
    x, y, *_ = fc.leaf_shape(f["d"]["lc"], th)
    A, _ = fc.polygon_area_perim(x, y)
    return np.median(np.abs(f["res"][m])), np.median(np.abs(f["res"][(f["items"][:, 0] == 1) & ~m])), A

if __name__ == "__main__":
    for feature in ("cool", "gray"):
        for K in ((6, 10, 16, 24) if feature == "cool" else (16,)):
            rows = [score(K, col, feature=feature) for col in (1, 3)]
            ho, tr, A = np.mean(rows, axis=0)
            print(f"feature={feature} K={K:2d}: held-out median|res| {ho:.3f}px  train {tr:.3f}px  leaf area {A:.1f} mm2", flush=True)
