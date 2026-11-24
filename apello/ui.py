"""Menu entries for Apello."""

import bpy

from . import constants as c


# === Menu hooks ===
def draw_menu_entry(self: bpy.types.Menu, context: bpy.types.Context) -> None:
    self.layout.separator()
    self.layout.operator(c.OPERATOR_IDNAME)


MENUS = (
    bpy.types.VIEW3D_MT_object_apply,
    bpy.types.VIEW3D_MT_object_context_menu,
)


def register() -> None:
    for menu in MENUS:
        menu.append(draw_menu_entry)


def unregister() -> None:
    for menu in MENUS:
        menu.remove(draw_menu_entry)
