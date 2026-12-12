"""Selected gears spinning in 3D. Outlines are python-gearbox tooth profiles.

Edit the fallback below, or let main_advanced write outputs/mesh_parameters.json.
The helical pair is twisted along the face. manim-gearbox is not used here: it draws a flat spur.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    FadeIn,
    FadeOut,
    Rotate,
    Surface,
    Text,
    ThreeDScene,
    ValueTracker,
    VGroup,
    linear,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import loader.manual  # must run before python-gearbox is imported
from cad.solids import gear_outline
from library_solver.model import build_transmission, homework_duty

PINION_COLOR = "#C5CDD6"
WHEEL_COLOR = "#E07A3D"
PINION_EDGE = "#8E99A4"
WHEEL_EDGE = "#A3562A"
SCALE = 62.0
SHIFT_X = -1.15
PINION_POINTS = 8
WHEEL_POINTS = 5
_PARAMETERS = ROOT / "outputs" / "mesh_parameters.json"

# Used when the json has not been written yet. These are the selected designs.
_FALLBACK = {
    "spur": {
        "teeth_pinion": 19, "teeth_wheel": 114, "module_mm": 3.0, "center_mm": 199.5,
        "face_mm": 36.0, "helix_deg": 0.0, "n_min": 2.458, "x1": 0.0, "x2": 0.0,
        "x1_opt": 0.9026, "x2_opt": -0.9026, "n_min_opt": 2.994,
    },
    "helical": {
        "teeth_pinion": 13, "teeth_wheel": 78, "module_mm": 2.5, "center_mm": 131.347,
        "face_mm": 30.0, "helix_deg": 30.0, "n_min": 2.155, "x1": 0.0, "x2": 0.0,
        "x1_opt": 0.5963, "x2_opt": -0.5963, "n_min_opt": 2.356,
    },
}


def load_parameters():
    loaded = _FALLBACK
    if _PARAMETERS.exists():
        loaded = json.loads(_PARAMETERS.read_text(encoding="utf-8"))
    merged = {}
    for key in ("spur", "helical"):
        row = dict(_FALLBACK[key])
        row.update(loaded[key])
        merged[key] = row
    return merged


class FinalMesh(ThreeDScene):
    """Spur pair, then the same pair with the contact-stress shift, then the helical pair."""

    def construct(self):
        self.set_camera_orientation(phi=72 * DEGREES, theta=-38 * DEGREES, zoom=1.22)
        spec = load_parameters()
        self.tracker = ValueTracker(0)
        self.add_fixed_in_frame_mobjects(self._readout())
        spur = spec["spur"]
        self._spin(spur, spur["x1"], spur["x2"], spur["n_min"], "Spur, zero shift")
        self._spin(spur, spur["x1_opt"], spur["x2_opt"], spur["n_min_opt"], "Spur, library-optimized")
        helical = spec["helical"]
        self._spin(helical, helical["x1"], helical["x2"], helical["n_min"], "Helical, 30 deg")

    def _readout(self):
        return _live_label(self.tracker)

    def _spin(self, spec, x1, x2, n_min, title):
        self.tracker.set_value(0)
        pair, pinion_axis, wheel_axis = _pair(spec, x1, x2)
        panel = _panel(spec, title, x1, x2, n_min)
        self.add_fixed_in_frame_mobjects(panel)
        self.play(FadeIn(pair), FadeIn(panel), run_time=0.5)
        turn = 4.0 * math.pi / spec["teeth_pinion"]
        wheel_turn = -turn * spec["teeth_pinion"] / spec["teeth_wheel"]
        self.play(
            Rotate(pair[0], turn, axis=OUT_AXIS, about_point=pinion_axis, rate_func=linear),
            Rotate(pair[1], wheel_turn, axis=OUT_AXIS, about_point=wheel_axis, rate_func=linear),
            self.tracker.animate(rate_func=linear).set_value(turn),
            run_time=3.5,
        )
        self.play(FadeOut(pair), FadeOut(panel), run_time=0.4)
        self.remove_fixed_in_frame_mobjects(panel)


OUT_AXIS = np.array([0.0, 0.0, 1.0])


def _angle_line(degrees):
    # Two digits on every frame, so the glyph count never changes. A width change
    # is what made ``become`` drop the stem of ``i``.
    return "pinion rotation %02.0f deg" % degrees


def _live_label(tracker):
    """Copy glyph points onto the same text object.

    ``become`` resamples the family and the stem of ``i`` disappears after a few
    frames. New submobjects would also leave the fixed-in-frame set.
    """
    label = Text(_angle_line(0), font_size=24).to_edge(DOWN)

    def refresh(mob):
        fresh = Text(_angle_line(math.degrees(tracker.get_value())), font_size=24).to_edge(DOWN)
        old_family = mob.get_family()
        new_family = fresh.get_family()
        if len(old_family) != len(new_family):
            return
        for old, new in zip(old_family, new_family):
            old.points = np.array(new.points)

    label.add_updater(refresh)
    return label


def _pair(spec, x1, x2):
    """Pinion and wheel solids, each already phased so a pinion tooth meets a wheel space."""
    transmission = build_transmission(
        homework_duty(),
        spec["teeth_pinion"],
        spec["teeth_wheel"],
        spec["module_mm"],
        spec["helix_deg"],
        x1,
        x2,
    )
    pinion = transmission.pinion
    wheel = transmission.wheel
    pinion_outline = gear_outline(pinion, PINION_POINTS)
    wheel_outline = gear_outline(wheel, WHEEL_POINTS)
    pinion_x, wheel_x = _origins(pinion_outline, wheel_outline, spec["center_mm"])
    pinion_body = _solid(pinion_outline, pinion, 1.0, -math.pi / 2.0, pinion_x, PINION_COLOR, PINION_EDGE)
    wheel_body = _solid(
        wheel_outline, wheel, -1.0, math.pi / 2.0 - math.pi / wheel.number_of_teeth,
        wheel_x, WHEEL_COLOR, WHEEL_EDGE,
    )
    return (
        VGroup(pinion_body, wheel_body),
        _axis_point(pinion_x),
        _axis_point(wheel_x),
    )


def _origins(pinion_outline, wheel_outline, center_mm):
    """Shift the pair so the tooth tips, not the pitch point, sit on the camera origin."""
    pinion_tip = max(math.hypot(x, y) for x, y in pinion_outline)
    wheel_tip = max(math.hypot(x, y) for x, y in wheel_outline)
    mid = (-pinion_tip + center_mm + wheel_tip) / 2.0
    return -mid, center_mm - mid


def _axis_point(origin_mm):
    return np.array([origin_mm / SCALE + SHIFT_X, 0.0, 0.0])


def _solid(outline, gear, helix_sign, placement, origin_mm, color, edge):
    face = gear.face_width
    radius = gear.reference_diameter / 2.0
    twist = helix_sign * face * math.tan(math.radians(gear.helix_angle)) / radius
    bore = gear.shaft_diameter / 2.0
    count = len(outline)
    slices = 6 if abs(gear.helix_angle) > 1.0e-9 else 3
    side = _surface(
        _side_func(outline, twist, placement, origin_mm, face), count, slices, color, edge, 0.7,
    )
    bottom = _surface(
        _cap_func(outline, twist, placement, origin_mm, face, bore, 0.0), count, 1, color, edge, 0.0,
    )
    top = _surface(
        _cap_func(outline, twist, placement, origin_mm, face, bore, 1.0), count, 1, color, edge, 0.0,
    )
    return VGroup(side, bottom, top)


def _surface(func, nu, nv, color, edge, stroke_width):
    return Surface(
        func,
        u_range=(0, nu),
        v_range=(0, 1),
        resolution=(nu, nv),
        fill_color=color,
        fill_opacity=1,
        checkerboard_colors=False,
        stroke_color=edge,
        stroke_width=stroke_width,
        should_make_jagged=True,
    )


def _side_func(outline, twist, placement, origin_mm, face):
    def func(u, v):
        x_coord, y_coord = _sample(outline, u)
        return _placed(x_coord, y_coord, v, twist, placement, origin_mm, face)

    return func


def _cap_func(outline, twist, placement, origin_mm, face, bore, z_frac):
    def func(u, v):
        x_coord, y_coord = _sample(outline, u)
        direction = math.atan2(y_coord, x_coord)
        base_x = bore * math.cos(direction)
        base_y = bore * math.sin(direction)
        return _placed(
            base_x + (x_coord - base_x) * v,
            base_y + (y_coord - base_y) * v,
            z_frac, twist, placement, origin_mm, face,
        )

    return func


def _placed(x_coord, y_coord, z_frac, twist, placement, origin_mm, face):
    angle = twist * z_frac + placement
    cosine, sine = math.cos(angle), math.sin(angle)
    return np.array([
        (x_coord * cosine - y_coord * sine + origin_mm) / SCALE + SHIFT_X,
        (x_coord * sine + y_coord * cosine) / SCALE,
        (z_frac - 0.5) * face / SCALE,
    ])


def _sample(outline, u):
    count = len(outline)
    position = float(u) % count
    index = int(math.floor(position)) % count
    fraction = position - math.floor(position)
    if fraction < 1.0e-8:
        return outline[index]
    nxt = outline[(index + 1) % count]
    x0, y0 = outline[index]
    return (x0 + (nxt[0] - x0) * fraction, y0 + (nxt[1] - y0) * fraction)


def _panel(spec, title, x1, x2, n_min):
    face = spec.get("face_mm", 12.0 * spec["module_mm"])
    lines = [
        title,
        "mn   %.2f mm" % spec["module_mm"],
        "N    %d / %d" % (spec["teeth_pinion"], spec["teeth_wheel"]),
        "C    %.2f mm" % spec["center_mm"],
        "b    %.0f mm" % face,
        "x1  %+.3f   x2  %+.3f" % (x1, x2),
        "n_min  %.3f" % n_min,
        "helix  %.0f deg" % spec["helix_deg"],
    ]
    rows = [Text(line, font_size=24) for line in lines]
    panel = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    panel.to_edge(RIGHT, buff=0.28)
    return panel
