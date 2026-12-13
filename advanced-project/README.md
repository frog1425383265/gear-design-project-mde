# Advanced gearbox study

Same homework as the manual solution in `../manual-solution`: 3 kW, 3000 rpm to 500 rpm, one stage, factor of safety 2. Spur and 30° helical. This directory rates those meshes again with [python-gearbox](https://github.com/efirvida/python-gearbox) (AGMA 2001-D04), writes the comparison, and builds the tooth solids.

The manual solver is not copied. `loader/manual.py` imports `../manual-solution/gearbox`, then drops that package name so a later `import gearbox` receives python-gearbox. Import the loader before python-gearbox.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main_advanced.py
```

`manim-gearbox` 0.2.4 declares Python below 3.11. On Python 3.14, install with `pip install -r requirements.txt --ignore-requires-python`. It imports under Manim 0.22. The spinning clip does not use it: that library draws a flat spur, and the scene is a Manim 3D solid of the python-gearbox tooth.

`gmsh` meshes the wireframe pictures. CalculiX is not required for those pictures.

`build123d` writes the STEP files. The run still finishes without it and writes STL. Python 3.14 may not have a build123d wheel; the STL path does not need it.

## What the command writes

`outputs/comparison.csv` has every pinion tooth count. For each mesh the manual solver picks an ISO module, then python-gearbox rates that geometry. If the AGMA safety factor is under 2, the module steps up the same ISO series until it is not. Column suffixes are `_manual` (hand solver), `_library` (zero-shift AGMA 2001), and `_opt` (contact-stress profile shift, filled only on the two minimum-center-distance rows). `psi_deg` is the helix angle.

Plots:

- `center_distance.png` — manual, library, and a star for library-optimized at the selected tooth count
- `safety_factor.png` — minimum safety factor, same three series
- `safety_breakdown.png` — bending and contact safety at the two selected designs
- `stress.png` — pinion bending stress and contact stress, manual / library / library-optimized
- `dashboard.html` — the same comparisons in Plotly
- `summary.md` — the two selected designs, with both profile-shift results
- `spur_tooth.png`, `helical_tooth.png` — zero-shift tooth and the contact-stress shift on the same axes

CAD, for the spur and helical minimum-C designs, at zero profile shift. The solid is the AGMA module (the manual module when that module already has a safety factor of at least 2, otherwise the next ISO module that does). Both members are Grade 1 through-hardened steel, 350 HB, with the bore at 0.25 of the reference diameter. The wheel is the opposite hand of the pinion.

Open these in SolidWorks. They are AP214 STEP, millimetres, and the product description carries the material, module, teeth, helix, face width, bore, and center distance:

- `spur_pinion.step`, `spur_gear.step`, `helical_pinion.step`, `helical_gear.step` — zero-shift solids, with the bore
- `spur_pair.step`, `helical_pair.step` — pinion at the origin, gear at the center distance
- `*_opt_pinion.step`, `*_opt_gear.step`, `*_opt_pair.step` — the same designs after the contact-stress profile shift. The center distance is unchanged because `x1 + x2 = 0`
- `*_pinion.stl`, `*_gear.stl`, `*_pair.stl` — the same teeth as a triangle mesh, without the bore
- `*_pinion_stl.step`, `*_gear_stl.step`, `*_pair_stl.step` — those STL meshes sewn into a solid
- `fea/*_pinion.py` and `fea/*_pair.py` — ABAQUS scripts from `gearbox.export`, for an external mesh

## Numbers you still have to supply

python-gearbox does not look up AGMA allowable stresses. Both gears are given the manual Grade-1, 350 HB values:

| Symbol | Value | Role |
|---|---:|---|
| `s_at` (`allowable_bending_stress_number`) | 274.85 MPa | bending safety `S_F` |
| `s_ac` (`allowable_contact_stress_number`) | 977 MPa | contact safety `S_H` |

`Material` also requires ISO `contact_stress_limit` and `bending_stress_limit`. Those fields are filled with the same two numbers so the object can be built. The AGMA functions do not read them.

Other model inputs the manual solver does not use, set in `library_solver/model.py`:

| Input | Value | Why |
|---|---|---|
| `agma_quality_number` | 6 | manual `Q_v`. The library's `K_v` is the ft/min form of the same equation. |
| `quality_grade` | 6 | ISO 1328 class, used for tolerances, not for `K_v` once `Q_v` is set |
| `reliability_factor` | 1.00 | AGMA table, fewer than 1 failure in 100. The manual curve at 0.99 is about 1.002. |
| `surface_roughness` | 6 µm | required on `Gear`. AGMA `C_f` in this library is 1. |
| lubricant | 150 cSt | required on `Transmission`. The AGMA path does not use viscosity. |
| bore | 0.25 × reference diameter | straddle-mounted solid disc, so `K_B` stays 1 |
| bearing span | 3 × face width, offset 0 | straddle mount, `C_pm = 1` |
| face width | 12 × module | same proportion as the manual solver |

Profile shift starts at zero, which is the manual geometry. After the sweep, only the two minimum-center-distance designs are optimized. python-gearbox keeps `x1 + x2 = 0`, so the center distance does not change. It offers two results: `minimum_contact_stress_profile_shifts` (plotted as library-optimized, and written as the `*_opt` STEP files) and `maximum_profile_shifts` (the largest pinion shift, which lowers pinion bending stress). On this ratio both library calls evaluate a tooth whose tip lies inside the base circle and raise. The run then applies the same limits itself (no undercut, tip land at least 0.2 module, contact ratio at least 1.2) and treats that raise as an infeasible shift. On these two designs the contact minimum is that largest pinion shift, so the two columns match. Optimized CSV columns are blank on every other row.

The console prints `N1`, `mn`, `C`, `n_b1`, `n_c1`, `n_min`, `governs` for the manual solution, then the same columns plus `x1_opt` and `n_opt` for the library. The two selected designs follow, with the material, the forces, and both profile-shift objectives. `n_b1` is pinion bending safety, `n_c1` is pinion contact safety, and `n_min` is the smaller of the four checks.

AGMA 2001 returns one bending stress and one contact stress per gear. It does not return a stress along the tooth. A distributed stress plot would need CalculiX, which this run does not call. The wireframe PNGs are the Gmsh meshes of the two selected pinions, the same pinions after the contact-stress shift, and a three-tooth sector of each pair.

## mechanism and the mesh clip

`mechanism.SpurGear(..., agma=True)` builds the zero-shift spur tooth. Diametral pitch is passed as `1 / module`, so the pitch diameter comes out in millimetres. The library does not compute J or I, and it has no profile-shift input, so the shifted STEP files stay the python-gearbox solids. It also has no helical tooth. `outputs/mechanism.md` compares addendum, dedendum, thickness, and backlash with the full-depth tooth, and points at the J and I columns already in `comparison.csv`.

That run also writes:

- `spur_mechanism_pinion.step`, `spur_mechanism_gear.step`, `spur_mechanism_pair.step` — spur solids from the mechanism outline, with the same bore and face as the library mesh
- `spur_mechanism_tooth.png`, `spur_mechanism_mesh.png`, `spur_mechanism_mesh.gif` — one tooth, the meshing pair, and one pinion tooth of rotation
- `spur_pinion_mesh.png`, `spur_pinion_opt_mesh.png`, `spur_pair_mesh.png`, and the helical counterparts — python-gearbox 3D meshes drawn as wireframes. The pair pictures show three teeth of each gear. The `.msh` files are under `outputs/fem_mesh/`
- `mesh.mp4` and `mesh.gif` — Manim scene `FinalMesh` in `animation/mesh_scene.py`: a 3D spur pair, then the same pair at the contact-stress shift, then the 3D helical pair. The outlines come from python-gearbox. The pinion-rotation counter and the size panel stay on screen while the gears turn.
- `gears.mp4` — Manim scene `CleanMesh`: the same helical pair, cropped to the meshing teeth, with no readout. That clip is the GIF at the top of the root README.

Render the scene on its own with `.venv/bin/python -m manim -ql animation/mesh_scene.py FinalMesh`.
