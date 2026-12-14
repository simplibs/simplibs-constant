from typing import TYPE_CHECKING
from simplibs.sentinels import UNSET
# Outers
from .._exceptions_helpers import exception_info_for_classmethod, expected_structure_for_classmethod
# Inners
from ._validations import (
    validate_method_is_callable,
    validate_method_is_classmethod,
)
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike, ClassMethodProtocol


def verify_classmethod(
    method_name: str,
    owner_class: "SimpleClassLike",
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
) -> tuple[bool, "ClassMethodProtocol"]:
    """Check that the class defines the method as a classmethod.

    Args:
        method_name: Name of the method.
        owner_class: The class that should define it.
        expected_params: The parameter names, for the example in the fix.
        expected_args_params_count: Positional parameters, for the example in the fix.

    Returns:
        `(need_validations, bound_method)`: `True` when the class defines it itself. A wrong attribute ends in a card.
    """

    # 1. The raw attribute and the bound method
    raw_method = owner_class.__dict__.get(method_name, UNSET)
    bound_method = getattr(owner_class, method_name)

    # 2. Not defined here: the inherited method is already verified
    if raw_method is UNSET:
        return False, bound_method

    # 3. Defined as a classmethod: its signature has to be checked
    if isinstance(raw_method, classmethod):
        return True, bound_method

    # 4. Anything else is wrong: collect the facts
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 5. The checks; one of them always raises
    validate_method_is_callable(raw_method, exception_info, expected_structure)
    validate_method_is_classmethod(raw_method, exception_info, expected_structure)


_DESIGN_NOTES = """
# verify_classmethod — Is the Method There and a classmethod

## Purpose
The first stage of `process_classmethod`. It also decides whether the later stages run: only a
method the class defines itself is checked, an inherited one was checked with its own class.

## The Failing Branch
When the attribute exists and is not a classmethod, the two checks run to find which rule it broke,
and one of them always raises: a value that is not callable fails the first, a plain function passes
it and fails the second. The function never returns with a wrong method.

## No "Not Defined" Branch
The method is always there: the base class of the layer defines it, so `getattr` finds at least the
inherited one.
"""
