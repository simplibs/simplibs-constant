from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from .exception_info_for_default import exception_info_for_default
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_default_is_not_none(
    default_value: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that `_default` is not `None`.

    Args:
        default_value: What `_default` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only `None` reaches the card
    if default_value is None:
        # 1.1 The facts for the message
        class_name, context = exception_info_for_default(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_DEFAULT_IS_NONE_ERROR",
            label="_default",
            value=default_value,
            problem="The '_default' attribute is None.",
            expected="A concrete default value, not None.",
            how_to_fix=(
                "Replace None with a real value of the declared type.",
                "A constant always holds a value, so None cannot be its default.",
            ),
            context=context,
            exception=ValueError,
        )


_DESIGN_NOTES = """
# validate_default_is_not_none — The Default Is Not None

## Purpose
A constant never holds `None` (`normalize` refuses it), yet `None` would pass the type check of a type
such as `object`. This check closes that gap and gives a clearer message than a type mismatch.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_DEFAULT_IS_NONE_ERROR`.
"""
