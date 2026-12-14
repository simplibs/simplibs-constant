from typing import Any, NoReturn, TYPE_CHECKING
# Inners
from ._validations import raise_type_error
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleConstantProtocol


def validate_type(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    return_bool: bool = False,
) -> bool | NoReturn:
    """Check that a value is an instance of the constant's type.

    Args:
        cls: The constant class.
        value: The value to check.
        return_bool: Return `False` instead of raising.

    Returns:
        `True` for a value of the right type; `False` for another type when `return_bool` is set.
    """

    # 1. The right type: done
    if isinstance(value, cls.meta.value_type):
        return True

    # 2. Boolean mode: just say no
    if return_bool:
        return False

    # 3. The card
    raise_type_error(cls, value)


_DESIGN_NOTES = """
# validate_type — The Type Check of a Constant

## Purpose
The first half of `validate`: only the type, before the user's own rules run.

## Order
The cheap `isinstance` goes first and the success path has no other work. The card is built only
when the check failed and the caller wants an exception.
"""
