# Handoff: chocolate-mold calibration v3 (2026-12-12)

Working notes for continuing this task in a fresh session. README.md is the user-facing doc and now
describes v3 (recommended) and v1 (Gemini replication). TODO items 1-3 are done.

## The user asked for (this round)
1. Explain what a homography is, and re-explain the 3D volume/shell process (answer in chat, plain words).
2. Replicate on the full-size photo instead of the 960x1280 downscale.
3. More accurate fit: project the current best fit back onto the ORIGINAL photo, detect edges there with
   an image-space buffer, minimise error in photo pixels; loosen the leaf shape; check whether the
   top-left rectangles' top edges are ~1 px off.
4. Rectangle 3D model with rounded vertical corners persisting all the way down, rounded off at the floor
   (3-way fillet). Diagonal ridges optional (bound them).
5. Fable subagent for advice (done; summary below).
6. Lens: Samsung S24 Ultra; try undistorting.
7. Mid-run: the leaf mold is ~1 mm smaller than the rect mold in both directions: detect that. Also fit
   the mold bounding boxes with rounded corners ("calibration step Gemini didn't do").
8. Zoom in really close to check fits visually.
9. User instruction: coordinate subagents / ultracode workflows for the remaining work; keep the main
   session light so it lives to the end.

## Env / how to run (all from `chocolate-molds/`, env `chocolate-molds`)
`C:\Users\avery\anaconda3\envs\chocolate-molds\python.exe <script>`. Repo tests still use the `recipes` env.
Nothing in this folder is committed yet; the user commits only on request. `out/` is gitignored.

