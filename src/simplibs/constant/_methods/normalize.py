from typing import Any, TYPE_CHECKING
# Inners
from ._validations import raise_missing_value_error
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleConstantProtocol


def normalize(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    process_none: bool = False,
) -> Any:
    """Return the value to store: the default for `None` (if asked), otherwise the validated value.

    Args:
        cls: The constant class.
        value: The value to normalize.
        process_none: Replace `None` with the default instead of raising.

    Returns:
        The default for `None` (if asked), otherwise the value itself after it passed validation.
    """

    # 1. `None` is never stored
    if value is None:
        if process_none:
            return cls.meta.default
        raise_missing_value_error(cls)

    # 2. A value of the right type that equals the default needs no validation
    default = cls.meta.default
    try:
        if type(value) is type(default) and value == default:
            return value
    except Exception:
        pass

    # 3. Anything else is validated
    cls.validate(value)

    # 4. The value
    return value


_DESIGN_NOTES = """
# normalize — What May Be Stored

## Purpose
Used by every write (`plan_state`) before a value is stored.

## The Default Shortcut
A value of the right type that equals the default is returned at once (the value itself, not the object of
the default: the default of the class is never handed out to an instance's caller), because the default was
already checked when the class was written. The type is checked first, because equality alone lets
another type through (`0 == 0.0`, `True == 1`). The comparison can fail for exotic types, and then
the value is validated normally.
"""
