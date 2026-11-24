"""Pure matrix maths for moving a child's transform onto its parent.

Kept free of bpy so it can be tested with plain mathutils.
"""

from collections.abc import Sequence

from mathutils import Matrix


# === Float cleanup ===
def snap_near(values: Sequence[float], target: Sequence[float], eps: float) -> list[float]:
    """Replace each value within eps of its target with the exact target."""
    return [t if abs(v - t) < eps else v for v, t in zip(values, target)]


# === Transform transfer ===
def split_child_transform(
    parent_world: Matrix,
    child_world: Matrix,
    use_location: bool,
    use_rotation: bool,
    use_scale: bool,
) -> tuple[Matrix, Matrix]:
    """Compute new parent world matrix and child basis matrix.

    The child's transform relative to the parent (D = Pw^-1 @ Cw) is split into
    a part handed to the parent (S) and a remainder kept by the child, so
    D = S @ remainder. The child is expected to use an identity parent inverse
    afterwards, which is what makes its local axes match the parent's.

    Args:
        parent_world: Parent's current world matrix.
        child_world: Child's current world matrix.
        use_location: Hand the relative location to the parent.
        use_rotation: Hand the relative rotation to the parent.
        use_scale: Hand the relative scale to the parent.

    Returns:
        (new_parent_world, new_child_basis). The child's world matrix is
        unchanged: new_parent_world @ new_child_basis == child_world.
    """
    relative = parent_world.inverted_safe() @ child_world
    loc, rot, scale = relative.decompose()

    shifted = Matrix.Identity(4)
    if use_location:
        shifted = shifted @ Matrix.Translation(loc)
    if use_rotation:
        shifted = shifted @ rot.to_matrix().to_4x4()
    if use_scale:
        shifted = shifted @ Matrix.Diagonal(scale.to_4d())

    new_parent_world = parent_world @ shifted
    new_child_basis = shifted.inverted_safe() @ relative
    return new_parent_world, new_child_basis