## Files (state now)
- `replicate.py`: v1 replication of Gemini on the 960x1280 downscale (done, documented in README).
- `ruler_ticks.py`: detects the steel ruler's LEFT (inch) edge and its 1/8" ticks (3.175 mm), 84 ticks
  q0..q83 (ticks past the tape measure are ambiguous to number, so they're dropped in fit_camera.load_ruler).
  The variable is misnamed `quarter_index`: it's really the 1/8" index. Writes out/ruler_ticks.npz
  (must run before fit_camera). Visually verified: detections sit on the ticks (out/zoom_ruler_*.png).
  The mm edge is NOT used: it runs under the clear molds (refraction).
- `fit_camera.py`: v3 joint fit in the full-size photo.
  - Pinhole camera: f, R, t, k1 (on by default; `--no-k1`); principal point fixed at the image centre.
  - World: Z into the table, top plane Z=0, ruler at Z=23.8.
  - Gauge is fixed by anchoring rect grid x0, y0 to Gemini's values.
  - Fitted: rect grid pitch, rect corner radius rc, rect opening W, L (free by default; `--fixed-size`
    forces 20.4x34.6), leaf mold pose (x0, dx, y0, dy, rotation), leaf Fourier shape (k=1 omitted:
    degeneracy), and mold outlines rbox/lbox (W, corner R, centre). The rect mold's L is FREE (since the
    2026-12-12 rect-mold fix): it is fitted from its sides and its four corner arcs (|nx| >= 0.3,
    `RBOX_ARC_NX`), and its straight top (seam) and bottom (tape) sides are excluded. The leaf box L is
    still fixed at 135 and its bottom (seam) side dropped. Outline detection takes the OUTERMOST strong
    edge, because the leaf mold has an inner lip.
  - Residuals are point-to-line in photo px, Cauchy loss with f_scale 0.5 px.
  - Each edge is tagged with a visible wall band w (Fable's near/far-side hypothesis). In practice w showed
    no systematic bias.
  - Outputs: out/cam_<tag>.json (includes leaf_fourier_coeffs), out/cam_<tag>_p.npy, overview png.
  - Run: `python fit_camera.py --K 24 --tag final` (done; out/cam_final.json, K=24, cool feature).
  - Note: the JSON from older runs (cam_k1_free.json etc.) lacks leaf_fourier_coeffs; rerun.
- `zoom_check.py <tag>`: reruns the fit (with K, free_size, k1, max_w read from out/cam_<tag>.json) and writes 19 close-up 8x crops to out/zoom/<tag>_*.png
  (cavity edges incl. r0c9 top, all four rect-mold corners, leaf-mold corners, seam, leaves, ruler ends). Contact sheets out/zoom/final_sheet_a/b.png were
  assembled ad hoc (not by the script).
- `holdout_K.py`: leaf Fourier order selection by leaving out leaf columns 1 and 3. Finished; output in
  out/holdout_K.txt (held-out median |res| / area):
  - cool K=6: 0.878 px, 1247.5;  K=10: 0.769 px, 1259.5;  K=16: 0.619 px, 1262.1;  K=24: 0.553 px, 1261.7
  - gray K=16: 0.614 px, 1262.7
  - **Chosen: K=24, cool feature** (lowest held-out; train 0.552 = held-out, no overfit; gray not better).
- `volumes.py`: v3 3D engine.
  - Rect: rounded-rect slices with per-axis caliper draft, tangent floor fillet rb, corner radius
    rho = rc - e(z) (3-way rolling-ball corner). Shells by exact convex offset.
  - Leaf: exact distance field to the Fourier outline (KD-tree), no mask bias.
  - Ridge bound included.
  - `--check` runs a voxel cross-check.
  - Run: `python volumes.py [--fit out/cam_final.json] [--rb R] [--rc R] [--check]` (default fit is out/cam_final.json).
  - Rect volumes use the CALIPER opening 20.4x34.6 / floor 18.0x32.4 (hard-coded RECT); only rc comes from
    the fit. The leaf has no voxel cross-check yet.
  - Validated: rect 3-way rc=rb=1.5 gives 11.190 mL vs Gemini const-rc 11.189; voxel 11.192; sharp
    closed form 11.264. Gemini's leaf shape through this engine gives 17.208 vs Gemini's 17.26 (Gemini's
    fillPoly mask is biased about +0.3%).
  - `--md VOLUMES.md` writes VOLUMES.md (per cavity / per mold / grand totals, shell+fill check, voxel check,
    sensitivities). Regenerated 2026-12-12 on the post-rboxfix cam_final: rect 11.205 mL, leaf 16.781 mL,
    grand total 587.9 mL (unchanged from the numbers below).
- `render_topdown.py [--tag final] [--ppm 10]`: orthographic Z=0 render through the full camera (inverse map via
  Model.project + cv2.remap bilinear), shapes drawn in world mm. Writes out/final_topdown.png (3120x2900 + legend,
  10 px/mm, X -29..283, Y -9..281), out/final_topdown.json (frame), out/zoom/topdown_*.png (4x crops). Prints
  edge offsets measured in the rectified image (median |.| 0.14 mm cavities/leaves, 0.05 mm rect mold), the cavity
  centre lattice (89.998 deg, pitch 26.692 / 41.579, no drift) and per-cavity W/L from rim line fits (noisy:
  W 20.41 +- 0.17, L 34.74 +- 0.28; row 1 cols 0-5 L ~34.3 is the known middle-row top-edge issue). Ruler/tape are
  on the table: x0.941 apparent scale in this view, captioned.
- `gemini-*`, photo, PNGs: untouched originals.

## Key results so far
- **Gemini's method on the full-size photo:** leaf area 1288.6 (ppm 10) and 1290.7 (ppm 20) vs 1292.7;
  leaf volume 17.20–17.23 vs 17.26. Its quad and grid barely move.
- **v2 homography+distortion test:** k1/k2 unconstrained; this was abandoned in favour of the pinhole camera.
- **Pinhole fit:** f ≈ 1656–1688 px. The expected S24 Ultra 1x main camera (23 mm equivalent) is about
  1701 px at 1920x2560, so this is a good independent check. Camera is about 376–381 mm above the mold
  tops, nadir at about X 50, Y 214 mm.
- **Ruler tick residuals:**
  - Without k1, a smooth curve: −3.4 px at the top end.
  - With k1 ≈ 0.03: rms 0.5–0.6 px when W, L are fixed.
  - With free W, L: **0.30 px**.
- **Free-size fit (k1, boxes):**
  - Rect opening **20.37 x 34.85 mm** vs caliper 20.4 x 34.6: width matches; length +0.25 mm, the same
    as Gemini's ey ≈ 0.2 "bevel". Ask the user to re-measure the length.
  - **rc = 1.34 mm**.
  - Rect mold outline width **273.8** (caliper 274.0) → the ruler scale is consistent with the calipers.
  - Leaf mold width **273.0**, i.e. **0.8 mm narrower**, confirming the user's ~1 mm.
  - Leaf mold corner R about 7.9 mm; rect mold corner R about 5.4.
  - Leaf area **≈1262 mm²** (vs Gemini 1292.7, −2.4%), bbox 47.4 x 35.3.
- **Rectangle residual map:**
  - Middle-row top edges (cols 0–5) are about −2 px (detections inside), while those rectangles' bottom
    edges are fine, so the geometry hasn't moved; it's a different light/dark boundary.
  - Col 3 left edges are −2.6 px from a vertical crack/seam line in the mold.
  - The top-left rect r0c0 is fine (about 0 px).
  - The Cauchy loss downweights these.
- **Dead end, a separate leaf-mold height/tilt:** not identifiable (scale vs height); the fit collapsed.
  Removed.

## Fable advice (summary)
Fable ranked the biggest error sources:
1. Leaf depth (14 mm approximate, the largest), and the leaf floor isn't flat.
2. Near/far-side edge identity. Tested: no systematic bias by visible wall band.
3. Scale extrapolation to the leaf mold. Addressed with the ruler and the separate leaf pose.
4. Lens distortion is small. The fitted k1 is ≈ 0.03.

Ridges: V ≈ 125·h mm³ per bar, so h = 0.5/1.0/1.5 mm gives about 0.06/0.12/0.19 mL; height isn't
observable from the photo. A water-fill test is the best overall validation.

## Final results (cam_final, K=24, after the rect-mold outline fix)
f 1656.7 px, k1 0.0331, edges median 0.505 px (7909), ticks rms 0.290 px; rect W x L 20.373 x 34.850, rc 1.334;
rect mold 273.83 x 133.94 (L free, R 6.47, centre 135.85, 203.43; JSON now stores R positive, p.npy may hold
it negative; the model uses abs()); leaf mold 272.98 (R 7.93, L fixed 135); leaf area 1261.3 mm2.
Volumes (volumes.py --check): rect 11.21 mL (x30 336.2, voxel 11.206), leaf 16.78 mL (x15 251.7).
Pre-fix values: out/cam_final_before_rboxfix.json / _p.npy, out/final_full_overlay_before_rboxfix.png
(f 1666.3, k1 0.0325, rc 1.343, leaf 1261.6, rect 11.20 / leaf 16.79 mL).
Zoom: top-left rects r0c0/r0c1 top edge ~0.5-0.8 px too high; leaf r0c0 lobe shape misfit +-2 px.

## Rect-mold outline fix (2026-12-12, user report: cyan outline shifted up, worst at top-right)
- Measured (raw-photo profiles along the outline normal): before, the TR corner arc was 8-11 px outside
  the silhouette, TL ~10 px, so the top was ~9-10 px (2.2-2.5 mm) high; the bottom was ~5 px (1.2 mm) high.
  The sides were fine. The cavities were NOT shifted: r0c7-9 top edges sit on the strongest rim edge within
  0.2-0.35 px (the true edge is slightly ABOVE the model); the grid moved 0.04 px in the fix.
- Cause: L fixed at 135, top side unobserved, so top = bottom - 135. The bottom detections sat on bands
  inside the flange because the tape measure lies along it (true silhouette 4-13 px further out), and the
  visible outline is ~1.1 mm shorter than 135.
- Rejected: a free rect-plane Z offset is unidentifiable (ran to +11 mm or collapsed; residual 0.513 vs
  0.514). The rect width matches the caliper to 0.17 mm, which caps a real offset at ~0.25 mm. Weighting
  imbalance is ruled out because the cavities fit.
- Fix: box_side_ok keeps the rect-mold corner arcs (|nx| >= 0.3) and drops its straight top and bottom;
  rbox L is free. Seam check (unused in the fit): the outlines now meet within 0.1 mm (they overlapped 2.2 mm).
- Before/after crops (same windows): out/zoom/rboxfix_{before,after,pair}_*.png (rectmold_TR/TL/BR/BL,
  top_edge_right, right_edge_upper, rect_r0c9_top/TR/right, rect_r0c8_top, leafmold_right_mid/TR,
  leaf_r0c4_top).
- Remaining limits:
  - Rect mold length 133.94 vs caliper 135.0 is unexplained (seam lip? unequal corner radii?). Ask the
    user to re-measure.
  - BR arc at 45-60° is ~2 px outside; one R is shared by all four corners.
  - The tape-covered bottom straight side is unused.

## Remaining TODO
1. DONE: K=24 (cool) chosen; `fit_camera.py --K 24 --tag final` and `zoom_check.py final` run. Was: wait for holdout_K.txt, pick K (and the leaf feature), then run the final fit:
   `fit_camera.py --K <best> --tag final`, `zoom_check.py final`, and look at the zooms, especially leaves
   and the top-left rectangles.
2. DONE (results above / in README). Was: `volumes.py --fit out/cam_final.json --check`. Report rect (rc = rb = fitted) and leaf (depth 14,
   rb 1.5) tables, sensitivities and the ridge bound.
3. DONE: README.md has a v3 section (files, run order, method, validation, results, Gemini comparison,
   known issues). Was: update README.md:
   - v3 method (pinhole + ruler + full-res image-space edges + outlines + 3-way fillet)
   - results table vs Gemini
   - validation (f vs S24U, mold width vs caliper, rect W vs caliper, tick rms, hold-out)
   - known issues (rect length +0.25 mm, leaf depth unmeasured, middle-row top-edge detections)
   - new files and run order (ruler_ticks → fit_camera → zoom_check / volumes)
   - remove fit_v2 mentions (deleted)
4. Answer the user in chat: what a homography is, the 3D process in plain words, the results, the
   "top-left rectangle 1 px" verdict, the leaf mold being 0.8 mm narrower, and asks: re-measure rect
   opening length and leaf depth, or water-fill test.
5. Run the repo test suite with the `recipes` env before declaring done (last run: 530 passed).
