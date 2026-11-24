"""Shared identifiers and defaults for Apello."""

# === Operator ===
OPERATOR_IDNAME = "object.apello_apply_child_to_parent"
OPERATOR_LABEL = "Child Transforms to Parent"
OPERATOR_DESCRIPTION = (
    "Move the active object's local transforms onto its parent and zero the "
    "child, keeping both objects where they are in the world"
)

# === Defaults ===
DEFAULT_APPLY_LOCATION = False
DEFAULT_APPLY_ROTATION = True
DEFAULT_APPLY_SCALE = False
DEFAULT_KEEP_SIBLINGS = True
