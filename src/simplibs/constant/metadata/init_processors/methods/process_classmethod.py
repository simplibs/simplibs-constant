from typing import Any, Callable, TYPE_CHECKING
from types import UnionType
from simplibs.sentinels import UNSET
# Inners
from .verifiers.classmethod import verify_classmethod
from .verifiers.params import verify_params
from .verifiers.calculation import verify_calculation
from .verifiers.defaults import verify_defaults
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def process_classmethod(
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    expected_args_defaults: tuple[Any, ...],
    expected_kwargs_defaults: dict[str, Any],
    expected_return_type: type | UnionType,
    owner_class: "SimpleClassLike",
    test_value: tuple = (),
    test_kwargs: dict[str, Any] | None = None,
    return_hint: str = "",
    return_calculated_value: bool = False,
    outcome_verifier: Callable | None = None,
    classmethod_verifier: Callable | None = None,
) -> Any:
    """Verify a classmethod of a class against its contract and run it once.

    Args:
        method_name: Name of the classmethod (for example `_validate`).
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        expected_args_defaults: Defaults of the positional parameters.
        expected_kwargs_defaults: Defaults of the keyword-only parameters.
        expected_return_type: The type the result of the method must have.
        owner_class: The class that defines the method.
        test_value: Positional arguments for the dry run.
        test_kwargs: Keyword arguments for the dry run.
        return_hint: A line for the fix of a wrong result type; empty for none.
        return_calculated_value: Also return the result of the dry run.
        outcome_verifier: A check of the result, run after the type check.
        classmethod_verifier: Replaces `verify_classmethod`. Returns `(need_validations, bound_method)`, or
            `(False, UNSET)` when there is nothing to verify and run (an optional method that is not defined).

    Returns:
        The bound method (and the result of the dry run if asked). `UNSET` (and `UNSET`) when the verifier
        reported that there is no method.
    """

    # 1. Is the method a classmethod?
    need_validations, bound_method = (classmethod_verifier or verify_classmethod)(
        method_name=method_name,
        owner_class=owner_class,
        expected_params=expected_params,
        expected_args_params_count=expected_args_params_count,
    )

    # 2. Nothing to verify: a layer's optional method that is not defined
    if bound_method is UNSET:
        return (UNSET, UNSET) if return_calculated_value else UNSET

    # 3. The class defines the method itself: check its signature
    if need_validations:
        # 3.1 Parameter names, count and placeholders
        verify_params(
            owner_class=owner_class,
            method_name=method_name,
            expected_params=expected_params,
            expected_args_params_count=expected_args_params_count,
            bound_method=bound_method,
        )

        # 3.2 The function behind the method
        func = bound_method.__func__

        # 3.3 Check the defaults the method declares, then inject the contract
        if func.__defaults__ or func.__kwdefaults__:
            verify_defaults(
                owner_class=owner_class,
                method_name=method_name,
                bound_method=bound_method,
                expected_params=expected_params,
                expected_args_params_count=expected_args_params_count,
                expected_args_defaults=expected_args_defaults,
                expected_kwargs_defaults=expected_kwargs_defaults,
            )
        func.__defaults__ = expected_args_defaults
        func.__kwdefaults__ = expected_kwargs_defaults

    # 4. Run the method once with the test value
    calculated_value = verify_calculation(
        owner_class=owner_class,
        method_name=method_name,
        bound_method=bound_method,
        test_value=test_value,
        expected_return_type=expected_return_type,
        test_kwargs=test_kwargs,
        return_hint=return_hint,
        outcome_verifier=outcome_verifier,
    )

    # 5. The result
    if return_calculated_value:
        return bound_method, calculated_value
    return bound_method


_DESIGN_NOTES = """
# process_classmethod — A Method Checked at Class Definition

## Purpose
A constant may define `_validate` as a classmethod, and a layer built on this library verifies its own methods the same way.
This function verifies the method when the class is written, so a wrong signature or a broken body
fails at once, with a card, and not on the first use.

## Stages
0. A `classmethod_verifier` of a layer may answer `(False, UNSET)`: the method is optional and not defined. The function
   then returns at once, with no checks and no dry run (`UNSET`, or `(UNSET, UNSET)` when the result of the run was asked).
1. `verify_classmethod`: callable and a classmethod.
2. `verify_params`: names, count, no placeholders.
3. `verify_defaults`: only the defaults the method declares itself.
4. `verify_calculation`: a dry run and the type of its result.

## Injection
After the checks the function sets the expected defaults on the method, so the author may leave
them out. The annotations of the method are left as the author wrote them (they are not checked).
The function changes `__defaults__` and `__kwdefaults__` of the function of the author, and doing it
again changes nothing: it is idempotent by design.

## Dry Run
`test_value` and `test_kwargs` are the arguments of the run, `return_hint` is the line a caller
adds to the fix of a wrong result type, because only the caller knows what its method returns.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.
"""
