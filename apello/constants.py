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

# === Float cleanup ===
# Matrix round trips leave float32 noise (~1e-7); snap anything this close to rest.
SNAP_EPSILON = 1e-5
IDENTITY_QUATERNION = (1.0, 0.0, 0.0, 0.0)
IDENTITY_AXIS_ANGLE = (0.0, 0.0, 1.0, 0.0)

# === Keyframing ===
TRANSFORM_PATHS = ("location", "rotation", "scale")
ROTATION_PATH_BY_MODE = {
    "QUATERNION": "rotation_quaternion",
    "AXIS_ANGLE": "rotation_axis_angle",
}
EULER_ROTATION_PATH = "rotation_euler"
