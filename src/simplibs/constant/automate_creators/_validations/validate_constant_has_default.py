from typing import Any, NoReturn
from simplibs.sentinels import UNSET
from simplibs.base.exceptions import SimpleDefinitionError


def validate_constant_has_default(
    class_name: str,
    default: Any,
) -> None | NoReturn:
    """Check that the default is neither `UNSET` nor `None`.

    Args:
        class_name: Name of the class being created.
        default: The default value that was passed.
    """

    # 1. Only a missing default reaches the card
    if default is UNSET or default is None:
        # 1.1 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_CREATOR_DEFAULT_MISSING_ERROR",
            label="default",
            expected="A default value that is neither UNSET nor None.",
            value=default,
            problem=(
                f"Attempted to create constant class '{class_name}' with an invalid default value ({default!r}). "
                f"Constant default values cannot be UNSET or None."
            ),
            context=(
                f"Dynamic creator requires a concrete non-None default value for constant '{class_name}' "
                f"to infer the type of the value from it."
            ),
            how_to_fix=(
                "Provide a concrete initial value for 'default' (e.g. 0, '', False, or a specific domain object).",
                "Do not use None as a default value: a constant never holds None.",
                "Supported optional parameters for constants: 'value_type', 'validate'.",
            ),
            exception=ValueError,
        )


_DESIGN_NOTES = """
# validate_constant_has_default — A Constant Has a Real Default

## Purpose
The creator infers the type from the default, and a constant never holds `None`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`. The fix lists the optional
parameters of the creator.
"""
