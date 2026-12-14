from typing import Any, get_args
from types import UnionType


def format_type_name(value_type: Any) -> str:
    """Write a type, a union or a tuple of types as text, for messages.

    Args:
        value_type: A class, a union (`int | str`), a tuple of classes, or any other annotation.

    Returns:
        `int`, `int | E1`, `int | str`, `bool | None`: the names of the classes, joined by ` | `.
    """

    # 1. A union or a tuple: the names of its members
    if isinstance(value_type, UnionType):
        return " | ".join(format_type_name(member) for member in get_args(value_type))
    if isinstance(value_type, tuple):
        return " | ".join(format_type_name(member) for member in value_type)

    # 2. `None` in a union is the class `NoneType`; it is written as `None`
    if value_type is type(None):
        return "None"

    # 3. A class: its own name, without the module
    if isinstance(value_type, type):
        return value_type.__name__

    # 4. Anything else (a string annotation): what Python shows
    return str(value_type)


_DESIGN_NOTES = """
# format_type_name — One Way to Write a Type

## Purpose
Every card that names a type uses this function, so one type has one text: `int | E1` and not `'E1'`
in one card, `int | __main__.E1` in another and `<class 'int'>` in a third.

## Rules
- A union and a tuple give the names of their members joined by ` | `.
- `NoneType` gives `None`.
- A class gives `__name__`, without the module.
- Anything else gives `str(...)`.

## `isinstance`, Not `hasattr(__name__)`
Since Python 3.14 a union has `__name__` too, so the check is `isinstance(value_type, type)`.
"""
