from typing import NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_union_type_contain_none(
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a `_type` union that contains `NoneType`.

    Args:
        owner_class: The declarative class that is being defined.
    """

    # 1. The facts for the message
    class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR",
        label="_type",
        problem=f"The UnionType definition for class '{class_name}' contains NoneType.",
        expected="A UnionType without NoneType or literal None.",
        how_to_fix=(
            "Remove NoneType or literal None from the union expression.",
            "Use only real, concrete types in the union.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_union_type_contain_none — No NoneType in a Union

## Purpose
A constant always has a value, so `None` is not a permitted type.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR`. The fix says to remove
`NoneType` from the union.
"""
