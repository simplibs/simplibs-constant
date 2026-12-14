from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ....._tools import format_type_name
# Inners
from .exception_info_for_default import exception_info_for_default
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_default_matches_annotation(
    default_value: Any,
    expected_type: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that the default value is an instance of the declared type.

    Args:
        default_value: The value of `_default`.
        expected_type: The type the value must have.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a mismatching default reaches the card
    if not isinstance(default_value, expected_type):
        # 1.1 The facts for the message
        class_name, context = exception_info_for_default(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR",
            label="_default",
            value=default_value,
            problem="The default value does not match the declared type.",
            expected=f"A value of type {format_type_name(expected_type)}.",
            how_to_fix=(
                f"Change '_default' to match {format_type_name(expected_type)}.",
                "Or update '_type' to include the value's type.",
                "Constants require a type‑compliant default value.",
            ),
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_default_matches_annotation — The Default Fits `_type`

## Purpose
Second check of `process_default_for_constant`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR`. The fix is to change `_default` or
widen `_type`.
"""
