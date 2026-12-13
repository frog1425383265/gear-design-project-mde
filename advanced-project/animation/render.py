"""Write the scene parameters and render the Manim clips."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render_mesh(folder, selections):
    """Render ``animation/mesh_scene.py``. Returns the MP4 path."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    payload = {item["name"]: _spec(item) for item in selections}
    (folder / "mesh_parameters.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    media = folder / "manim"
    subprocess.run(
        [
            sys.executable, "-m", "manim", "-ql",
            "--media_dir", str(media),
            "--output_file", "mesh.mp4",
            "animation/mesh_scene.py", "FinalMesh",
        ],
        cwd=ROOT,
        check=True,
    )
    mp4 = _newest(media, "*.mp4")
    destination = folder / "mesh.mp4"
    shutil.copyfile(mp4, destination)
    _gif(destination, folder / "mesh.gif")
    return destination


def _spec(item):
    library = item["library"]
    contact = item["contact"]
    pinion = library.transmission.pinion
    wheel = library.transmission.wheel
    return {
        "teeth_pinion": pinion.number_of_teeth,
        "teeth_wheel": wheel.number_of_teeth,
        "module_mm": library.module_mm,
        "center_mm": library.center_mm,
        "face_mm": library.face_mm,
        "helix_deg": pinion.helix_angle,
        "n_min": library.n_min,
        "x1": library.pinion_shift,
        "x2": library.wheel_shift,
        "x1_opt": contact.pinion_shift,
        "x2_opt": contact.wheel_shift,
        "n_min_opt": contact.n_min,
    }


def _newest(folder, pattern):
    found = list(Path(folder).rglob(pattern))
    if not found:
        raise FileNotFoundError("manim did not write an mp4 under %s" % folder)
    return max(found, key=lambda path: path.stat().st_mtime)


def render_clean(folder):
    """Render ``CleanMesh``, the helical close-up used at the top of the root README."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    media = folder / "manim"
    subprocess.run(
        [
            sys.executable, "-m", "manim", "-qm", "--fps", "12",
            "--media_dir", str(media),
            "--output_file", "gears.mp4",
            "animation/mesh_scene.py", "CleanMesh",
        ],
        cwd=ROOT,
        check=True,
    )
    destination = folder / "gears.mp4"
    shutil.copyfile(_named(media, "gears.mp4"), destination)
    return destination


def publish_showcase(pictures, clean_mp4):
    """Copy the helical clip and the wireframe pictures into the root showcase."""
    showcase = ROOT.parent / "outputs" / "showcase"
    showcase.mkdir(parents=True, exist_ok=True)
    _gif(clean_mp4, showcase / "gears.gif", 960)
    for name in ("spur.gif", "spur-optimized.gif", "helical.gif", "mechanism-mesh.gif"):
        stale = showcase / name
        if stale.exists():
            stale.unlink()
    for path in pictures:
        shutil.copyfile(path, showcase / Path(path).name)


def _named(folder, name):
    found = list(Path(folder).rglob(name))
    if not found:
        raise FileNotFoundError("manim did not write %s under %s" % (name, folder))
    return max(found, key=lambda path: path.stat().st_mtime)


def _gif(mp4, gif, width=720):
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp4),
            "-vf", "fps=12,scale=%d:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" % width,
            str(gif),
        ],
        check=True,
        capture_output=True,
    )
