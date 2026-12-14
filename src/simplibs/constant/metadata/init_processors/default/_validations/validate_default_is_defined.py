from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from .exception_info_for_default import exception_info_for_default
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_default_is_defined(
    default_value: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that the class defines `_default`.

    Args:
        default_value: What `_default` holds (`UNSET` when not defined).
        owner_class: The declarative class that is being defined.
    """

    # 1. Only an undefined default reaches the card
    if default_value is UNSET:
        # 1.1 The facts for the message
        class_name, context = exception_info_for_default(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_DEFAULT_NOT_DEFINED_ERROR",
            label="_default",
            value=default_value,
            problem="The '_default' attribute is missing.",
            expected="A concrete default value.",
            how_to_fix=(
                "Define '_default' inside the class body.",
                "Constants must always declare a default value.",
            ),
            context=context,
            exception=ValueError,
        )


_DESIGN_NOTES = """
# validate_default_is_defined — `_default` Is Defined

## Purpose
A constant always declares a default.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `CONSTANT_DEFAULT_NOT_DEFINED_ERROR`. The fix says to define `_default`
in the class body.
"""
