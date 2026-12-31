"""Single import point for problem files, plus the platform's wire-type list.

Problem files import every shape from here, so adding a shape means adding
it to SHAPES and nothing else changes.
"""

from shapes.arrays import Array, Matrix, Permutation, SortedDistinct
from shapes.scalars import LOWERCASE, PRINTABLE_ASCII, Bool, Double, Int, Str

# The wire types the platform's harness can (de)serialize today. Adding one is a
# platform decision, not a testgen one.
WIRE_TYPES = frozenset(
    {"int", "boolean", "String", "int[]", "double[]", "int[][]", "TreeNode", "ListNode"}
)

SHAPES = {
    cls.__name__: cls
    for cls in (Int, Bool, Double, Str, Array, Permutation, SortedDistinct, Matrix)
}

SHAPE_METHODS = ("generate", "generate_small", "is_valid", "category_name")

__all__ = ["LOWERCASE", "PRINTABLE_ASCII", "SHAPES", "WIRE_TYPES", "check_shape", *SHAPES]


def check_shape(name, shape, wire_type):
    """Raise ValueError unless `shape` can feed a parameter of `wire_type`."""
    for method in SHAPE_METHODS:
        if not callable(getattr(shape, method, None)):
            raise ValueError(f"param '{name}': shape has no {method}()")
    if shape.wire_type not in WIRE_TYPES:
        raise ValueError(f"param '{name}': wire type {shape.wire_type!r} is not supported")
    if shape.wire_type != wire_type:
        raise ValueError(
            f"param '{name}': shape gives {shape.wire_type!r} but signature says {wire_type!r}"
        )
