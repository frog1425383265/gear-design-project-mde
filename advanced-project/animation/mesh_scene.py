"""Selected gears in mesh. Edit the fallback below, or let main_advanced write outputs/mesh_parameters.json.

manim-gearbox draws a spur involute. The helical pair is the transverse section:
same tooth counts, transverse module, transverse pressure angle. It is not a 3D helix.
"""

import json
import math
from pathlib import Path

from manim import DOWN, LEFT, RIGHT, FadeIn, FadeOut, Scene, Text, VGroup, Rotate, ValueTracker, linear
from manim_gearbox import Gear

PINION_COLOR = "#C5CDD6"
WHEEL_COLOR = "#E07A3D"
SCALE = 100.0
_PARAMETERS = Path(__file__).resolve().parents[1] / "outputs" / "mesh_parameters.json"

# Used when the json has not been written yet. These are the selected designs.
_FALLBACK = {
    "spur": {
        "teeth_pinion": 19, "teeth_wheel": 114, "module_mm": 3.0, "center_mm": 199.5,
        "helix_deg": 0.0, "n_min": 2.458, "x1": 0.0, "x2": 0.0,
        "x1_opt": 0.9026, "x2_opt": -0.9026, "n_min_opt": 2.994,
    },
    "helical": {
        "teeth_pinion": 13, "teeth_wheel": 78, "module_mm": 2.5, "center_mm": 131.347,
        "helix_deg": 30.0, "n_min": 2.155, "x1": 0.0, "x2": 0.0,
        "x1_opt": 0.5963, "x2_opt": -0.5963, "n_min_opt": 2.356,
    },
}


def load_parameters():
    if not _PARAMETERS.exists():
        return _FALLBACK
    loaded = json.loads(_PARAMETERS.read_text(encoding="utf-8"))
    return {"spur": loaded["spur"], "helical": loaded["helical"]}


class FinalMesh(Scene):
    """Spur pair, then the same pair with the contact-stress shift, then the helical pair."""

    def construct(self):
        spec = load_parameters()
        self.tracker = ValueTracker(0)
        self.add(self._readout())
        spur = spec["spur"]
        self._spin(spur, spur["x1"], spur["x2"], spur["n_min"], "Spur, zero shift")
        self._spin(spur, spur["x1_opt"], spur["x2_opt"], spur["n_min_opt"], "Spur, library-optimized")
        helical = spec["helical"]
        self._spin(helical, helical["x1"], helical["x2"], helical["n_min"], "Helical, transverse view")

    def _readout(self):
        label = Text("pinion rotation  0 deg", font_size=24).to_edge(DOWN)

        def refresh(mob):
            mob.become(
                Text("pinion rotation  %.0f deg" % math.degrees(self.tracker.get_value()), font_size=24).to_edge(DOWN)
            )

        label.add_updater(refresh)
        return label

    def _spin(self, spec, x1, x2, n_min, title):
        pinion = _gear(spec["teeth_pinion"], spec, x1, PINION_COLOR, 4)
        wheel = _gear(spec["teeth_wheel"], spec, x2, WHEEL_COLOR, 3)
        wheel.mesh_to(pinion)
        pair = VGroup(pinion, wheel).scale(1.35).move_to(LEFT * 2.4)
        panel = _panel(spec, title, x1, x2, n_min)
        self.play(FadeIn(pair), FadeIn(panel), run_time=0.5)
        turn = 2.0 * pinion.pitch_angle
        self.play(
            Rotate(pinion, turn, about_point=pinion.get_center(), rate_func=linear),
            Rotate(wheel, -2.0 * wheel.pitch_angle, about_point=wheel.get_center(), rate_func=linear),
            self.tracker.animate(rate_func=linear).set_value(self.tracker.get_value() + turn),
            run_time=3.5,
        )
        self.play(FadeOut(pair), FadeOut(panel), run_time=0.4)


def _gear(teeth, spec, shift, color, points):
    return Gear(
        teeth,
        module=_visual_module(spec),
        alpha=_pressure(spec),
        h_a=1,
        h_f=1.25,
        profile_shift=shift,
        nppc=points,
        stroke_opacity=0,
        fill_opacity=1,
        fill_color=color,
    )


def _visual_module(spec):
    """Manim units. Helical gears use the transverse module so the pitch circles match."""
    module = spec["module_mm"] / SCALE
    helix = spec["helix_deg"]
    if helix:
        module /= math.cos(math.radians(helix))
    return module


def _pressure(spec):
    helix = spec["helix_deg"]
    if not helix:
        return 20.0
    return math.degrees(math.atan(math.tan(math.radians(20.0)) / math.cos(math.radians(helix))))


def _panel(spec, title, x1, x2, n_min):
    lines = [
        title,
        "mn   %.2f mm" % spec["module_mm"],
        "N    %d / %d" % (spec["teeth_pinion"], spec["teeth_wheel"]),
        "C    %.2f mm" % spec["center_mm"],
        "x1  %+.3f   x2  %+.3f" % (x1, x2),
        "n_min  %.3f" % n_min,
        "n_opt  %.3f" % spec["n_min_opt"],
        "helix  %.0f deg" % spec["helix_deg"],
    ]
    if spec["helix_deg"]:
        lines.append("transverse section, not a 3D helix")
    rows = [Text(line, font_size=26) for line in lines]
    panel = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    panel.to_edge(RIGHT, buff=0.35)
    return panel
