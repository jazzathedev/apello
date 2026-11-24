"""Apello: apply a child's transforms to its parent and zero the child."""

import bpy

from . import ui
from .operators import APELLO_OT_apply_child_to_parent

CLASSES = (APELLO_OT_apply_child_to_parent,)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    ui.register()


def unregister() -> None:
    ui.unregister()
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
