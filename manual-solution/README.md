# Single-stage gearbox sizing (AGMA + Dourali module)

Hand-written sizing for Machine Elements Design II, homework 3. One reduction, ratio 6
(3000 rpm to 500 rpm), 3 kW. Spur and helical. This directory is the manual solution.
The python-gearbox comparison and the STEP models are in `../advanced-project`.

## Run

From this directory. The repository virtualenv is one level up.

```bash
../.venv/bin/python main.py
../.venv/bin/python -m pytest
```

A fresh environment in this directory works the same way: `python3 -m venv .venv`, then `pip install -r requirements.txt`.

`main.py` writes `outputs/sweep.csv` and three plots: center distance, module,
and the minimum safety factor against pinion tooth count.

## Printed columns

| Column | Meaning |
| --- | --- |
| N1 | pinion tooth count |
| mn | normal module, mm |
| C | center distance, mm |
| n_b1 | pinion bending safety factor |
| n_c1 | pinion contact safety factor |
| n_min | smaller safety factor of the four bending and contact checks |
| governs | which of those checks sets n_min |
| psi | helix angle, degrees. Spur is 0. |

## What the iteration does

1. Freeze Kv and KH at a trial normal module (both depend on size and speed).
2. Solve the AGMA bending and contact equations for the module. That closed form
   is the rearrangement written in the lecture notes. Face width is
   `b = 12 * m_n`. The helical case keeps the normal module and multiplies by
   `cos(helix)^2`.
3. Take the larger of pinion bending, gear bending, and contact.
4. Repeat until the trial module and the solved module agree.
5. Raise the module to the next ISO 54 first-choice value and recompute the
   stresses. Step up again if either safety factor is still under 2.

Center distance is `C = m_t * (N1 + N2) / 2`, with `m_t = m_n / cos(helix)`.

## Choices (the assignment leaves these open)

| Item | Value |
| --- | --- |
| Pressure angle | 20° full depth |
| Helix | 30° (spur is the same solver at 0°) |
| Material | Grade 1 through-hardened, 350 HB, both gears |
| St, Sc | `0.533 HB + 88.3` MPa, `2.22 HB + 200` MPa |
| Life | 10 years, 250 days, 8 h/day |
| Overload Ko | 1.25 (uniform source, moderate shock) |
| Quality Qv | 6, commercial enclosed |
| Size Ks, rim KB | 1 |
| Reliability | 0.99 |
| ZE | 191 sqrt(MPa), steel on steel |
| Mounting | uncrowned, straddle-mounted, Ce = 1 |

Bending geometry factor J is generated from a 20° rack (tip radius 0.38 module).
For 16 teeth on 48 it comes out at 0.28, next to the chart value 0.27 used in
the worked example. Helical J uses the virtual tooth count `N / cos^3(psi)`.

## Worked example check

With the factors printed on the worked example (7.5 kW, 16/48, Ko = 1.25,
Kv = 1.45, KH = 1.1704, J = 0.27, SF = 2.5, YN = 0.9), the bending rearrangement
returns **3.67 mm**. Forward AGMA stress at that module equals the allowable.
The red 7.22 mm on the same slide does not satisfy that stress equation, so the
code follows the equation.

Kv and KH inside a real design are recomputed from the slide formulas, including
the `+0.0125 F` term in C_pf. The example's handwritten C_pf = 0.0249 leaves
that term out.

# Function Reference

