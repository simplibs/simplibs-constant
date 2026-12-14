from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Outers
from ..._constants import VALIDATE_RETURN_HINT
# Inners
from ._extract_clean_code_lines import _extract_clean_code_lines
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleConstantProtocol


def raise_invalid_return_error(
    cls: "SimpleConstantProtocol",
    value: Any,
    result: Any,
) -> NoReturn:
    """Raise the error for a rule that answered with something other than `True`, `False` or `None`.

    Args:
        cls: The constant class.
        value: The value that was validated.
        result: What the rule returned.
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
        error_name="CONSTANT_VALIDATE_INVALID_RETURN_ERROR",
        label="value",
        value=value,
        expected="'True' or 'None' (accept) or 'False' (reject) from the rule '_validate'.",
        problem=(
            f"The '_validate' method of '{cls.__name__}' returned {result!r} "
            f"(type '{type(result).__name__}') for this value."
        ),
        context=(
            f"The result of '_validate' of '{cls.__name__}' is neither 'True', 'None' nor 'False', "
            f"so it cannot be said whether the value is accepted."
        ),
        how_to_fix=(
            "Review the rule shown below; a condition such as 'value and value > 0' "
            "returns the value itself when it is falsy:",
            *validate_source_list,
            VALIDATE_RETURN_HINT,
            "Wrap the condition in 'bool(...)' or compare explicitly, e.g. 'return value > 0'.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_invalid_return_error — A Rule That Answers With Something Else

## Purpose
`True` and `None` accept a value, `False` rejects it. Anything else is a mistake in the rule, not a
verdict: `return value and value > 0` gives `0` for `0`, and `0 is False` is not true, so the value would
have passed. The dry run checks the type of the result only for the default; this card covers every later run.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`. `error_name` is `CONSTANT_VALIDATE_INVALID_RETURN_ERROR`.
The fix shows the code of the rule (as `raise_validation_error` does) and the sentence of the dry run
(`VALIDATE_RETURN_HINT`), so both places say the same.

## Boolean Mode
`validate(..., return_bool=True)` never raises: it answers `False` and does not reach this card.
"""
