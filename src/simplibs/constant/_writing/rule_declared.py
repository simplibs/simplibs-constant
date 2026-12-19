from typing import Any
from weakref import WeakKeyDictionary

_CACHE: "WeakKeyDictionary[type, bool]" = WeakKeyDictionary()


def rule_declared(owner_class: Any) -> bool:
    """Tell whether a class declares a rule `_validate` of its own.

    Args:
        owner_class: The declared constant or composite class.

    Returns:
        `True` when `_validate` is defined by the author of the class or of one of its parents (not by
        the library's base class), otherwise `False`.
    """

    # 1. Known already: the answer for a class never changes
    try:
        return _CACHE[owner_class]
    except KeyError:
        pass

    # 2. The first class in the order of inheritance that defines `_validate`
    declared = False
    for klass in owner_class.__mro__:
        defined = vars(klass)
        if "_validate" in defined:
            declared = not defined.get("__core_class__", False)
            break

    # 3. Remember it
    _CACHE[owner_class] = declared
    return declared


_DESIGN_NOTES = """
# rule_declared — Is There a Rule of the Author's

## Purpose
Tells the write whether the value that a composite calculates has to pass a rule. A class that did not
declare `_validate` has only the rule of the library, which accepts everything, so running it would only
cost time. The type of the result is checked in every case.

## How It Decides
It walks the classes in the order of inheritance and stops at the first one that defines `_validate`.
The library's own core classes (`SimpleConstant`, `SimpleObject`) are marked `__core_class__`, so a rule
found there means "no rule of the author's". A class made by `create_constant_class(validate=...)` or by
`create_simple_object(validate=...)` defines `_validate`, so it counts as declared.

## Cache
The answer for a class never changes, so it is kept per class. The cache holds the classes weakly: a class
made for one test or one call can still be collected.
"""
