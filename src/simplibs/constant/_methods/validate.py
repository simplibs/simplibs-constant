import logging
from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleBaseError
# Inners
from ._validations import raise_invalid_return_error, raise_unexpected_validation_error, raise_validation_error
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleConstantProtocol


_logger = logging.getLogger("simplibs.constant")


def validate(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    return_bool: bool = False,
) -> bool | NoReturn:
    """Validate a value: first its type, then the user's rule `_validate`.

    Args:
        cls: The constant class.
        value: The value to validate.
        return_bool: Return `False` instead of raising.

    Returns:
        `True` for a valid value; `False` for an invalid one when `return_bool` is set. A rule that answers with
        something other than `True`, `False` or `None` is a mistake: a card, or `False` in the boolean mode.
    """

    # 1. Both checks in one expression; the rule runs only after the type check passed
    try:
        result = (
            cls.validate_type(value, return_bool=return_bool)
            and cls.meta.validate(value, return_bool=return_bool)
        )

    # 2. An exception inside the checks
    except Exception as e:
        # 2.1 Boolean mode: an exception means the value is not valid
        if return_bool:
            # The answer is `False`, but a bug inside the rule should not vanish without a trace
            if not isinstance(e, SimpleBaseError):
                _logger.debug("Validation of %r raised in %s", value, cls.__name__, exc_info=True)
            return False

        # 2.2 The user raised a library error on purpose: let it through
        if isinstance(e, SimpleBaseError):
            raise

        # 2.3 Any other exception is wrapped in a card
        raise_unexpected_validation_error(cls, value, e)

    # 3. `True` and `None` accept the value
    if result is True or result is None:
        return True

    # 4. `False` rejects it
    if result is False:
        if return_bool:
            return False
        raise_validation_error(cls, value)

    # 5. Anything else is a mistake in the rule
    if return_bool:
        return False
    raise_invalid_return_error(cls, value, result)

_DESIGN_NOTES = """
# validate — Type First, Then the Rule

## Purpose
The public `validate` of a constant. It joins `validate_type` and the user's `_validate` (kept in
`meta.validate`) and gives all failures one form.

## Four Outcomes of the Rule
- It returns `True` or `None`: the value is accepted.
- It returns `False`: `raise_validation_error` shows the source of the rule.
- It returns anything else (`0`, `''`, a list): a mistake in the rule, `raise_invalid_return_error`; in
boolean mode `False`. A condition such as `value and value > 0` is the usual cause.
- It raises: a `SimpleBaseError` is let through unchanged; anything else becomes
`raise_unexpected_validation_error` with the original exception attached.

## `return_bool`
In boolean mode no exception leaves the function, whatever the rule did.

## The Result
The result is `True` or `False` in every mode. Only `False` is a rejection, so `None` from the rule
counts as `True`; `is_valid` relies on that.
"""
