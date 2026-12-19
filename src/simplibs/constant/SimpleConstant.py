from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base import SimpleBase
# Inners
from ._constants import ATOM_RESERVED_NAMES
from .SimpleConstantMetadata import SimpleConstantMetadata
from ._methods import validate_type as _validate_type
from ._methods import validate as _validate
from ._methods import normalize as _normalize
from ._methods import bool_or_raise_validate_error as _bool_or_raise_validate_error
# Annotations
if TYPE_CHECKING:
    from .protocols import SimpleConstantProtocol, ValidTypes


class SimpleConstant(SimpleBase):
    """Base class of every constant: one value of one type, with a default and an optional rule.

    Declare `_type`, `_default` and, if needed, a classmethod `_validate`. The class then offers
    `validate`, `validate_type`, `is_valid` and `normalize`, and creates instances that hold a value.

    Attributes:
        _type: The type of the value (a type, a union, or a flat tuple of types).
        _default: The default value; it must be an instance of `_type`.

    A default that cannot be hashed (a `list`) is refused when the first instance is made, not when the
    class is declared: such a class still serves as a validator.
    """

    __metadata_process__ = SimpleConstantMetadata
    __slots__ = ()

    __core_class__ = True
    __instantiable__ = False

    # Names a declarative class may not define, and the names closed for writing once it is finished
    __blueprint_reserved_names__ = (
        SimpleBase.__blueprint_reserved_names__
        | ATOM_RESERVED_NAMES - {"_type", "_default", "_validate", "__slots__"}
    )
    __declarative_names__ = frozenset({"_type", "_default", "_validate"})

    _type: "ValidTypes" = UNSET
    _default: Any = UNSET

    @classmethod
    def _validate(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool | None:
        """The rule of the constant; override it in a subclass. The default accepts every value.

        Return `False` (or call `bool_or_raise_validate_error`) to reject a value; `True` or `None` accept it.
        """
        return True

    @classmethod
    def validate_type(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Check that the value has the type of the constant.

        Args:
            value: The value to check.
            return_bool: Return `False` instead of raising.

        Returns:
            `True` for a value of the right type, `False` for another type when `return_bool` is set.

        Raises:
            SimpleRuntimeError: The value has another type (also a `TypeError`).
        """
        return _validate_type(cls, value, return_bool=return_bool)

    @classmethod
    def validate(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Validate a value: its type first, then the rule `_validate`.

        Args:
            value: The value to validate.
            return_bool: Return `False` instead of raising.

        Returns:
            `True` for a valid value, `False` for an invalid one when `return_bool` is set.

        Raises:
            SimpleRuntimeError: The type is wrong, the rule rejects the value (also a `ValueError`),
                or the rule raised an unexpected exception.
        """
        return _validate(cls, value, return_bool=return_bool)

    @classmethod
    def is_valid(
        cls: "SimpleConstantProtocol",
        value: Any,
    ) -> bool:
        """Tell whether a value is valid, without raising.

        Args:
            value: The value to check.

        Returns:
            `True` for a valid value, otherwise `False`.
        """
        return cls.validate(value, return_bool=True)

    @classmethod
    def normalize(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        process_none: bool = False,
    ) -> Any:
        """Return the value that may be stored.

        Args:
            value: The value to normalize.
            process_none: Replace `None` with the default instead of raising.

        Returns:
            The default for `None` (if asked), otherwise the validated value.

        Raises:
            SimpleRuntimeError: The value is `None` and `process_none` is not set, or it is invalid.
        """
        return _normalize(cls, value, process_none=process_none)

    @classmethod
    def bool_or_raise_validate_error(
        cls: "SimpleConstantProtocol",
        value: Any,
        problem: str,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Report a rejection from inside `_validate`: return `False`, or raise with the problem.

        Args:
            value: The rejected value.
            problem: What is wrong with the value.
            return_bool: Return `False` instead of raising.

        Returns:
            `False` when `return_bool` is set.

        Raises:
            SimpleRuntimeError: In the exception mode (also a `ValueError`).
        """
        return _bool_or_raise_validate_error(cls, value, problem, return_bool=return_bool)


_DESIGN_NOTES = """
# SimpleConstant — The Base of Constants

## Purpose
The user-facing class of the constant layer. It holds the declaration points (`_type`, `_default`,
`_validate`) and the five public classmethods. Each method only calls a function of `_methods/`.

## Declaration Points

| Attribute | Role |
| :-------- | :--- |
| `_type` | The type of the value; checked by `process_type` when the class is written |
| `_default` | The default value; checked by `process_default_for_constant` |
| `_validate` | The rule; checked by `process_classmethod` (signature and a dry run) |

## Methods

| Method | Role |
| :----- | :--- |
| `validate_type` | The type check only |
| `validate` | The type check, then the rule |
| `is_valid` | `validate` in boolean mode |
| `normalize` | The value to store; `None` becomes the default if asked |
| `bool_or_raise_validate_error` | For use inside `_validate`: say no in either mode |

## `return_bool`
Every check has a boolean mode that never raises. It is how the setter, the tests and user code can
ask "is this valid" without a `try`.
"""
