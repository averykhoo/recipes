"""
Extract the steel ruler's quarter-inch ticks from the full-size photo (scale reference on the TABLE plane).

Why the inch edge: the ruler's mm edge runs under the clear molds (seen through 24.5 mm of plastic ->
refraction), while the inch edge lies against bare wood along its whole length. 1 in = 25.4 mm exactly.

Steps
  1. Refine the ruler's LEFT edge as a straight image line (steel -> wood gradient peaks).
  2. Sample intensity along a parallel line INSET_PX inside the ruler. At that depth only the 1/4", 1/2"
     and 1" ticks reach (1/8" and finer are shorter); the big inch numerals start further in.
  3. Sub-pixel intensity minima -> ticks; number them in 1/4" steps from their spacing.
  4. Classify each tick by its length (walk inward until the steel is bright again) to check the numbering
     against the 1" / 1/2" / 1/4" pattern.
Output: out/ruler_ticks.npz with image points (px) and positions along the ruler (mm, relative).

Run: python chocolate-molds/ruler_ticks.py
"""
import os
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PHOTO = os.path.join(HERE, "photo_2026-12-11_21-30-05.jpg")

# rough LEFT-edge points read off zoomed crops (full-res px); refined below
P_TOP, P_BOT = np.array([500.0, 600.0]), np.array([318.0, 1900.0])
INSET_PX = 14.0
QUARTER_IN_MM = 25.4 / 4


def refine_edge(gray, a, b, n=80, half=10):
    d = (b - a) / np.linalg.norm(b - a)
    out = np.array([-d[1], d[0]])
    if out[0] > 0:                               # outward = toward the wood = left
        out = -out
    gs = gaussian_filter(gray, 1.0)
    pts = []
    for t in np.linspace(0.02, 0.98, n):
        p = a + t * (b - a)
        ss = np.arange(-half, half + 0.01, 0.25)
        xy = (p[None] + ss[:, None] * out[None]).astype(np.float32)
        prof = cv2.remap(gs, xy[:, 0:1], xy[:, 1:2], cv2.INTER_LINEAR).ravel()
        g = -np.gradient(prof)                   # bright steel -> dark wood going outward
        i = int(np.argmax(g))
        if 0 < i < len(g) - 1:
            den = g[i - 1] - 2 * g[i] + g[i + 1]
            sub = 0.5 * (g[i - 1] - g[i + 1]) / den if den != 0 else 0
            pts.append(p + (ss[i] + sub * 0.25) * out)
    pts = np.array(pts)
    keep = np.ones(len(pts), bool)
    for _ in range(5):
        c = pts[keep].mean(0)
        _, _, vt = np.linalg.svd(pts[keep] - c)
        dirv = vt[0] if vt[0][1] > 0 else -vt[0]
        r = (pts - c) @ np.array([-dirv[1], dirv[0]])
        keep = np.abs(r) < max(0.75, 3 * 1.4826 * np.median(np.abs(r[keep])))
    inward = -out
    return c, dirv, inward, pts, keep, r


def sample(gray, base, dirv, ts, inward, offs):
    acc = 0
    for off in offs:
        xy = (base[None] + ts[:, None] * dirv[None] + off * inward[None]).astype(np.float32)
        acc = acc + cv2.remap(gray, xy[:, 0:1], xy[:, 1:2], cv2.INTER_LINEAR).ravel()
    return acc / len(offs)


def find_ticks(gray, c, dirv, inward, a, b):
    base = c + INSET_PX * inward
    ts = np.arange((a - c) @ dirv, (b - c) @ dirv, 0.25)
    prof = gaussian_filter1d(sample(gray, base, dirv, ts, inward, (-1.0, 0.0, 1.0)), 1.5)
    sig = gaussian_filter1d(prof, 30) - prof     # dark ticks -> positive
    thr = 0.3 * np.percentile(sig, 99)
    found, strength = [], []
    i = 1
    while i < len(sig) - 1:
        if sig[i] > thr and sig[i] >= sig[i - 1] and sig[i] >= sig[i + 1]:
            den = sig[i - 1] - 2 * sig[i] + sig[i + 1]
            sub = 0.5 * (sig[i - 1] - sig[i + 1]) / den if den != 0 else 0
            found.append(ts[i] + sub * 0.25); strength.append(sig[i])
            i += 40                               # 10 px exclusion; ticks ~25 px apart
        else:
            i += 1
    return np.array(found), np.array(strength), base


def tick_length(gray, base, dirv, t, inward, edge_c):
    """Length (px from the ruler edge) of the dark tick at along-line position t."""
    gs = gaussian_filter(gray, 0.8)
    depth = np.arange(2.0, 60.0, 0.5)
    p0 = edge_c + t * dirv
    on = sample(gs, p0, dirv, np.array([0.0]), inward, ())  if False else None
    xy_on = (p0[None] + depth[:, None] * inward[None]).astype(np.float32)
    xy_off1 = xy_on + (6.0 * dirv).astype(np.float32)
    xy_off2 = xy_on - (6.0 * dirv).astype(np.float32)
    f = lambda xy: cv2.remap(gs, xy[:, 0:1], xy[:, 1:2], cv2.INTER_LINEAR).ravel()
    contrast = 0.5 * (f(xy_off1) + f(xy_off2)) - f(xy_on)
    dark = contrast > 0.4 * contrast[:10].max()
    k = np.argmin(dark) if not dark.all() else len(depth)
    return depth[k - 1] if k > 0 else 0.0


def main():
    os.makedirs(OUT, exist_ok=True)
    img = cv2.imread(PHOTO)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    c, dirv, inward, epts, keep, r = refine_edge(gray, P_TOP, P_BOT)
    print(f"edge line: {keep.sum()}/{len(keep)} points kept, rms {np.sqrt(np.mean(r[keep]**2)):.2f} px")

    t, s, base = find_ticks(gray, c, dirv, inward, P_TOP, P_BOT)
    sp = np.diff(t)
    step = np.median(sp)
    n = np.concatenate([[0], np.cumsum(np.round(sp / step))]).astype(int)   # quarter-inch index
    lengths = np.array([tick_length(gray, base, dirv, ti, inward, c) for ti in t])
    print(f"{len(t)} ticks, median spacing {step:.2f} px; gaps>1.5 step: {np.where(sp > 1.5 * step)[0].tolist()}")
    for ni, ti, L, si in zip(n, t, lengths, s):
        kind = {0: '1"', 2: '1/2"'}.get(ni % 4, '1/4"')
        print(f"  q{ni:3d} ({kind:5s} if index 0 is an inch)  t={ti:8.2f}px  len={L:5.1f}px  strength={si:5.1f}")

    pts = base[None] + t[:, None] * dirv[None]
    np.savez(os.path.join(OUT, "ruler_ticks.npz"), pts=pts, quarter_index=n, lengths=lengths,
             edge_c=c, edge_dir=dirv, inward=inward)

    # check image: full strip + 8x zooms
    vis = img.copy()
    for p in epts[keep]:
        cv2.circle(vis, tuple(np.round(p).astype(int)), 1, (0, 255, 0), -1)
    sh = 3
    for p, ni in zip(pts, n):
        q = tuple(np.round(p * (1 << sh)).astype(int))
        cv2.circle(vis, q, 2 << sh, (255, 0, 255), 1, cv2.LINE_AA, shift=sh)
    cv2.imwrite(os.path.join(OUT, "ruler_ticks_strip.png"), vis[560:1960, 260:620])


if __name__ == "__main__":
    main()