| Function | File | Calculates | Equation |
|----------|------|------------|----------|
| `module_from_bending` | `gearbox/dourali.py` | Required normal module from bending | \( m_n = \sqrt[3]{ \dfrac{2T}{\alpha N_1}\cos^2\psi \cdot K_o K_v K_s \cdot \dfrac{K_H K_B}{Y_J} \cdot \dfrac{\text{SF}}{S_t} \cdot \dfrac{Y_\theta Y_Z}{Y_N} } \) |
| `module_from_contact` | `gearbox/dourali.py` | Required normal module from pitting | \( m_n = \sqrt[3]{ \dfrac{2T}{\alpha N_1^2}\cos^2\psi \cdot K_o K_v K_s K_H \cdot \dfrac{Z_R}{Z_I} \cdot Z_E^2 \cdot \left( \dfrac{\text{SF}}{S_c}\cdot\dfrac{Y_\theta Y_Z}{Z_N Z_W} \right)^2 } \) |
| `_cube_root` | `gearbox/dourali.py` | Cube root | \( \sqrt[3]{\text{value}} \) |
| `bending_stress` | `gearbox/dourali.py` | Bending stress | \( \sigma_b = W_t \cdot K_o K_v K_s \cdot \dfrac{K_H K_B}{b \cdot m_t \cdot Y_J} \) |
| `contact_stress` | `gearbox/dourali.py` | Contact stress | \( \sigma_c = Z_E \sqrt{ W_t \cdot K_o K_v K_s K_H \cdot \dfrac{Z_R}{d \cdot b \cdot Z_I} } \) |
| `bending_safety` | `gearbox/dourali.py` | Bending safety factor | \( n_b = \dfrac{S_t \cdot Y_N}{Y_\theta \cdot Y_Z \cdot \sigma_b} \) |
| `contact_safety` | `gearbox/dourali.py` | Contact safety factor | \( n_c = \dfrac{S_c \cdot Z_N \cdot Z_W}{Y_\theta \cdot Y_Z \cdot \sigma_c} \) |
| `dynamic_factor` | `gearbox/factors.py` | Dynamic factor \( K_v \) | \( K_v = \left( \dfrac{A + \sqrt{200\,v}}{A} \right)^B \), \( B=0.25(12-Q_v)^{2/3} \), \( A=50+56(1-B) \) |
| `load_distribution_factor` | `gearbox/factors.py` | Load distribution factor \( K_m \) | \( K_m = 1 + C_{mc}(C_{pf}C_{pm} + C_{ma}C_e) \) |
| `mesh_alignment_factor` | `gearbox/factors.py` | Mesh alignment factor \( C_{ma} \) | \( C_{ma} = A + B F + C F^2 \) |
| `bending_cycle_factor` | `gearbox/factors.py` | Bending life factor \( Y_N \) | \( Y_N = 6.1514\,N^{-0.1192} \) (N < 3e6) or \( 1.3558\,N^{-0.0178} \) |
| `contact_cycle_factor` | `gearbox/factors.py` | Contact life factor \( Z_N \) | \( Z_N = 2.466\,N^{-0.056} \) (N ≤ 1e7) or \( 1.4488\,N^{-0.023} \) |
| `reliability_factor` | `gearbox/factors.py` | Reliability factor \( K_R \) | \( K_R = 0.658 - 0.0759\ln(1-R) \) (R < 0.99) or \( 0.50 - 0.109\ln(1-R) \) |
| `grade1_strengths` | `gearbox/factors.py` | Allowable stresses \( S_t \), \( S_c \) | \( S_t = 0.533\cdot\text{HB} + 88.3 \), \( S_c = 2.22\cdot\text{HB} + 200 \) |
| `contact_geometry_factor` | `gearbox/geometry.py` | Geometry factor \( I \) | \( I = \dfrac{\cos\phi_t\sin\phi_t}{2\,m_N}\cdot\dfrac{m_G}{m_G+1} \) |
| `bending_geometry_factor` | `gearbox/geometry.py` | Geometry factor \( J \) | \( J = 1/(Y_F\cdot Y_S) \) |
| `center_distance` | `gearbox/geometry.py` | Center distance | \( C = m_t(N_1+N_2)/2 \) |
| `transverse_module` | `gearbox/geometry.py` | Transverse module | \( m_t = m_n/\cos\psi \) |
| `iterate_module` | `gearbox/design.py` | Converged required module | Fixed-point iteration of the two module equations |
| `design_mesh` | `gearbox/design.py` | Final design | Iterate → next ISO module → recheck until both SF ≥ 2 |
