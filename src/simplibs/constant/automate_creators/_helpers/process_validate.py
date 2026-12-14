import inspect
from types import FunctionType
from typing import Any, Callable
# Inners
from .._validations import raise_creator_validate_not_valid


def process_validate(
    validate: Any,
    class_name: str,
) -> Callable:
    """Turn the `validate` argument of the creator into a function `(cls, value, *, return_bool)`.

    Two forms are accepted: the full form, which is returned as it is, and any callable with one
    positional argument, which is wrapped.

    Args:
        validate: The rule as the user passed it.
        class_name: The name of the class that is being created, for the card.

    Returns:
        A function with the signature `(cls, value, *, return_bool=False)`.
    """

    # 1. A plain function: its signature is read from the code object, without `inspect`
    if type(validate) is FunctionType:
        code = validate.__code__

        # 1.1 The full form: nothing to do
        if (
            code.co_argcount == 2
            and code.co_kwonlyargcount == 1
            and code.co_varnames[:3] == ("cls", "value", "return_bool")
        ):
            return validate

        # 1.2 One positional argument: wrap it
        if code.co_argcount == 1 and code.co_kwonlyargcount == 0:
            return _wrap(validate)

        # 1.3 Anything else
        raise_creator_validate_not_valid(validate, class_name)

    # 2. Another callable (`partial`, a built-in, an object with `__call__`): ask for its signature
    if callable(validate):
        try:
            inspect.signature(validate).bind(None)
        except (TypeError, ValueError):
            raise_creator_validate_not_valid(validate, class_name)
        return _wrap(validate)

    # 3. Not callable
    raise_creator_validate_not_valid(validate, class_name)


def _wrap(validate: Callable) -> Callable:
    """Wrap a one-argument rule so that it has the signature of `_validate`."""

    def _validate(
        cls: Any,
        value: Any,
        *,
        return_bool: bool = False,
    ):
        return validate(value)

    _validate.__wrapped__ = validate
    return _validate


_DESIGN_NOTES = """
# process_validate — The Rule of the Creator in Two Forms

## Purpose
`create_constant_class(..., validate=...)` accepts the rule in the short form (one positional argument,
a lambda or any named function) and in the full form `(cls, value, *, return_bool)`. This function makes
the full form out of either, or ends in a card.

## By Signature, Not by Name
The form is decided by the signature. A named function with one argument works exactly like a lambda
(it used to be refused), and a lambda with two arguments gets a card (it used to fail in the dry run).

## Fast Path
A plain function is read from its code object (`co_argcount`, `co_kwonlyargcount`, `co_varnames`), which
costs a fraction of a microsecond. `inspect.signature` costs about ten times as much and runs only for
the objects that are not plain functions (`functools.partial`, built-ins, objects with `__call__`).
The creator is meant to produce classes in batches, so the happy path never calls `inspect`.

## The Wrapper
The wrapper is named `_validate`, so the cards say `_validate` and not the name of the user's function,
and it has `__wrapped__`, so the cards that show the code of the rule find the user's function.
"""
