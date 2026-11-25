"""Operator that applies the active child's transforms to its parent."""

import bpy
from bpy.props import BoolProperty
from mathutils import Matrix

from . import constants as c
from .core import snap_near, split_child_transform


# === Helpers ===
def _clean_child(obj: bpy.types.Object, use_loc: bool, use_rot: bool, use_scale: bool) -> None:
    """Remove matrix round-trip noise from the child's channels.

    Transferred channels are mathematically at rest, so they are set exactly
    (unless a delta transform means rest is not the identity value). The rest
    only get near-rest values snapped.
    """
    eps = c.SNAP_EPSILON
    no_delta_rot = (
        max(map(abs, obj.delta_rotation_euler)) < eps
        and obj.delta_rotation_quaternion.angle < eps
    )

    if use_loc and obj.delta_location.length < eps:
        obj.location = (0.0, 0.0, 0.0)

    if use_scale and tuple(obj.delta_scale) == (1.0, 1.0, 1.0):
        obj.scale = (1.0, 1.0, 1.0)
    else:
        obj.scale = snap_near(obj.scale, (1.0, 1.0, 1.0), eps)

    mode = obj.rotation_mode
    if mode == "QUATERNION":
        rest = c.IDENTITY_QUATERNION
        obj.rotation_quaternion = rest if use_rot and no_delta_rot else snap_near(obj.rotation_quaternion, rest, eps)
    elif mode == "AXIS_ANGLE":
        rest = c.IDENTITY_AXIS_ANGLE
        if (use_rot and no_delta_rot) or abs(obj.rotation_axis_angle[0]) < eps:
            obj.rotation_axis_angle = rest
    else:
        rest = (0.0, 0.0, 0.0)
        obj.rotation_euler = rest if use_rot and no_delta_rot else snap_near(obj.rotation_euler, rest, eps)


def _rotation_path(obj: bpy.types.Object) -> str:
    return c.ROTATION_PATH_BY_MODE.get(obj.rotation_mode, c.EULER_ROTATION_PATH)


def _autokey(context: bpy.types.Context, objs: list[bpy.types.Object]) -> None:
    # Without this, animated channels snap back on the next frame change.
    if not context.scene.tool_settings.use_keyframe_insert_auto:
        return
    for obj in objs:
        for path in c.TRANSFORM_PATHS:
            data_path = _rotation_path(obj) if path == "rotation" else path
            obj.keyframe_insert(data_path=data_path)


# === Operator ===
class APELLO_OT_apply_child_to_parent(bpy.types.Operator):
    bl_idname = c.OPERATOR_IDNAME
    bl_label = c.OPERATOR_LABEL
    bl_description = c.OPERATOR_DESCRIPTION
    bl_options = {"REGISTER", "UNDO"}

    use_location: BoolProperty(
        name="Location",
        description="Move the child's location onto the parent (parent pivot moves to the child)",
        default=c.DEFAULT_APPLY_LOCATION,
    )
    use_rotation: BoolProperty(
        name="Rotation",
        description="Add the child's rotation onto the parent",
        default=c.DEFAULT_APPLY_ROTATION,
    )
    use_scale: BoolProperty(
        name="Scale",
        description="Multiply the child's scale onto the parent",
        default=c.DEFAULT_APPLY_SCALE,
    )
    keep_siblings: BoolProperty(
        name="Keep Other Children",
        description="Keep the parent's other children where they are in the world",
        default=c.DEFAULT_KEEP_SIBLINGS,
    )

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        obj = context.active_object
        return obj is not None and obj.parent is not None and obj.parent_type == "OBJECT"

    def execute(self, context: bpy.types.Context) -> set[str]:
        child = context.active_object
        parent = child.parent

        siblings = [o for o in parent.children if o is not child] if self.keep_siblings else []
        sibling_worlds = [o.matrix_world.copy() for o in siblings]

        new_parent_world, new_child_basis = split_child_transform(
            parent.matrix_world.copy(),
            child.matrix_world.copy(),
            self.use_location,
            self.use_rotation,
            self.use_scale,
        )

        parent.matrix_world = new_parent_world
        # Identity inverse so the child's local axes are exactly the parent's.
        child.matrix_parent_inverse = Matrix.Identity(4)
        child.matrix_basis = new_child_basis
        _clean_child(child, self.use_location, self.use_rotation, self.use_scale)
        context.view_layer.update()

        for sib, world in zip(siblings, sibling_worlds):
            sib.matrix_world = world

        _autokey(context, [parent, child, *siblings])
        return {"FINISHED"}
