from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Inners
from ._extract_clean_code_lines import _extract_clean_code_lines
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleConstantProtocol


def raise_validation_error(
    cls: "SimpleConstantProtocol",
    value: Any,
) -> NoReturn:
    """Raise the error for a value that the user's `_validate` rejected.

    Args:
        cls: The constant class.
        value: The rejected value.
    """

    # 1. The cleaned source lines of the rule
    try:
        validate_method = cls.meta.validate
        validate_func = getattr(validate_method, "__func__", validate_method)
        validate_source_list = _extract_clean_code_lines(validate_func)
    except Exception:
        validate_source_list = ["    <source code not available>"]

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALIDATE_REJECTED_VALUE_ERROR",
        label="value",
        value=value,
        expected="A value that satisfies the user-defined validation logic.",
        problem="The provided value did not pass the user-defined validation rules.",
        context=(
            f"The '_validate' method of '{cls.__name__}' returned False, indicating "
            f"that the value does not meet the required validation criteria."
        ),
        how_to_fix=(
            "Review the validation logic shown below to understand why the value "
            "was rejected:",
            *validate_source_list,
            "Ensure that the input value matches the assumptions and constraints "
            "defined in your validation method.",
            "If you intend to raise custom validation errors instead of returning "
            "False, use 'SimpleBaseError' or 'cls.bool_or_raise_validate_error()'.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_validation_error — A Value the Rules Reject

## Purpose
Raised when `_validate` returned `False`. The fix shows the source of the rule, so the reader sees
why the value failed.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_VALIDATE_REJECTED_VALUE_ERROR`. The fix lists the code lines of
`_validate` (without comments and docstring); when the source is not available it says so.
"""
