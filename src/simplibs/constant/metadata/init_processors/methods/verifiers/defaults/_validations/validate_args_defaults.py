from typing import TYPE_CHECKING, Any
# Inners
from .validate_args_default_is_allowed import validate_args_default_is_allowed
from .validate_args_default_matches import validate_args_default_matches
# Annotations
if TYPE_CHECKING:
    from .......protocols import ClassMethodProtocol


def validate_args_defaults(
    expected_args_defaults: tuple[Any, ...],
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    bound_method: "ClassMethodProtocol",
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the defaults of the positional parameters are the expected ones.

    Args:
        expected_args_defaults: The expected defaults, for the positional parameters after `cls`.
        expected_params: The expected parameter names, in order, `cls` first.
        expected_args_params_count: How many of them are positional, `cls` included.
        bound_method: The method bound to its class.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. The defaults the method has
    func = bound_method.__func__
    method_args_defaults = func.__defaults__ or ()
    if not method_args_defaults:
        return

    # 2. Python gives the defaults to the last positional parameters; name them
    code = func.__code__
    positional_names = code.co_varnames[: code.co_argcount]
    defaulted_names = positional_names[len(positional_names) - len(method_args_defaults):]

    # 3. The expected defaults by the name of their parameter (`cls` has none)
    expected_by_name = dict(
        zip(expected_params[1:expected_args_params_count], expected_args_defaults)
    )

    # 4. Check each default
    for param_name, value in zip(defaulted_names, method_args_defaults):
        # 4.1 Fast path: the parameter has an expected default and the method agrees with it
        if param_name not in expected_by_name or value != expected_by_name[param_name]:
            validate_args_default_is_allowed(
                param_name, value, expected_by_name, exception_info, expected_structure
            )
            validate_args_default_matches(
                param_name, value, expected_by_name, exception_info, expected_structure
            )


_DESIGN_NOTES = """
# validate_args_defaults — Defaults of Positional Parameters

## Purpose
The defaults may be left out; the engine injects them. A default that is written must be the expected
one, and a parameter whose contract has no default may not get one, so nobody believes that a value of
theirs replaced the contract.

## Names, Not Positions
Python gives `__defaults__` to the *last* positional parameters, so a method that writes a default for the
last parameter only has a one-item tuple. The check names each default by its parameter first and compares by
name, so the card points at the right parameter and a partial set of defaults is compared with the right
expected values.

## Fast Path
The usual case is no default or the expected one. One condition decides, and the two `validate_…` calls run
only when it failed.
"""
