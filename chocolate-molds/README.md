# Chocolate mold volumes

This folder works out how much chocolate and filling the two polycarbonate molds hold:
- a **leaf** mold with 15 cavities
- a **rectangle** mold with 30 cavities

There are two analyses of the same photo plus caliper measurements:
- **v3 (recommended, 2026-12-12):** a full-resolution pinhole-camera fit with the steel ruler as the
  scale reference, then an exact 3D volume engine. See [v3](#v3-camera-fit-recommended).
- **v1:** Gemini's original analysis, replicated independently on 2026-12-11. See
  [v1](#v1-gemini-replication).

This folder is **not** part of the Jekyll site. `deploy.yml` copies only `recipes/`,
`in-progress/`, etc., so nothing here gets published.

`HANDOFF.md` holds working notes for continuing the task in a new session.

## Headline numbers (v3)

Per cavity. Shell = chocolate wall of thickness t, fill = what's left inside it.

| | Total | Shell 1.0 / fill | Shell 1.5 / fill | Shell 2.0 / fill |
|---|---|---|---|---|
| Leaf (×15) | **16.78 mL** | 3.85 / 12.93 | 5.59 / 11.19 | 7.19 / 9.59 |
| Rectangle (×30) | **11.21 mL** | 2.81 / 8.40 | 4.04 / 7.16 | 5.15 / 6.05 |

The leaf depth (14 mm, approximate) is the biggest remaining uncertainty: ±1 mm changes the
leaf by about ±1.15 mL (±6.8%). See [Known issues](#known-issues-and-open-questions).

## Files

| File | What it is |
|---|---|
| `photo_2026-12-11_21-30-05.jpg` | Source photo (1920×2560, Samsung S24 Ultra). Gemini saw it downscaled to **960×1280** as `input_file_0.jpeg`. v3 works on the full-size photo. |
| `gemini-neon-high-part1.txt` | Gemini's first handoff (older). It has an earlier leaf contour (area 1,271 mm²). **Superseded by part 3.** |
| `gemini-neon-high-part2.txt` | Gemini's final write-up: results tables plus the method (edge fitting, draft, fillet, shell by inward offset). |
| `gemini-neon-high-part3.py` | Gemini's final script: calibrated constants, optional re-optimizers, volume engine, plots. Unmodified. |
| `Generated Image … .png` (×2) | Gemini's overlay plots (perspective view and flat top-down view). |
| `replicate.py` | v1: replication harness. Makes the 960×1280 input, runs Gemini's pipeline, and cross-checks it independently. |
| `ruler_ticks.py` | v3 step 1: finds the steel ruler's inch edge and its 1/8" ticks (3.175 mm) in the full-size photo. Writes `out/ruler_ticks.npz`. |
| `fit_camera.py` | v3 step 2: the joint camera + geometry fit (camera, rectangle grid, leaf pose and shape, mold outlines). Writes `out/cam_<tag>.json`, `out/cam_<tag>_p.npy` and `out/cam_<tag>_overview.png`. |
| `zoom_check.py` | v3 visual check: reruns a saved fit with the settings stored in its JSON and writes 19 close-up 8× crops (cavity edges, all four rect-mold corners, leaf-mold corners, seam, leaves, ruler ends) to `out/zoom/<tag>_*.png`. |
| `holdout_K.py` | v3 model selection: picks the leaf Fourier order K by leaving out leaf columns 1 and 3 and scoring the held-out edges. Prints the table in [Validation](#validation). |
| `volumes.py` | v3 step 3: the 3D volume, shell and fill engine. Reads the fit JSON. `--check` adds a voxel cross-check; `--md VOLUMES.md` writes the full tables. |
| `VOLUMES.md` | Generated volume tables: per cavity, per mold and grand totals at t = 1.0 / 1.5 / 2.0 mm, assumptions, voxel check, sensitivities. |
| `render_topdown.py` | v3 visual: perspective-corrected, to-scale top-down render of the mold-top plane through the fitted camera, with every fitted shape drawn in world mm. Writes `out/final_topdown.png` (+ `.json` frame) and `out/zoom/topdown_*.png`, and prints alignment checks. |
| `HANDOFF.md` | Working notes and TODO for continuing in a fresh session. |
| `environment.yml` | Conda env spec. |
| `out/` | Generated output (gitignored). |

## Setup

Use the dedicated conda env **`chocolate-molds`**. Don't use the `recipes` env: it has no
scipy, OpenCV or matplotlib, and the site doesn't need them.

```powershell
# create (only if missing)
conda env create -f chocolate-molds\environment.yml
```

### Running v3

Run from inside `chocolate-molds/`: the scripts import each other by module name. Each step
takes a few minutes.

```powershell
cd chocolate-molds
$py = "C:\Users\avery\anaconda3\envs\chocolate-molds\python.exe"
& $py ruler_ticks.py                              # -> out/ruler_ticks.npz (needed by fit_camera)
& $py fit_camera.py --K 24 --tag final            # -> out/cam_final.json (+ _p.npy, _overview.png)
& $py zoom_check.py final                         # -> out/zoom/final_*.png
& $py volumes.py --fit out/cam_final.json --check --md VOLUMES.md  # tables, sensitivities, voxel check
& $py render_topdown.py                           # -> out/final_topdown.png, out/zoom/topdown_*.png
& $py holdout_K.py                                # optional: re-run the K selection
```

Useful options:
- `fit_camera.py`: `--fixed-size` forces the rect openings to the caliper 20.4 × 34.6;
  `--no-k1` turns off lens distortion; `--max-w` drops edges with a visible wall band wider
  than this (mm).
- `volumes.py`: `--rc` / `--rb` override the rect corner and floor-fillet radii (default: both
  equal the fitted rc); `--leaf-depth` (default 14.0); `--leaf-rb` (default 1.5); `--fit`
  (default `out/cam_final.json`).

### Running v1

```powershell
# run from the repo root
& "C:\Users\avery\anaconda3\envs\chocolate-molds\python.exe" chocolate-molds\replicate.py            # ~1 min
& "C:\Users\avery\anaconda3\envs\chocolate-molds\python.exe" chocolate-molds\replicate.py --refine   # + re-run Gemini's optimizers, ~2 min
```

`--vox 0.2` makes the voxel cross-check faster but coarser: shells come out about ±0.15 mL off.
The default is 0.1 mm.

To run Gemini's script on its own, `cd` into `out/` (it reads `input_file_0.jpeg` from the
current directory) and run `python ..\gemini-neon-high-part3.py`.

## Inputs (ground truth vs. assumed)

From the user's calipers:
- Both molds: 274.0 × 135.0 mm, 24.5 mm tall.
- Rectangle cavity:
  - opening 20.4 × 34.6 mm
  - bottom 18.0 × 32.4 mm
  - depth 17.5 mm
  - so the walls draft ≈ 1.15 mm per side, about 3.76°.
- Leaf depth: **14.0 mm, marked "approximate".**
- The leaf mold is about 1 mm smaller than the rect mold (the user's estimate).

Taken from the photo (v3):
- camera, lens distortion and scale (from the ruler)
- rect corner radius, opening size and grid; leaf outline and grid; both mold outlines

Assumed, not measured:
- **leaf wall draft:** copied from the rectangle (3.76°)
- **floor fillets:** leaf rb = 1.5 mm; rect rb = the fitted rc (1.33 mm)
- **ruler:** lies flat on the table, 0.7 mm thick, so its ticks are 23.8 mm below the mold tops
- **densities:** chocolate 1.28 g/mL, filling 1.18 g/mL

---

## v3: camera fit (recommended)

### Method in plain words

**Camera instead of a homography.** Gemini mapped the photo to the table with a homography,
which is a flat-to-flat projective map: correct for one plane, with no notion of a camera,
of depth or of lens distortion. v3 fits a real pinhole camera: focal length f, 3D position
and orientation, and one radial distortion term k1, with the principal point fixed at the
image centre. Because the camera is 3D, points on different planes (mold tops and table) can
be used together.

**Scale from the ruler.** A steel ruler lies on the table beside the molds. `ruler_ticks.py`
finds its inch edge and 84 of its 1/8" ticks (3.175 mm apart). Those ticks are on the table
plane, 23.8 mm below the mold tops (24.5 mm mold height minus an assumed 0.7 mm ruler
thickness). They give the metric scale independently of the calipers. The ruler's mm edge is
not used: it runs under the clear molds, where refraction bends it.

**Edges in the original photo, in photo pixels.** The model is projected into the full-size
photo. Edges are searched for along the image-space normal to each projected model edge,
within a buffer that shrinks over the passes (10, 7, 5, 4, 4 px). The fit minimises
point-to-line distances in photo pixels with a Cauchy (robust) loss with a 0.5 px scale, so
the odd wrong detection is down-weighted, not obeyed.

**What is fitted, all at once:**
- the camera (f, pose, k1)
- the rectangle grid pitch, corner radius rc, and opening W × L (free, not forced to the caliper)
- the leaf mold pose (offset, pitch, rotation) and the leaf shape: one Fourier outline shared
  by all 15 leaves, order K = 24. The k = 1 terms are left out because they just trade off
  against the leaf position.
- the outlines of both molds (width, corner radius, centre) as rounded rectangles. The outline
  detector takes the outermost strong edge, because the leaf mold has an inner lip.
  - **Rect mold:** fitted from its left and right sides and its **four rounded corners**, with
    its length **free**. Its straight top side (the seam) and straight bottom side (the tape
    measure lies along it) are not used: neither has a clean silhouette.
  - **Leaf mold:** fitted from its top, left and right sides; its length is fixed at 135 mm
    because its bottom side (the seam) is hidden.

The grid origin is anchored to Gemini's values to fix the overall position, which doesn't
affect any size.

**3D volumes (`volumes.py`).**
- **Rectangle:** every horizontal slice is a rounded rectangle. The walls follow the caliper
  taper, separately in width and length. The floor edge is a circular fillet tangent to wall
  and floor. The vertical corner radius rc carries all the way down and blends into the floor
  fillet, like a rolling ball (a "3-way" corner; with rc = rb the very corner is a sphere).
  Shells are the exact inward offset, which is simple here because the shape is convex.
- **Leaf:** each slice is the set of points at least a given distance inside the fitted
  outline, using the exact distance to a dense outline (KD-tree), not a rasterised mask.
  Same draft and floor-fillet law as the rectangle.
- **Ridges:** the rectangles' floor grooves (raised lines on the chocolate) aren't visible
  in depth, so they are bounded, not modelled (see Known issues).

### Fitted geometry (`out/cam_final.json`)

| Quantity | Value |
|---|---|
| Focal length f | 1656.7 px |
| Radial distortion k1 | 0.0331 |
| Camera height | 377 mm above the mold tops, nadir near X 50, Y 213 mm |
| Edge residual | median 0.505 px over 7,909 edges |
| Ruler tick residual | rms 0.290 px |
| Rect opening W × L | 20.373 × 34.850 mm (caliper 20.4 × 34.6) |
| Rect vertical corner radius rc | 1.334 mm |
| Rect mold outline | 273.83 × 133.94 mm, corner R 6.47 mm, centre (135.85, 203.43) |
| Leaf mold outline | 272.98 mm wide (length fixed 135), corner R 7.93 mm |
| Leaf opening | area 1261.3 mm², perimeter 130.3 mm, bbox 47.50 × 35.31 mm |
| Leaf grid rotation | 0.010° |

(The corner R enters the model as abs(R). `cam_final_p.npy` may hold it negative (it does: −6.47);
the JSON now stores the magnitude.)

### Validation

| Check | Expected | v3 | Verdict |
|---|---|---|---|
| Focal length | S24 Ultra 1× main camera (23 mm equiv.) ≈ 1700 px at 1920×2560 | 1656.7 px | Agrees within 3%, with nothing tying it to that value |
| Ruler ticks | subpixel | rms 0.290 px | Scale and distortion are consistent along the whole ruler |
| Rect opening width | caliper 20.4 mm | 20.373 mm | Agrees |
| Rect opening length | caliper 34.6 mm | 34.850 mm | +0.25 mm, see Known issues |
| Rect mold width | caliper 274.0 mm | 273.83 mm | Agrees: the ruler scale and the calipers match |
| Rect mold length | caliper 135.0 mm | 133.94 mm (from the four corners) | −1.1 mm, see Known issues |
| Seam (not used in the fit) | the two molds touch | modelled outlines overlap 0.03–0.08 mm (was 2.2 mm with L fixed at 135) | Agrees |
| Leaf mold width | user: about 1 mm smaller | 272.98 mm, 0.85 mm narrower than the rect mold | Confirms the user's observation |

**Leaf Fourier order (hold-out).** Fit with leaf column 1 or 3 left out, then score fresh
edge detections on the held-out leaves (mean of both folds):

| Edge feature | K | Held-out median \|res\| | Train | Leaf area |
|---|---|---|---|---|
| cool | 6 | 0.878 px | 0.789 px | 1247.5 mm² |
| cool | 10 | 0.769 px | 0.690 px | 1259.5 mm² |
| cool | 16 | 0.619 px | 0.582 px | 1262.1 mm² |
| cool | **24** | **0.553 px** | 0.552 px | 1261.7 mm² |
| gray | 16 | 0.614 px | 0.578 px | 1262.7 mm² |

K = 24 is best, and its held-out and training residuals are equal, so it is not overfitting.
The area is stable at 1259.5 to 1262.1 mm² from K = 10 up. The grey-level edge feature is no
better than the default ("cool") one, so the default stays.

**Edge-identity check.** Each edge is tagged with how much of the cavity wall is visible
beyond it (the near/far-side question). Residuals show no systematic bias by visible wall
band (median signed residuals −0.26 to +0.24 px in every band).

**Volume engine checks:**
- Rect, 3-way corners with rc = rb = 1.5 mm: 11.190 mL vs Gemini's constant-rc engine 11.189.
- Rect voxel cross-check (0.1 mm voxels, on the final fit): total 11.206 vs 11.21; shells
  2.84 / 4.06 / 5.18 vs 2.81 / 4.04 / 5.15 mL (voxels run about 1% high, the expected erosion
  bias).
- Rect with sharp corners against the closed-form tapered box: 11.264 mL, as it should be.
- Gemini's own leaf outline through this engine gives 17.208 mL vs Gemini's 17.26: Gemini's
  rasterised mask overestimates by about 0.3%.
- The leaf engine has no voxel cross-check yet.

**Zoom review** (`out/zoom/final_*.png`, profiles measured on the original photo):
- **Good (≤ about 0.5 px):** cavity right edges, rect-mold right side, leaf-mold top-left
  corner and left edge, leaf r2c4, ruler ticks at both ends.
- **Top-left rectangles (the user's "1 px off" question):** yes, nearly. On r0c0 and r0c1
  the model's top edge sits about 0.8 px (about 0.18 mm) too high, on the rim; r0c0's bottom
  edge is about 0.3–0.4 px too high. So the whole top row is shifted about 0.6 px upward.
- **r1c0 top edge:** the model is on a faint dark line 2.7 px above the strong rim-to-cavity
  drop. This is the middle-row issue below.
- **Leaf r0c0:** its lobe is more peaked than the shared outline (model up to 2 px inside at
  the peak, 2–2.5 px outside on the flanks). One shape is shared by all 15 leaves, so
  leaf-to-leaf variation shows up like this.
- **Rect-mold outline:** fixed in the round below ([rect-mold outline fix](#rect-mold-outline-fix)).
  Before it, the top was about 9–10 px (2.2–2.5 mm) too high and the bottom about 5 px
  (1.2 mm) too high. Neither affected any cavity.
- **Leaf-mold top-right corner and the seam corner:** 0.5–1.5 px outside the silhouette where
  the arc meets the straight side.
- **Seam between the molds:** neither outline is fitted there (unobserved), yet after the fix
  the two modelled outlines meet to within 0.1 mm.

### Results

Rectangle: caliper opening and floor, fitted rc = rb = 1.33 mm. Leaf: fitted outline,
depth 14.0 mm, draft 3.76°, floor fillet 1.5 mm. Grams use 1.28 g/mL chocolate and 1.18 g/mL
filling.

**Per cavity**

| Shape | Shell t | Shell mL (g) | Filling mL (g) | Shell % |
|---|---|---|---|---|
| Rectangle, total 11.21 mL | 1.0 mm | 2.81 (3.6) | 8.40 (9.9) | 25.1% |
| | 1.5 mm | 4.04 (5.2) | 7.16 (8.5) | 36.1% |
| | 2.0 mm | 5.15 (6.6) | 6.05 (7.1) | 46.0% |
| Leaf, total 16.78 mL | 1.0 mm | 3.85 (4.9) | 12.93 (15.3) | 23.0% |
| | 1.5 mm | 5.59 (7.2) | 11.19 (13.2) | 33.3% |
| | 2.0 mm | 7.19 (9.2) | 9.59 (11.3) | 42.8% |

**Per mold**

| Mold | Total | t = 1.0: shell g / fill g | t = 1.5 | t = 2.0 |
|---|---|---|---|---|
| Rectangle (×30) | 336.2 mL | 108 / 297 | 155 / 254 | 198 / 214 |
| Leaf (×15) | 251.7 mL | 74 / 229 | 107 / 198 | 138 / 170 |

**Sensitivities**

| Change | Effect |
|---|---|
| Leaf depth 13.0 / 15.0 mm | leaf total 15.63 / 17.92 mL (±6.8%) |
| Rect rc = rb = 0 / 0.5 / 1.0 / 2.0 mm | rect total 11.264 / 11.255 / 11.231 / 11.134 mL |
| Rect rb = 0.5 / 2.0 mm (rc stays 1.34) | rect total 11.23 / 11.17 mL; fill unchanged within 0.02 mL |
| Rect opening = fitted 20.37 × 34.85, caliper floor | rect total 11.241 mL (+0.3%) |
| Same, floor moved by the same amount | rect total 11.275 mL (+0.6%, about +2 mL per mold) |
| Rect floor ridges, height 0.5 / 1.0 / 1.5 mm | +0.05 / +0.10 / +0.15 mL per rectangle |

Full tables with mold and grand totals in mL: [VOLUMES.md](VOLUMES.md).

### Top-down render (`render_topdown.py`)

`out/final_topdown.png` is an orthographic, to-scale view of the mold-top plane (Z = 0) at
**10 px/mm** (image 3120 × 2900 px for X −29…283, Y −9…281 mm, plus a 190 px legend strip
below; the frame is in `out/final_topdown.json`). Every output pixel (X, Y, 0) is sent through
the full fitted camera (R, t, f, k1, principal point at the image centre) into the full-size
photo and sampled bilinearly with `cv2.remap`, so perspective and lens distortion are both
removed. The fitted shapes are drawn directly in world mm (1 px anti-aliased): rect cavities
red, leaves green, rect-mold outline cyan, leaf-mold outline orange, with a 10 mm grid, a 50 mm
scale bar and a legend.

The ruler and tape measure lie on the table, about 23.8 mm below Z = 0. In this view they are
seen along the camera rays, so they appear shifted towards the camera nadir and under-scale
(×0.941: an inch shows as 23.9 mm). Magenta circles mark where the model's inch ticks appear.
Don't measure with them in this image.

Checks printed by the script (measured in the rectified image, not the drawing):
- Edges along each shape's normal: median |offset| 0.14 mm for the cavities and leaves
  (≈ 0.6 photo px, the fit's own residual level), 0.05 mm for the rect-mold sides and corners.
  Median signed offsets are within ±0.02 mm. Every one of the 30 + 15 modelled cavities sits on
  an image edge.
- Cavity centre lattice: column pitch 26.692 mm (fit 26.696), row pitch 41.579 (fit 41.618),
  89.998° between them, rms 0.15 mm, no pitch drift across the image: no residual perspective.
- Per-cavity rim sizes from line fits: W 20.41 ± 0.17, L 34.74 ± 0.28 mm. The spread comes from
  the rim edge itself (middle-row top edges, column-3 seam, lighting), the same detections the
  fit already down-weights; see Known issues 4 and 5.

### Gemini vs v3

| | Gemini leaf | v3 leaf | Gemini rect | v3 rect |
|---|---|---|---|---|
| Opening | 1292.7 mm² | 1261.3 mm² (−2.4%) | 20.4 × 34.6, rc 1.5 | 20.4 × 34.6 caliper, rc 1.33 fitted |
| Total per piece | 17.26 mL | **16.78 mL** (−2.8%) | 11.19 mL | **11.21 mL** |
| Total per mold | 258.9 mL | 251.7 mL | 335.7 mL | 336.2 mL |
| t = 1.0 shell / fill (mL) | 3.95 / 13.31 | 3.85 / 12.93 | 2.80 / 8.39 | 2.81 / 8.40 |
| t = 1.5 shell / fill (mL) | 5.72 / 11.54 | 5.59 / 11.19 | 4.03 / 7.16 | 4.04 / 7.16 |
| t = 2.0 shell / fill (mL) | 7.36 / 9.90 | 7.19 / 9.59 | 5.14 / 6.05 | 5.15 / 6.05 |
| Mold, t = 1.0 shell g / fill g | 76 / 236 | 74 / 229 | 107 / 297 | 108 / 297 |
| Mold, t = 1.5 shell g / fill g | 110 / 204 | 107 / 198 | 155 / 254 | 155 / 254 |
| Mold, t = 2.0 shell g / fill g | 141 / 175 | 138 / 170 | 197 / 214 | 198 / 214 |

- **Leaf:** v3 is 2.8% smaller (−0.48 mL per piece, −7 mL per mold), because the fitted
  opening is 2.4% smaller. Rerunning Gemini's own method on the full-size photo also gave a
  smaller leaf (1288.6–1290.7 mm², 17.20–17.23 mL), so part of the gap is the downscale.
- **Rectangle:** essentially the same (+0.02 mL). Both use the caliper opening, so this only
  confirms the corner and fillet details don't matter much.

### Rect-mold outline fix

**Report:** on `out/final_full_overlay.png` the rect-mold outline (cyan) sat too high, most
visibly at its top-right corner. The red cavities also looked a little high.

**Measured on the raw photo** (profiles along the outline normal; `out/zoom/rboxfix_pair_*.png`):
- **Top corners (before):** the top-right arc was 8–11 px outside the silhouette at 30–60°, and
  the top-left arc about 10 px outside at 45–90°. The rect mold's top was about 9–10 px
  (2.2–2.5 mm) too high.
- **Bottom (before):** about 5 px (1.2 mm) too high; the bottom-corner arcs are 3–7 px outside
  the model at 60–90°.
- **Sides:** left and right were already on the edge (within 1 px).
- **Cavities:** *not* shifted. The top edges of r0c7–c9 sit on the strongest rim edge within
  0.2–0.35 px, and the true edge is, if anything, slightly *above* the model. The r0c9 right edge
  is within 0.2 px and the r2c9 bottom within 0.35 px. The cavity grid moved by 0.04 px in the
  fix. The "cavities shifted up" impression came from the mis-placed cyan box next to them.
- **Leaf mold (contrast):** its right side and the leaves sit on their edges, unchanged.

**Cause.** The rect-mold length was fixed at 135 mm (the caliper value), and only its bottom
side was searched for an edge along Y. The top side was dropped as the seam. So the top was
simply bottom − 135. Two things went wrong:
1. The tape measure lies along the bottom side. There, the detector's narrow buffer locked onto
   bands inside the flange, 4–13 px short of the real silhouette.
2. The mold's visible outline is about 1.1 mm shorter than 135.

Together, these put the top about 2.3 mm too high.

**Hypotheses tested and rejected:**
- **Separate height for the rect plane (parallax):** a free Z offset for the rect cavities and
  outline is not identifiable. It is the same scale-versus-height degeneracy as before: it ran
  off to +11 mm or collapsed toward the camera, with the edge residual unchanged (0.513 vs
  0.514 px). The rect-mold width also agrees with the caliper to 0.17 mm (0.06%), which caps any
  real height offset at about 0.25 mm.
- **Weighting imbalance (leaf terms dominating the camera):** ruled out because the cavities
  already fit their edges.

**Fix (`fit_camera.py`).**
- The rect mold's length L is **free**.
- Its four rounded **corner arcs** are now observed (points whose outward normal has
  |nx| ≥ 0.3, `RBOX_ARC_NX`). All four stand clear against the table or ruler. The top-right
  and top-left arcs are visible in the gap beside the leaf mold's rounder corners.
- The straight top (seam) and straight bottom (tape) sides are excluded.
- The leaf mold is unchanged: its length is fixed at 135 and its bottom side is dropped.

**After:**
- **Rect mold:** 273.83 × 133.94 mm, corner R 6.47 mm.
- **Edge offsets on the raw photo:** the top-right arc is within 0.6–1.1 px at 0–30° and −1.4 px
  at 60°; 75–90° is the seam. The 45° sample, +2.4 px, is a weak edge. The top-left arc is
  within 1.4 px, the bottom-left within 0.7 px up to 75° (+1.7 px at 90°), and the bottom-right
  within 2 px.
- **Seam check:** the outlines meet to within 0.1 mm.
- **Camera:** f moved 1666.3 → 1656.7 px. The tape-biased bottom detections had been pulling on
  it, and the new value is inside the earlier 1656–1688 range.
- **Cavities:** effectively unchanged (rc 1.343 → 1.334, W × L 20.373 × 34.850, leaf area
  1261.6 → 1261.3 mm²).
- **Volumes:** rect 11.20 → 11.21 mL, leaf 16.79 → 16.78 mL.

### Known issues and open questions

1. **Rect opening length.** The photo says 34.85 mm, the calipers 34.6 mm; the width agrees
   (20.37 vs 20.4). Gemini's fit showed the same +0.2 mm. The volume tables use the caliper
   size. **Ask the user to re-measure the opening length.** If 34.85 is right, add about
   +0.3–0.6% (up to about +2 mL per mold).
2. **Leaf depth is approximate.** 14 mm is the user's estimate and the largest uncertainty:
   ±1 mm is ±6.8% (15.63 / 17.92 mL per leaf). The leaf floor is also not flat. Measuring it,
   or a water-fill test (fill one cavity from a syringe or on a scale), would settle it.
3. **Floor fillet radii are assumed:** leaf 1.5 mm; rect rb = rc. Their effect is small (see
   Sensitivities). The leaf draft is copied from the rectangle.
4. **Middle-row top edges** (rect row 1, columns 0–5) detect about 1.2–2.6 px inside the
   model, while those rectangles' bottom edges fit. It is a different light/dark boundary, not
   moved geometry. The robust loss down-weights it.
5. **Column-3 seam.** The left edges of rect column 3 pick up a bright vertical crack/flash
   line 2–3 px from the lip (residual up to −3.0 px). The model stays on the thin dark lip
   line, which is probably right.
6. **Ridges are bounded, not measured:** +0.05 / 0.10 / 0.15 mL per rectangle for ridge
   heights 0.5 / 1.0 / 1.5 mm. Their height can't be seen in the photo.
7. **Ruler thickness 0.7 mm is assumed.** It sets the ruler plane at 23.8 mm below the mold
   tops.
8. **Mold lengths.** The rect mold's length is now measured from its four corners: 133.94 mm,
   1.1 mm short of the caliper 135.0. The width agrees with the caliper to 0.2 mm, so this is not
   a scale or height error. Possible causes: the mold's seam end has a step or lip that the
   caliper spans, or the corners are not all the same radius (one R is fitted for all four).
   **Ask the user to re-measure the rect mold's length.** It doesn't affect any cavity. The leaf
   mold's length is still fixed at 135 mm (its seam side is hidden). With the rect length free,
   the two outlines now meet at the seam to within 0.1 mm, though the seam isn't used in the fit.
   The rect corner arcs still sit up to about 2 px off in places (BR 45–60°: model about 2 px
   outside), which fits a corner radius that isn't the same at every corner.
9. **Shared leaf shape.** All 15 leaves use one outline; individual leaves differ by up to
   about 2 px (about 0.45 mm), as seen on leaf r0c0.

---

## v1: Gemini replication

The rest of this section describes Gemini's analysis and its 2026-12-11 replication
(`replicate.py`). Gemini's pixel constants refer to the 960×1280 downscale.

Gemini's inputs beyond the calipers:
- the leaf opening outline, a 10-harmonic Fourier curve with area **1,292.7 mm²** and
  perimeter 131.2 mm
- **leaf wall draft:** copied from the rectangle (0.92 mm per side over 14 mm)
- **top-edge fillet:** r = 1.5 mm
- **rectangle vertical corner radius:** 1.5 mm

**Sensitivity (Gemini's model):**
- **Leaf depth matters most.** Each 1 mm of leaf depth changes the volume by about
  1.2 mL per leaf (≈ 7%), so measuring it beats any further image work.
- **The fillet barely matters.** Going from r = 1 to 2 mm changes the volume by under 0.1 mL.
- **The rectangle numbers come almost entirely from the calipers.** The photo only
  matters for the leaf outline.

### Results (per cavity, 1.5 mm fillet)

| | Total | Shell 1.0 / fill | Shell 1.5 / fill | Shell 2.0 / fill |
|---|---|---|---|---|
| Leaf (×15) | 17.26 mL | 3.95 / 13.31 | 5.72 / 11.54 | 7.36 / 9.90 |
| Rectangle (×30) | 11.19 mL | 2.80 / 8.39 | 4.03 / 7.16 | 5.14 / 6.05 |

Every number is in mL. For whole-mold totals and grams, see `gemini-neon-high-part2.txt`;
those figures reproduced too.

### Replication status

Checked 2026-12-11. Run with `replicate.py --refine`.

1. **Gemini's pipeline reproduces.** On the downscaled photo it gives the leaf area and every
   volume, shell and fill figure in part 2. The only differences are in the last digit
   (surface area 42.73 vs 42.71 cm², shell 5.73 vs 5.72 mL). The overlays match Gemini's
   PNGs visually.
2. **The constants really fit the photo.** Re-running Gemini's own optimizers from the
   published constants:
   - **Perspective corners:** three stay within 0.05 px; one moves about 1.7 px (about 0.5 mm).
   - **Rectangle grid:** moves under 0.12 mm.
   - **Leaf contour in world space:** moves a median of 0.11 mm (max 0.39 mm), area 1,292.0 vs
     1,292.7 mm², leaf volume 17.25 vs 17.26 mL.
   - **Leaf grid parameters:** these move a lot (x0 by about 6 mm), but that is harmless. The
     fit can't tell a shifted polar centre apart from different k=1 Fourier terms, so the
     traced outline stays the same.
3. **The volume maths is right.** Two independent checks agree:
   - **Closed form:** the rectangle as a linearly tapered box gives 11.26 mL. Subtracting
     Gemini's rounding (≈ 0.03 mL corners + 0.05 mL fillet) gives ≈ 11.18, against 11.19.
   - **Voxel erosion:** the 3D voxel model eroded with a Euclidean distance transform
     (0.1 mm voxels) is a different method from Gemini's slice-offset integration. It
     matches Gemini to within 0.05 mL on every total, shell and fill figure for both shapes
     (leaf total 17.26 vs 17.26; rectangle 11.22 vs 11.19).

What the replication did **not** check (v3 addresses the second point and bounds the first):
- whether the 14.0 mm leaf depth, the assumed leaf draft, or the fillet radius are right
- whether the "inner edge of the bright rim" really is the cavity opening on the leaves.
  Gemini checked that rule only on the rectangles.

## Possible next steps

- Re-measure the rectangle opening length (photo 34.85 vs caliper 34.6 mm).
- Measure the leaf cavity depth properly.
- Or measure volume directly: fill a cavity with water from a syringe or on a scale. That
  checks everything at once.
- Add a voxel cross-check for the leaf engine.

## Committed result images (`results/`)

`out/` is git-ignored; copies of the two final renders are kept in `results/`:

| File | What it is |
|---|---|
| `results/final_full_overlay.png` | Final fit drawn on the full-size original photo (camera view, with perspective and lens distortion), 1920x2560, 1 px lines. |
| `results/final_topdown.png` | Perspective- and lens-corrected, to-scale top-down view of the mold-top plane at 10 px/mm, same shapes drawn (frame in `results/final_topdown.json`). |

Re-copy them from `out/` after re-running `fit_camera.py` / `render_topdown.py`.

Also kept: `results/cam_final.json` + `results/cam_final_p.npy`, the final fit (config and parameter vector). Copy them into `out/` to use `zoom_check.py`, `render_topdown.py` or `volumes.py` without refitting.
