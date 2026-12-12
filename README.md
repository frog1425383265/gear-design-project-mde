# Gear design

![Spur pair in mesh](outputs/showcase/spur.gif)

Spur, 19 / 114 teeth, module 3 mm, center 199.5 mm.

![Spur pair after the contact-stress shift](outputs/showcase/spur-optimized.gif)

Same spur pair, pinion shift +0.903, safety factor 2.99.

![Helical pair in mesh](outputs/showcase/helical.gif)

Helical 30°, transverse view, 13 / 78 teeth, module 2.5 mm, center 131.3 mm.

![Mechanism spur mesh](outputs/showcase/mechanism-mesh.gif)

Mechanism tooth profile, one pinion tooth of rotation.

## Charts

![Center distance against pinion teeth](outputs/showcase/center_distance.png)

Center distance against pinion teeth.

![Minimum safety factor against pinion teeth](outputs/showcase/safety_factor.png)

Minimum safety factor. Required value is 2.

![Module against pinion teeth](outputs/showcase/module.png)

Normal module from the manual sweep.

![Bending and contact safety at the two selected designs](outputs/showcase/safety_breakdown.png)

Bending and contact safety at the two selected designs.

![Bending and contact stress at the two selected designs](outputs/showcase/stress.png)

Pinion bending stress and contact stress.

## Selected designs

3 kW, 3000 rpm to 500 rpm. Grade 1 steel, 350 HB.

### Spur

| | manual | library | library-optimized |
|---|---:|---:|---:|
| N1 | 19 | 19 | 19 |
| mn (mm) | 2.50 | 3.00 | 3.00 |
| C (mm) | 166.250 | 199.500 | 199.500 |
| x1 | 0 | 0 | 0.9026 |
| x2 | 0 | 0 | −0.9026 |
| sigma_b1 (MPa) | 40.13 | 18.83 | 12.96 |
| sigma_c (MPa) | 408.88 | 347.12 | 285.02 |
| n_min | 2.083 | 2.458 | 2.994 |
| governs | contact | contact | contact |

### Helical

| | manual | library | library-optimized |
|---|---:|---:|---:|
| N1 | 13 | 13 | 13 |
| mn (mm) | 2.50 | 2.50 | 2.50 |
| C (mm) | 131.347 | 131.347 | 131.347 |
| x1 | 0 | 0 | 0.5963 |
| x2 | 0 | 0 | −0.5963 |
| sigma_b1 (MPa) | 40.65 | 28.68 | 23.90 |
| sigma_c (MPa) | 404.34 | 395.89 | 362.22 |
| n_min | 2.106 | 2.155 | 2.356 |
| governs | contact | contact | contact |
