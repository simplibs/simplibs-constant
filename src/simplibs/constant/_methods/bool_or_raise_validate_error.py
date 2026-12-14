from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Inners
from .._tools import format_type_name
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleConstantProtocol


def bool_or_raise_validate_error(
    cls: "SimpleConstantProtocol",
    value: Any,
    problem: str,
    *,
    return_bool: bool = False,
) -> bool:
    """Return `False`, or raise a validation error with the given problem.

    Args:
        cls: The constant class.
        value: The rejected value.
        problem: What was wrong with the value.
        return_bool: Return `False` instead of raising.
    """

    # 1. Boolean mode: just say no
    if return_bool:
        return False

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR",
        label="value",
        value=value,
        expected=f"A valid configuration for '{cls.__name__}'.",
        problem=problem,
        how_to_fix=(
            f"Ensure that the data provided to '{cls.__name__}' meets the validation criteria.",
            f"The expected base type or format is '{format_type_name(cls._type)}'.",
        ),
        context=f"Triggered inside custom validation of '{cls.__name__}'.",
        exception=ValueError,
    )


_DESIGN_NOTES = """
# bool_or_raise_validate_error — A Rejection From a Custom Rule

## Purpose
Lets a user's `_validate` say why a value fails and still follow the `return_bool` contract.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR`. The fix repeats the expected
type name, which is read from `cls._type` and not from `cls.meta`: the metadata of a class does not
exist yet while the rule is run for the default when the class is written.
"""
