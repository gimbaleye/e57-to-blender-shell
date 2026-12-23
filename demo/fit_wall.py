"""Build a synthetic wall with a live doorway and check it against held-out points."""

from math import atan, cos
import os
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# All dimensions are in metres. The opening and thickness are supplied by a human.
LENGTH, THICKNESS, HEIGHT = 5.4, 0.15, 2.8
DOOR_X, DOOR_WIDTH, DOOR_HEIGHT = 0.45, 1.0, 2.1


def output_path():
    if not bpy.app.background or bpy.data.filepath or "--factory-startup" not in sys.argv:
        raise RuntimeError("Start a fresh background Blender with --factory-startup.")
    if "--" not in sys.argv or len(sys.argv) != sys.argv.index("--") + 2:
        raise ValueError("Supply one new .blend path after --")
    path = Path(sys.argv[-1]).expanduser().absolute()
    if path.suffix.lower() != ".blend" or not path.parent.is_dir():
        raise ValueError("Choose a .blend path in an existing directory.")
    if os.path.lexists(path):
        raise FileExistsError(f"Refusing to overwrite {path}")
    return path


def samples():
    # Synthetic face y = 0.08*x + 0.25. Omit the doorway before adding noise.
    rng = np.random.default_rng(42)
    along = rng.uniform(-LENGTH / 2, LENGTH / 2, 12000)
    z = rng.uniform(0, HEIGHT, len(along))
    face = (abs(along - DOOR_X) > DOOR_WIDTH / 2) | (z >= DOOR_HEIGHT)
    x = along[face] * cos(atan(0.08))
    y = 0.08 * x + 0.25 + rng.normal(0, 0.004, len(x))
    return np.column_stack((x, y, z[face]))


def box(name, dimensions):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    obj.data.transform(Matrix.Diagonal((*dimensions, 1.0)))
    return obj


def build_wall(points):
    # Solve for the visible face of a vertical wall. Offset the solid behind it.
    x, y, _ = points.T
    slope, intercept = np.linalg.lstsq(
        np.column_stack((x, np.ones_like(x))), y, rcond=None
    )[0]
    wall = box("Wall", (LENGTH, THICKNESS, HEIGHT))
    wall.rotation_euler.z = atan(slope)
    normal = Vector((-slope, 1, 0)).normalized()
    wall.location = Vector((0, intercept, HEIGHT / 2)) + normal * THICKNESS / 2

    # Extend the cutter past both wall faces and below the base.
    pad = 0.05
    cutter = box("Door cutter", (DOOR_WIDTH, THICKNESS + 2 * pad, DOOR_HEIGHT + pad))
    cutter.parent = wall
    cutter.location = (DOOR_X, 0, (DOOR_HEIGHT - pad - HEIGHT) / 2)
    cutter.display_type = 'WIRE'
    cutter.hide_render = True
    cut = wall.modifiers.new("Door opening", 'BOOLEAN')
    cut.operation = 'DIFFERENCE'
    cut.solver = 'EXACT'
    cut.object = cutter
    return wall


def check(wall, points):
    # Build a world-space BVH from the triangles AFTER the Boolean.
    bpy.context.view_layer.update()
    evaluated = wall.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.data
    mesh.calc_loop_triangles()
    bvh = BVHTree.FromPolygons(
        [evaluated.matrix_world @ v.co for v in mesh.vertices],
        [tuple(t.vertices) for t in mesh.loop_triangles],
        all_triangles=True,
    )

    # Points on a solid wall alone cannot tell us if an empty opening was filled.
    def hits_wall(x, z):
        origin = wall.matrix_world @ Vector((x, -1, z - HEIGHT / 2))
        direction = wall.matrix_world.to_3x3() @ Vector((0, 1, 0))
        return bvh.ray_cast(origin, direction, 2.0)[0] is not None

    if hits_wall(DOOR_X, 1) or not hits_wall(-1, 1) or not hits_wall(DOOR_X, 2.5):
        raise RuntimeError("Expected clear doorway, solid wall and solid header.")
    mm = np.array([bvh.find_nearest(Vector(p))[3] for p in points]) * 1000
    median, p95 = np.percentile(mm, [50, 95])
    print(f"Synthetic check | {len(mm)} held out | median {median:.2f} mm | "
          f"P95 {p95:.2f} mm | 3 ray checks passed")


def main():
    path = output_path()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    points = samples()
    held_out = np.arange(len(points)) % 5 == 0
    wall = build_wall(points[~held_out])
    check(wall, points[held_out])
    if os.path.lexists(path):
        raise FileExistsError(f"Refusing to overwrite {path}")
    bpy.ops.wm.save_as_mainfile(filepath=str(path))


if __name__ == "__main__":
    main()
