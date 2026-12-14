from typing import Any, Callable, TYPE_CHECKING
from types import UnionType
# Inners
from ._validations import raise_method_raised_exceptions, raise_method_return_invalid_outcome_type
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike, ClassMethodProtocol


def verify_calculation(
    owner_class: "SimpleClassLike",
    method_name: str,
    bound_method: "ClassMethodProtocol",
    test_value: tuple,
    expected_return_type: type | UnionType,
    test_kwargs: dict[str, Any] | None = None,
    return_hint: str = "",
    outcome_verifier: Callable | None = None,
) -> Any:
    """Run the method once with the test value and check what it returns.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        bound_method: The method bound to its class.
        test_value: The positional arguments of the dry run.
        expected_return_type: The type the result must have.
        test_kwargs: The keyword arguments of the dry run.
        return_hint: A line for the fix of a wrong result type; empty for none.
        outcome_verifier: A further check of the result.

    Returns:
        The result of the dry run.
    """

    # 1. The dry run
    try:
        calculate_result = bound_method(*test_value, **(test_kwargs or {}))
    except Exception as e:
        raise_method_raised_exceptions(e, owner_class, method_name)

    # 2. The type of the result
    if not isinstance(calculate_result, expected_return_type):
        raise_method_return_invalid_outcome_type(
            calculate_result,
            expected_return_type,
            owner_class,
            method_name,
            return_hint,
        )

    # 3. A further check by the caller
    if outcome_verifier is not None:
        outcome_verifier(
            calculate_result,
            owner_class,
            bound_method,
        )

    # 4. The result
    return calculate_result


_DESIGN_NOTES = """
# verify_calculation — The Dry Run

## Purpose
The method is called once with a test value (the default), so an error in its body, or a result of
the wrong type, is found when the class is written.

## Test Keywords
`test_kwargs` are passed to the call as keywords. The constant layer runs `_validate` with
`return_bool=True`, so a rule that rejects its own default answers `False` through every route
(`return False` and `bool_or_raise_validate_error`) and ends in the same card.

## Return Hint
`return_hint` is a line the caller adds to the fix of a wrong result type, because only the caller
knows what its method should return. An empty hint adds nothing.

## Outcome Verifier
The caller may pass a function that checks the result further, for example against the structure of
the class. It runs only after the type check.
"""
