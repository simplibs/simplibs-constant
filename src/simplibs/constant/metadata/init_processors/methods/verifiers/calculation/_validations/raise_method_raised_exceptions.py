from typing import TYPE_CHECKING, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ..._exceptions_helpers import exception_info_for_classmethod
# Annotations
if TYPE_CHECKING:
    from .......protocols import SimpleClassLike


def raise_method_raised_exceptions(
    intercepted_exception: Exception,
    owner_class: "SimpleClassLike",
    method_name: str,
) -> NoReturn:
    """Raise the error for a method that raised an exception when it was run with the test value.

    Args:
        intercepted_exception: The exception the method raised.
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
    """

    # 1. The facts for the message
    class_name, method_name, context = exception_info_for_classmethod(owner_class, method_name)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_METHOD_DRY_RUN_RAISED_ERROR",
        label=method_name,
        expected="Method execution without raising exceptions.",
        problem="An unexpected error occurred during dry-run execution.",
        context=context,
        how_to_fix=(
            f"Inspect the internal logic of '{method_name}'.",
            "Verify correct handling of default values and input parameters.",
            "See the intercepted exception below for the exact root cause.",
        ),
        exception=intercepted_exception,
    )


_DESIGN_NOTES = """
# raise_method_raised_exceptions — The Method Raised in the Dry Run

## Purpose
`verify_calculation` runs the method once with the test value, so an error in it is found when the
class is written.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=` set to the exception that was intercepted, so the
card shows its cause. `error_name` is `CONSTANT_METHOD_DRY_RUN_RAISED_ERROR`. The fix says to read
the intercepted exception.
"""
