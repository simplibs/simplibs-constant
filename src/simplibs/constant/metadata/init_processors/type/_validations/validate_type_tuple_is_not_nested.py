from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_type_tuple_is_not_nested(
    inner_type: Any,
    type_tuple: tuple[Any, ...],
    owner_class: "SimpleClassLike",
) -> None:
    """Check that a `_type` tuple does not contain another tuple.

    Args:
        inner_type: One item of the tuple.
        type_tuple: The whole tuple.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing value reaches the card
    if isinstance(inner_type, tuple):
        # 1.1 The facts for the message
        class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_TYPE_TUPLE_NESTED_ERROR",
            label="_type",
            value=type_tuple,
            problem="The '_type' tuple contains a nested tuple.",
            expected="A flat tuple of types.",
            how_to_fix=(
                "Flatten the tuple into a single sequence.",
                "Nested tuples cannot be processed.",
                "Example: (int, (str, float)) → (int, str, float).",
            ) + acceptable_definitions,
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_type_tuple_is_not_nested — A Flat Type Tuple

## Purpose
Called for every item of a `_type` tuple.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_TYPE_TUPLE_NESTED_ERROR`. The fix shows how to flatten it.
"""
