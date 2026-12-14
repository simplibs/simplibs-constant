from typing import Any, TYPE_CHECKING
# Outers
from .._exceptions_helpers import exception_info_for_classmethod, expected_structure_for_classmethod
# Inners
from ._validations import validate_args_defaults, validate_kwargs_defaults
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike, ClassMethodProtocol


def verify_defaults(
    owner_class: "SimpleClassLike",
    method_name: str,
    bound_method: "ClassMethodProtocol",
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    expected_args_defaults: tuple[Any, ...],
    expected_kwargs_defaults: dict[str, Any],
) -> None:
    """Check the defaults that the method declares itself.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        bound_method: The method bound to its class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        expected_args_defaults: Defaults of the positional parameters.
        expected_kwargs_defaults: Defaults of the keyword-only parameters.
    """

    # 1. The function behind the method
    func = bound_method.__func__

    # 2. Fast path: the method declares exactly the defaults of the contract
    if (
        (func.__defaults__ or ()) == expected_args_defaults
        and (func.__kwdefaults__ or {}) == expected_kwargs_defaults
    ):
        return

    # 3. A difference: the facts for the messages
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 4. Defaults of positional parameters, if any
    if func.__defaults__:
        validate_args_defaults(
            expected_args_defaults,
            expected_params,
            expected_args_params_count,
            bound_method,
            exception_info,
            expected_structure,
        )

    # 5. Defaults of keyword-only parameters, if any
    if func.__kwdefaults__:
        validate_kwargs_defaults(
            expected_kwargs_defaults,
            bound_method,
            exception_info,
            expected_structure,
        )


_DESIGN_NOTES = """
# verify_defaults — Only What Is Declared

## Purpose
Defaults are optional in the method: whatever the author wrote has to agree with the contract, and
what is missing is injected by `process_classmethod`.

## Annotations Are Not Checked
The annotations of the method are the author's own and are neither compared with the contract nor
replaced. The contract is enforced where it matters: the names and the count of the parameters, the
defaults, and the type of the result of the dry run (and of every later run).

## Fast Path
When the declared defaults equal the contract the function returns at once. The text of the cards
(the context line and the example structure) is built only when a default differs.
"""
