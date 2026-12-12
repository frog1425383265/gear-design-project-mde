"""Wireframe pictures of the selected gears, from python-gearbox Gmsh meshes.

CalculiX is not used. The pictures are the boundary faces of a coarse 3D hex mesh.
"""

from pathlib import Path

import loader.manual  # must run before python-gearbox is imported

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from gearbox.fem import ToothMeshSettings, mesh_gear, mesh_pair

# Fractions of the normal module. Coarse enough for a picture, not for a stress solve.
PICTURE = ToothMeshSettings(
    root_size=0.35,
    fillet_size=0.25,
    flank_size=0.30,
    tooth_elements=4,
    rim_elements=3,
    width_elements=4,
    surface_growth=1.0,
)

# Gmsh element type -> corner count. Order-1 triangles and quads.
_CORNERS = {2: 3, 3: 4}
_PAIR_TEETH = (3, 3)


def write_mesh_views(folder, selections):
    """Mesh the two selected designs and save the wireframe PNGs. Returns those paths."""
    folder = Path(folder)
    mesh_dir = folder / "fem_mesh"
    written = []
    for item in selections:
        name = item["name"]
        library = item["library"]
        contact = item["contact"]
        written.append(_pinion_picture(library, mesh_dir, folder / ("%s_pinion_mesh.png" % name), name))
        written.append(_pinion_picture(
            contact, mesh_dir, folder / ("%s_pinion_opt_mesh.png" % name), name + ", shifted",
        ))
        written.append(_pair_picture(library, mesh_dir, folder / ("%s_pair_mesh.png" % name), name))
    return written


def _pinion_picture(mesh, mesh_dir, png, label):
    gear = mesh.transmission.pinion
    result = mesh_gear(
        gear,
        mesh_dir,
        model_name=png.stem,
        dimension="3D",
        settings=PICTURE,
        teeth=gear.number_of_teeth,
    )
    title = "%s pinion, %d teeth, mn %.2f mm" % (label, gear.number_of_teeth, mesh.module_mm)
    return _save(result, png, title)


def _pair_picture(mesh, mesh_dir, png, label):
    result = mesh_pair(
        mesh.transmission,
        mesh_dir,
        model_name=png.stem,
        dimension="3D",
        settings=PICTURE,
        teeth=_PAIR_TEETH,
    )
    title = "%s mesh, %d / %d teeth shown, C %.1f mm" % (
        label, _PAIR_TEETH[0], _PAIR_TEETH[1], mesh.center_mm,
    )
    pitch = mesh.transmission.pinion.reference_diameter / 2.0
    return _save(result, png, title, pitch + 4.0 * mesh.module_mm)


def _save(result, png, title, y_max=None):
    faces = _boundary_faces(result.paths["msh"])
    if y_max is not None:
        # The wheel sector runs back to its bore. Keep the teeth around the pitch point.
        faces = [face for face in faces if float(face.mean(axis=0)[1]) <= y_max]
    if not faces:
        raise RuntimeError("no surface faces in %s" % result.paths["msh"])
    _draw(faces, png, title)
    print("  mesh: %s (%d faces)" % (png.name, len(faces)))
    return png


def _boundary_faces(path):
    """Surface elements of a mesh file. Dim-2 faces are the boundary, not the internal hexes."""
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.open(str(path))
        tags, coords, _ = gmsh.model.mesh.getNodes()
        xyz = np.asarray(coords, dtype=float).reshape(-1, 3)
        index = {int(tag): i for i, tag in enumerate(tags)}
        types, _, nodes = gmsh.model.mesh.getElements(2)
        faces = []
        for etype, blob in zip(types, nodes):
            corners = _CORNERS.get(int(etype))
            if corners is None:
                continue
            ids = np.asarray(blob, dtype=int).reshape(-1, corners)
            for row in ids:
                faces.append(xyz[[index[int(tag)] for tag in row]])
        return faces
    finally:
        gmsh.finalize()


def _draw(faces, path, title):
    figure = plt.figure(figsize=(8.2, 6.4))
    axis = figure.add_subplot(111, projection="3d")
    axis.add_collection3d(Poly3DCollection(
        faces, facecolors="#D5DCE3", edgecolors="#1A1A1A", linewidths=0.12, alpha=0.96,
    ))
    points = np.vstack(faces)
    low = points.min(axis=0)
    high = points.max(axis=0)
    center = (low + high) / 2.0
    span = (high - low) / 2.0
    span = np.maximum(span, 1.0)
    axis.set_xlim(center[0] - span[0], center[0] + span[0])
    axis.set_ylim(center[1] - span[1], center[1] + span[1])
    axis.set_zlim(center[2] - span[2], center[2] + span[2])
    axis.set_box_aspect(span * 2.0)
    axis.view_init(elev=25, azim=-60)
    axis.set_xlabel("x (mm)")
    axis.set_ylabel("y (mm)")
    axis.set_zlabel("z (mm)")
    axis.set_title(title)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return path
