from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_creator_validate_not_valid(
    validate: Any,
    class_name: str,
) -> NoReturn:
    """Raise the error for a `validate` argument that the creator cannot use as a rule.

    Args:
        validate: What was passed as `validate`.
        class_name: The name of the class that is being created.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR",
        label="validate",
        value=validate,
        expected="A function with one positional argument, or a function '(cls, value, *, return_bool)'.",
        problem=f"The 'validate' argument of the constant '{class_name}' cannot be used as a rule.",
        context=f"Dynamic creator for the constant class '{class_name}'.",
        how_to_fix=(
            "Pass a callable that takes the value and returns True (or None) to accept it, False to reject it.",
            "Short form: any callable with one positional argument, e.g. 'lambda value: value > 0'.",
            "Full form: a function '(cls, value, *, return_bool)', as '_validate' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_creator_validate_not_valid — The Rule Passed to the Creator Is Not Usable

## Purpose
`create_constant_class` accepts a rule in two forms (see `process_validate`). Anything else ends here,
with one card that names both forms, instead of a bare `AttributeError` or `TypeError` from the inside.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`.
"""
