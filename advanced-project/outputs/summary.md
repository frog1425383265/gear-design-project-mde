# Gearbox summary

Grade 1 through-hardened steel, 350 HB. s_at = 274.85 MPa, s_ac = 977.00 MPa.
Duty 3 kW, pinion 3000 rpm, safety factor 2, pressure angle 20 deg, face = 12 x module.

Profile shift is applied only to the minimum-center-distance design of each case.
The shift sum stays zero, so the center distance does not change.
library-optimized is the shift that minimises AGMA contact stress, because contact governs.
The max pinion shift column is the largest pinion shift the tooth limits allow. On these two designs it matches library-optimized.
Other tooth counts leave the optimized columns blank.

## Spur

| | manual | library | library-optimized | max pinion shift |
|---|---:|---:|---:|---:|
| N1 | 19 | 19 | 19 | 19 |
| mn (mm) | 2.50 | 3.00 | 3.00 | 3.00 |
| C (mm) | 166.250 | 199.500 | 199.500 | 199.500 |
| x1 | 0 | 0 | 0.9026 | 0.9026 |
| x2 | 0 | 0 | -0.9026 | -0.9026 |
| sigma_b1 (MPa) | 40.13 | 18.83 | 12.96 | 12.96 |
| sigma_c (MPa) | 408.88 | 347.12 | 285.02 | 285.02 |
| n_b1 | 6.264 | 13.379 | 19.438 | 19.438 |
| n_c1 | 2.083 | 2.458 | 2.994 | 2.994 |
| n_min | 2.083 | 2.458 | 2.994 | 2.994 |
| governs | contact_pinion | contact_pinion | contact_pinion | contact_pinion |

STEP for the library mesh: `spur_pinion.step`, `spur_gear.step`, `spur_pair.step`.
STEP for the contact-stress shift: `spur_opt_pinion.step`, `spur_opt_gear.step`, `spur_opt_pair.step`.

## Helical

| | manual | library | library-optimized | max pinion shift |
|---|---:|---:|---:|---:|
| N1 | 13 | 13 | 13 | 13 |
| mn (mm) | 2.50 | 2.50 | 2.50 | 2.50 |
| C (mm) | 131.347 | 131.347 | 131.347 | 131.347 |
| x1 | 0 | 0 | 0.5963 | 0.5963 |
| x2 | 0 | 0 | -0.5963 | -0.5963 |
| sigma_b1 (MPa) | 40.65 | 28.68 | 23.90 | 23.90 |
| sigma_c (MPa) | 404.34 | 395.89 | 362.22 | 362.22 |
| n_b1 | 6.184 | 8.784 | 10.538 | 10.538 |
| n_c1 | 2.106 | 2.155 | 2.356 | 2.356 |
| n_min | 2.106 | 2.155 | 2.356 | 2.356 |
| governs | contact_pinion | contact_pinion | contact_pinion | contact_pinion |

STEP for the library mesh: `helical_pinion.step`, `helical_gear.step`, `helical_pair.step`.
STEP for the contact-stress shift: `helical_opt_pinion.step`, `helical_opt_gear.step`, `helical_opt_pair.step`.


mechanism spur profile: see `mechanism.md`. The shifted STEP files are unchanged.
