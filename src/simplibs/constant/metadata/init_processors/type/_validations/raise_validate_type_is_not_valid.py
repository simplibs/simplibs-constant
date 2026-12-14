from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_validate_type_is_not_valid(
    value_type: Any,
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a `_type` that is neither a type, a union nor a flat tuple.

    Args:
        value_type: What `_type` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. The facts for the message
    class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_TYPE_NOT_VALID_ERROR",
        label="_type",
        value=value_type,
        problem="The '_type' attribute contains an unrecognized value.",
        expected="A type, UnionType, or flat tuple of types.",
        how_to_fix=(
            "Replace the value with a real type or a tuple of types.",
            "Do not use strings, instances, or nested containers.",
            "Ensure the definition matches the actual value structure.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_validate_type_is_not_valid — `_type` Has a Valid Form

## Purpose
The last branch of `process_type`: whatever is not a type, `UnionType` or tuple ends here.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_TYPE_NOT_VALID_ERROR`. The fix says not to use strings, instances
or nested containers.
"""
