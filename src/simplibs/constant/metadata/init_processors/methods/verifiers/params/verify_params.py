from typing import TYPE_CHECKING
# Outers
from .._exceptions_helpers import exception_info_for_classmethod, expected_structure_for_classmethod
# Inners
from ._validations import (
    validate_method_param_match_expected,
    validate_method_has_exact_args_count,
    validate_method_not_use_param_placeholders,
)
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike, ClassMethodProtocol


def verify_params(
    owner_class: "SimpleClassLike",
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    bound_method: "ClassMethodProtocol",
) -> None:
    """Check the parameter names, their count and the absence of `*args` and `**kwargs`.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        bound_method: The method bound to its class.
    """

    # 1. Read the signature from the code object
    code = bound_method.__func__.__code__
    total_params_count = code.co_argcount + code.co_kwonlyargcount
    method_params = code.co_varnames[:total_params_count]
    has_varargs = bool(code.co_flags & 0x04)
    has_varkwargs = bool(code.co_flags & 0x08)

    # 2. Fast path: everything matches
    if (
        not has_varargs
        and not has_varkwargs
        and code.co_argcount == expected_args_params_count
        and method_params == expected_params
    ):
        return

    # 3. A mismatch: collect the facts
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 4. The checks, which end in a card
    validate_method_param_match_expected(
        method_params,
        expected_params,
        exception_info,
        expected_structure,
    )
    validate_method_has_exact_args_count(
        expected_args_params_count,
        code.co_argcount,
        exception_info,
        expected_structure,
    )
    validate_method_not_use_param_placeholders(
        has_varargs,
        has_varkwargs,
        exception_info,
        expected_structure,
    )


_DESIGN_NOTES = """
# verify_params — The Signature of the Method

## Purpose
The signature is read from `__code__` (the parameter names in `co_varnames` and the flags for `*args`
and `**kwargs`) and compared with the contract in one condition. Only a mismatch builds the facts and
runs the three checks.

## Flags
`0x04` and `0x08` are the code flags `CO_VARARGS` and `CO_VARKEYWORDS`.
"""
