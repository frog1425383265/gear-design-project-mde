"""Still and spinning view of one spur pair, drawn from mechanism coordinates."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter

from mechanism_integration.profiles import gear_polygon


def save_tooth_plot(gear, path):
    """The library's own single-tooth figure."""
    figure, _axis = gear.plot(grid=True)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return path


def save_mesh_still(pinion, wheel, center_mm, path):
    """Pinion tooth facing the wheel, wheel space facing the pinion."""
    pinion_xy = _turn(gear_polygon(pinion), -math.pi / 2.0, 0.0)
    wheel_xy = _turn(gear_polygon(wheel), math.pi / 2.0 - math.pi / wheel.N, center_mm)
    figure, axis = _frame(pinion_xy, wheel_xy, center_mm)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return path


def save_mesh_gif(pinion, wheel, center_mm, path, frames=24):
    """One pinion tooth pitch. The wheel turns backward by ``N1 / N2`` of that angle."""
    pinion_poly = gear_polygon(pinion)
    wheel_poly = gear_polygon(wheel)
    step = 2.0 * math.pi / pinion.N / frames
    figure, axis = plt.subplots(figsize=(8, 4.2))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = PillowWriter(fps=12)
    with writer.saving(figure, str(path), dpi=80):
        for index in range(frames):
            axis.clear()
            angle = index * step
            _draw(axis, _turn(pinion_poly, -math.pi / 2.0 + angle, 0.0), "#4C78A8")
            wheel_angle = math.pi / 2.0 - math.pi / wheel.N - angle * pinion.N / wheel.N
            _draw(axis, _turn(wheel_poly, wheel_angle, center_mm), "#F58518")
            _dress(axis, center_mm)
            writer.grab_frame()
    plt.close(figure)
    return path


def _frame(pinion_xy, wheel_xy, center_mm):
    figure, axis = plt.subplots(figsize=(8, 4.2))
    _draw(axis, pinion_xy, "#4C78A8")
    _draw(axis, wheel_xy, "#F58518")
    _dress(axis, center_mm)
    return figure, axis


def _draw(axis, points, color):
    axis.fill(*zip(*points), facecolor=color, edgecolor="black", linewidth=0.2)


def _dress(axis, center_mm):
    axis.set_aspect("equal")
    axis.set_xlabel("x (mm)")
    axis.set_ylabel("y (mm)")
    axis.set_title("Spur mesh from mechanism, C = %.1f mm" % center_mm)
    axis.grid(True, alpha=0.3)


def _turn(points, angle, shift_x):
    cosine, sine = math.cos(angle), math.sin(angle)
    return [(x * cosine - y * sine + shift_x, x * sine + y * cosine) for x, y in points]
