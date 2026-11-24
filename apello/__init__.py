"""Apello: apply a child's transforms to its parent and zero the child."""

import bpy

from .operators import APELLO_OT_apply_child_to_parent

CLASSES = (APELLO_OT_apply_child_to_parent,)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
