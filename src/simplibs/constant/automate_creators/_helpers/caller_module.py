import sys
from types import FrameType

# Frames of these packages belong to the library, not to the caller
_LIBRARY_PREFIXES = ("simplibs.constant", "simplibs.object")


def caller_module() -> str:
    """The name of the first module up the stack that is not a creator of the library."""
    frame: FrameType | None = sys._getframe(1)
    while frame is not None:
        name = frame.f_globals.get("__name__", "__main__")
        if not any(name == p or name.startswith(f"{p}.") for p in _LIBRARY_PREFIXES):
            return name
        frame = frame.f_back
    return "__main__"


_DESIGN_NOTES = """
# caller_module — The Module That Called a Creator

## Purpose
`create_constant_class` makes a class on behalf of its caller, and the class should belong to the module of
that caller (`__module__`), so that `repr`, pickling and documentation name the right place.

## How
It walks up the stack and returns the first module that is not part of the library (`simplibs.constant`,
`simplibs.object`). The package is compared by its whole name, so a module of a user called
`simplibs.objectives` is not taken for the library. When nothing is found, the answer is `__main__`.
"""
