# mechanism spur profile

The selected spur mesh, zero profile shift, from `mechanism.SpurGear` with `agma=True`.
Diametral pitch is `1 / module`, so the library's pitch diameter is the metric `N * mn`.
`mechanism` draws spur teeth only. The helical solids stay the python-gearbox STEP files.
`SpurGear` has no profile-shift argument, and a thicker tooth would need a negative backlash, which it rejects.
The shifted spur STEP files (`spur_opt_*.step`) are still the python-gearbox profiles, x1 = 0.9026, x2 = -0.9026.

A 19-tooth full-depth pinion has its dedendum inside the base circle, so the flank below the base circle is the library's straight undercut line.

| | mechanism pinion | standard full depth |
|---|---:|---:|
| pitch diameter (mm) | 57.000 | 57.000 |
| addendum (mm) | 3.000 | 3.000 |
| dedendum (mm) | 3.750 | 3.750 |
| base radius (mm) | 26.781 | 26.781 |
| circular thickness (mm) | 4.652 | 4.712 |
| backlash (mm) | 0.120 | 0 |

The thickness is shorter than `pi * mn / 2` by half of the AGMA backlash `0.04 * mn` that `agma=True` inserts.
Geometry factors are not a mechanism result. They stay in `comparison.csv`:

| | manual | python-gearbox |
|---|---:|---:|
| J1 | 0.2989 | 0.3813 |
| J2 | 0.3433 | 0.4669 |
| I | 0.1377 | 0.1130 |

Wheel pitch diameter from mechanism: 342.000 mm (114 teeth).
Files: `mechanism/spur_pinion_tooth.txt`, `mechanism/spur_gear_tooth.txt`, `spur_mechanism_tooth.png`, `spur_mechanism_mesh.png`, `spur_mechanism_mesh.gif`, `spur_mechanism_pinion.step`, `spur_mechanism_gear.step`, `spur_mechanism_pair.step`.
