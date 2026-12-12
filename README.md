# Gear design

Two solvers for the same reducer: 3 kW, 3000 rpm to 500 rpm, ratio 6, safety factor 2.

- `manual-solution/` — hand-written AGMA sizing. Run `main.py` from that directory. See its README for the printed columns.
- `advanced-project/` — the same meshes rated with python-gearbox (AGMA 2001-D04), STEP models, a mechanism spur profile, and a Manim mesh clip. Run `main_advanced.py` from that directory.

Each directory has its own README. The manual solver uses the `.venv` at this root.
