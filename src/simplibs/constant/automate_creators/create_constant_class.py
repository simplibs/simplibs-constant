from typing import Any, Callable, TYPE_CHECKING
from simplibs.sentinels import UNSET, UnsetType
# Outers
from .. import SimpleConstant
# Inners
from ._helpers import caller_module, process_validate
from ._validations import validate_class_name_is_str, validate_constant_has_default
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleClassLike


def create_constant_class(
    class_name: str,
    default: Any,
    value_type: type | UnsetType = UNSET,
    validate: Callable | UnsetType = UNSET,
    module: str | None = None,
) -> "SimpleClassLike":
    """Dynamically creates a SimpleConstant leaf subclass.

    Args:
        class_name: Target name of the generated class.
        default: Mandatory initial default value for the constant.
        value_type: Explicit value type override; if UNSET, inferred from default type.
        module: `__module__` of the new class; the module of the caller if not given.
        validate: Optional rule: a callable with one positional argument, or a function `(cls, value, *, return_bool)`.

    Returns:
        Newly created SimpleConstant subclass blueprint.

    Raises:
        SimpleDefinitionError: If class_name is invalid, the default is UNSET or None, or `validate` cannot be used.
    """

    # 1. Parameter boundary validations
    if not (
        isinstance(class_name, str)
        and class_name.strip()
        and default is not None
        and default is not UNSET
    ):
        validate_class_name_is_str(class_name)
        validate_constant_has_default(class_name, default)

    # 2. Infer value type if omitted
    if value_type is UNSET:
        value_type = type(default)

    # 3. Prepare class namespace blueprint
    namespace = {
        "__module__": module or caller_module(),
        "__slots__": (),
        "_default": default,
        "_type": value_type,
    }

    # 4. Attach normalized validation handler if provided
    if validate is not UNSET:
        # noinspection PyTypeChecker
        _validate = process_validate(validate, class_name)
        namespace["_validate"] = classmethod(_validate)

    # 5. Dynamically instantiate subclass and return
    new_class = type(class_name, (SimpleConstant,), namespace)
    new_class: "SimpleClassLike"
    return new_class


_DESIGN_NOTES = """
# create_constant_class — Creator Engine

## Purpose
Dynamically constructs a `SimpleConstant` subclass at runtime without requiring explicit class 
statement declarations. Used for generating atomic leaf node blueprints programmatically.

## Execution Workflow
1. Validates `class_name` and ensures `default` is non-UNSET using guard functions.
2. Infers `_type` from `type(default)` if `value_type` is `UNSET`.
3. Constructs the namespace dictionary: `__module__` of the caller, `__slots__ = ()`, `_default` and `_type`.
4. Wraps and attaches `_validate` as a `classmethod` if a validation callable was provided.
5. Invokes `type(class_name, (SimpleConstant,), namespace)` to create the class definition.

## `__slots__ = ()`
The class declares it, like a class written by hand is advised to, so its instances have no `__dict__` and
refuse an attribute that is not theirs.

## Framework Usage
- Called directly by developers, or by a layer above for its leaf nodes.
"""
