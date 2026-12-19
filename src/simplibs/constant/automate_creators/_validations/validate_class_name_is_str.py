from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def validate_class_name_is_str(class_name: Any) -> None | NoReturn:
    """Check that `class_name` is a non-empty string.

    Args:
        class_name: The value passed as the class name.
    """

    # 1. Quiet exit for a valid name
    if isinstance(class_name, str) and class_name.strip():
        return

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR",
        label="class_name",
        expected="A non-empty string for the class name.",
        value=class_name,
        problem=(
            "Provided class name must be a non-empty string.",
            f"Received type '{type(class_name).__name__}'.",
        ),
        context="Attempted to dynamically generate a class blueprint, but 'class_name' validation failed.",
        how_to_fix=(
            "Pass a valid string for 'class_name', e.g. class_name='MyCustomConstant'.",
            "Ensure class_name is not empty or whitespace-only.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_class_name_is_str — A Class Name Is a Non-Empty String

## Purpose
First check of `create_constant_class`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR`. The fix shows a valid name.
"""
