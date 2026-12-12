"""Matplotlib figures and one Plotly dashboard for the two solvers."""

from pathlib import Path

import loader.manual  # must run before python-gearbox is imported

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots

_COLORS = {"spur": "#1f77b4", "helical": "#ff7f0e"}


def _split(rows):
    return [row for row in rows if row["case"] == "spur"], [row for row in rows if row["case"] == "helical"]


def _series(rows, key):
    return [row["N1"] for row in rows], [float(row[key]) for row in rows]


def write_static_plots(folder, rows, chosen):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    _distance(folder / "center_distance.png", rows)
    _safety(folder / "safety_factor.png", rows)
    _bars(folder / "safety_breakdown.png", chosen)
    _stress(folder / "stress.png", chosen)
    return folder


def _optimized(group, key):
    teeth, values = [], []
    for row in group:
        if row[key] == "":
            continue
        teeth.append(row["N1"])
        values.append(float(row[key]))
    return teeth, values


def _distance(path, rows):
    figure, axis = plt.subplots(figsize=(8, 5))
    for case, name in (("spur", "Spur"), ("helical", "Helical")):
        group = [row for row in rows if row["case"] == case]
        teeth, manual = _series(group, "C_manual")
        _, library = _series(group, "C_library")
        color = _COLORS[case]
        axis.plot(teeth, manual, color=color, marker="o", label="%s manual" % name)
        axis.plot(teeth, library, color=color, linestyle="--", marker="x", label="%s library" % name)
        mark_n, mark_c = _optimized(group, "C_opt")
        axis.plot(mark_n, mark_c, color=color, linestyle="none", marker="*", markersize=14, label="%s library-optimized" % name)
    axis.set_xlabel("Pinion teeth N1")
    axis.set_ylabel("Center distance C (mm)")
    axis.set_title("Center distance")
    axis.grid(True, alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def _safety(path, rows):
    figure, axis = plt.subplots(figsize=(8, 5))
    for case, name in (("spur", "Spur"), ("helical", "Helical")):
        group = [row for row in rows if row["case"] == case]
        teeth, manual = _series(group, "n_min_manual")
        _, library = _series(group, "n_min_library")
        color = _COLORS[case]
        axis.plot(teeth, manual, color=color, marker="o", label="%s manual" % name)
        axis.plot(teeth, library, color=color, linestyle="--", marker="x", label="%s library" % name)
        mark_n, mark_s = _optimized(group, "n_min_opt")
        axis.plot(mark_n, mark_s, color=color, linestyle="none", marker="*", markersize=14, label="%s library-optimized" % name)
    axis.axhline(2.0, color="k", linestyle=":", label="Required n = 2")
    axis.set_xlabel("Pinion teeth N1")
    axis.set_ylabel("Minimum safety factor")
    axis.set_title("Minimum safety factor")
    axis.grid(True, alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def _grouped(axis, labels, series):
    positions = list(range(len(labels)))
    count = len(series)
    width = 0.8 / count
    for index, (values, label) in enumerate(series):
        offset = (index - (count - 1) / 2.0) * width
        axis.bar([position + offset for position in positions], values, width, label=label)
    axis.set_xticks(positions)
    axis.set_xticklabels(labels)


def _bars(path, chosen):
    figure, axis = plt.subplots(figsize=(8, 5))
    labels = ["%s N1=%s" % (row["case"], row["N1"]) for row in chosen]
    _grouped(axis, labels, (
        ([row["n_b1_manual"] for row in chosen], "manual bending"),
        ([row["n_b1_library"] for row in chosen], "library bending"),
        ([float(row["n_b1_opt"]) for row in chosen], "library-optimized bending"),
        ([row["n_c1_manual"] for row in chosen], "manual contact"),
        ([row["n_c1_library"] for row in chosen], "library contact"),
        ([float(row["n_c1_opt"]) for row in chosen], "library-optimized contact"),
    ))
    axis.axhline(2.0, color="k", linestyle=":")
    axis.set_ylabel("Pinion safety factor")
    axis.set_title("Bending and contact safety at the minimum-C designs")
    axis.legend(fontsize=8)
    axis.grid(True, axis="y", alpha=0.4)
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def _stress(path, chosen):
    figure, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    labels = ["%s N1=%s" % (row["case"], row["N1"]) for row in chosen]
    panels = (
        (axes[0], "sigma_b1", "Pinion bending stress (MPa)"),
        (axes[1], "sigma_c", "Contact stress (MPa)"),
    )
    for axis, key, title in panels:
        _grouped(axis, labels, (
            ([row[key + "_manual"] for row in chosen], "manual"),
            ([row[key + "_library"] for row in chosen], "library"),
            ([float(row[key + "_opt"]) for row in chosen], "library-optimized"),
        ))
        axis.set_title(title)
        axis.grid(True, axis="y", alpha=0.4)
    axes[0].legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def write_dashboard(path, rows, chosen):
    """Interactive Plotly page with the same three comparisons."""
    figure = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Center distance",
            "Minimum safety factor",
            "Pinion safety at the chosen meshes",
            "Stress at the chosen meshes",
        ),
    )
    for case, name in (("spur", "Spur"), ("helical", "Helical")):
        group = [row for row in rows if row["case"] == case]
        teeth = [row["N1"] for row in group]
        color = _COLORS[case]
        opted = [row for row in group if row["C_opt"] != ""]
        figure.add_trace(go.Scatter(x=teeth, y=[row["C_manual"] for row in group], name="%s manual" % name, line=dict(color=color), legendgroup=case), row=1, col=1)
        figure.add_trace(go.Scatter(x=teeth, y=[row["C_library"] for row in group], name="%s library" % name, line=dict(color=color, dash="dash"), legendgroup=case), row=1, col=1)
        figure.add_trace(go.Scatter(x=[row["N1"] for row in opted], y=[row["C_opt"] for row in opted], name="%s library-optimized" % name, mode="markers", marker=dict(symbol="star", size=14, color=color), legendgroup=case), row=1, col=1)
        figure.add_trace(go.Scatter(x=teeth, y=[row["n_min_manual"] for row in group], name="%s manual n" % name, line=dict(color=color), legendgroup=case, showlegend=False), row=1, col=2)
        figure.add_trace(go.Scatter(x=teeth, y=[row["n_min_library"] for row in group], name="%s library n" % name, line=dict(color=color, dash="dash"), legendgroup=case, showlegend=False), row=1, col=2)
        figure.add_trace(go.Scatter(x=[row["N1"] for row in opted], y=[row["n_min_opt"] for row in opted], name="%s library-optimized n" % name, mode="markers", marker=dict(symbol="star", size=14, color=color), legendgroup=case, showlegend=False), row=1, col=2)
    labels = ["%s N1=%s" % (row["case"], row["N1"]) for row in chosen]
    figure.add_trace(go.Bar(x=labels, y=[row["n_b1_manual"] for row in chosen], name="manual bending"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[row["n_b1_library"] for row in chosen], name="library bending"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[float(row["n_b1_opt"]) for row in chosen], name="library-optimized bending"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[row["n_c1_manual"] for row in chosen], name="manual contact"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[row["n_c1_library"] for row in chosen], name="library contact"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[float(row["n_c1_opt"]) for row in chosen], name="library-optimized contact"), row=2, col=1)
    figure.add_trace(go.Bar(x=labels, y=[row["sigma_c_manual"] for row in chosen], name="manual contact stress"), row=2, col=2)
    figure.add_trace(go.Bar(x=labels, y=[row["sigma_c_library"] for row in chosen], name="library contact stress"), row=2, col=2)
    figure.add_trace(go.Bar(x=labels, y=[float(row["sigma_c_opt"]) for row in chosen], name="library-optimized contact stress"), row=2, col=2)
    figure.add_trace(go.Bar(x=labels, y=[row["sigma_b1_manual"] for row in chosen], name="manual bending stress"), row=2, col=2)
    figure.add_trace(go.Bar(x=labels, y=[row["sigma_b1_library"] for row in chosen], name="library bending stress"), row=2, col=2)
    figure.add_trace(go.Bar(x=labels, y=[float(row["sigma_b1_opt"]) for row in chosen], name="library-optimized bending stress"), row=2, col=2)
    figure.update_layout(title="manual, library, and library-optimized", height=800, barmode="group")
    figure.update_yaxes(title_text="C (mm)", row=1, col=1)
    figure.update_yaxes(title_text="n_min", row=1, col=2)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.write_html(str(path), include_plotlyjs="cdn")
    return path


def _tooth_xy(gear):
    from gearbox.profile import ToothProfile

    half = ToothProfile(gear).formcoords
    xs = [point[0] for point in half] + [-point[0] for point in reversed(half[:-1])]
    ys = [point[1] for point in half] + [point[1] for point in reversed(half[:-1])]
    return xs, ys


def write_tooth(path, gear, optimized=None):
    """Transverse tooth. AGMA returns one stress, not a distribution along the flank."""
    figure, axis = plt.subplots(figsize=(6, 6))
    xs, ys = _tooth_xy(gear)
    axis.plot(xs, ys, color="#1f77b4", label="library")
    if optimized is not None:
        xs, ys = _tooth_xy(optimized)
        axis.plot(xs, ys, color="#d62728", label="library-optimized")
        axis.legend()
    axis.set_aspect("equal")
    axis.set_xlabel("x (mm)")
    axis.set_ylabel("y (mm)")
    axis.set_title("Tooth form, N=%d, mn=%.2f mm, helix=%.0f deg" % (gear.number_of_teeth, gear.module, gear.helix_angle))
    axis.grid(True, alpha=0.4)
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return path
