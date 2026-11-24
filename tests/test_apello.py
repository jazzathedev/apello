"""Run with: blender -b --factory-startup --python tests/test_apello.py"""

import math
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Euler, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apello  # noqa: E402
from apello.core import split_child_transform  # noqa: E402

TOL = 1e-4


# === Helpers ===
def close(a: Matrix, b: Matrix) -> bool:
    return all(abs(a[i][j] - b[i][j]) < TOL for i in range(4) for j in range(4))


def make_rig(with_inverse: bool = False) -> tuple[bpy.types.Object, bpy.types.Object]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    empty = bpy.data.objects.new("Empty", None)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene = bpy.context.scene
    scene.collection.objects.link(empty)
    scene.collection.objects.link(cam)
    empty.rotation_euler = Euler([math.radians(v) for v in (96.241, 0.03519, -147.7)])
    cam.parent = empty
    if with_inverse:
        cam.matrix_parent_inverse = Matrix.Rotation(0.7, 4, "Y")
    cam.location = (0, 0, -250)
    # Walk-navigation style rotation on the camera.
    cam.rotation_euler = Euler([math.radians(v) for v in (-24.821, -66.987, -705.14)])
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = cam
    return empty, cam


# === Tests ===
def test_core_roundtrip() -> None:
    pw = Matrix.LocRotScale((1, 2, 3), Euler((0.3, 1.1, -0.4)), (1, 1, 1))
    cw = Matrix.LocRotScale((5, -2, 7), Euler((-1.0, 0.2, 2.5)), (2, 2, 2))
    for flags in [(False, True, False), (True, True, True), (True, False, False)]:
        np, cb = split_child_transform(pw, cw, *flags)
        assert close(np @ cb, cw), flags


def test_rotation_moves_to_parent() -> None:
    empty, cam = make_rig()
    cam_world = cam.matrix_world.copy()
    assert bpy.ops.object.apello_apply_child_to_parent() == {"FINISHED"}
    bpy.context.view_layer.update()
    assert close(cam.matrix_world, cam_world), "camera moved in world"
    assert all(abs(v) < TOL for v in cam.rotation_euler), cam.rotation_euler
    # Camera's local Z now matches its view axis.
    assert close(empty.matrix_world.to_3x3().to_4x4(), cam_world.to_3x3().to_4x4())


def test_rotation_is_exactly_zero() -> None:
    _, cam = make_rig()
    bpy.ops.object.apello_apply_child_to_parent()
    assert tuple(cam.rotation_euler) == (0.0, 0.0, 0.0), tuple(cam.rotation_euler)
    assert tuple(cam.scale) == (1.0, 1.0, 1.0), tuple(cam.scale)


def test_location_is_exactly_zero() -> None:
    _, cam = make_rig()
    bpy.ops.object.apello_apply_child_to_parent(use_location=True)
    assert tuple(cam.location) == (0.0, 0.0, 0.0), tuple(cam.location)


def test_location_too_zeroes_child() -> None:
    empty, cam = make_rig()
    cam_world = cam.matrix_world.copy()
    bpy.ops.object.apello_apply_child_to_parent(use_location=True)
    bpy.context.view_layer.update()
    assert close(cam.matrix_world, cam_world)
    assert cam.location.length < TOL and close(cam.matrix_basis, Matrix.Identity(4))


def test_existing_parent_inverse_is_handled() -> None:
    _, cam = make_rig(with_inverse=True)
    cam_world = cam.matrix_world.copy()
    bpy.ops.object.apello_apply_child_to_parent()
    bpy.context.view_layer.update()
    assert close(cam.matrix_world, cam_world)
    assert close(cam.matrix_parent_inverse, Matrix.Identity(4))
    assert all(abs(v) < TOL for v in cam.rotation_euler)


def test_siblings_stay_put() -> None:
    empty, _ = make_rig()
    sib = bpy.data.objects.new("Sib", None)
    bpy.context.scene.collection.objects.link(sib)
    sib.parent = empty
    sib.location = (3, 4, 5)
    bpy.context.view_layer.update()
    sib_world = sib.matrix_world.copy()
    bpy.ops.object.apello_apply_child_to_parent()
    bpy.context.view_layer.update()
    assert close(sib.matrix_world, sib_world)


# === Runner ===
def main() -> None:
    apello.register()
    failed = 0
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL {test.__name__}")
            traceback.print_exc()
    apello.unregister()
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)


main()
