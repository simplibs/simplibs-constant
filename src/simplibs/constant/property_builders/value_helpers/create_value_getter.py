from typing import Any, TYPE_CHECKING, Callable
from operator import attrgetter
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike, SimpleInstanceLike, PathTuple


def create_value_getter(
    meta: "SimpleMetadataLike",
    path: "PathTuple | None",
) -> Callable:
    """Create the getter of the `value` property.

    Args:
        meta: The metadata of the constant class.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A function that returns `_value`, or the `value` of the inner instance.
    """

    # 1. The instance itself: its own `_value`
    if path is None:
        def getter(self: "SimpleInstanceLike") -> Any:
            return self._value
    else:
        # 2. A path: read `.value` of the inner instance
        get_inner_instance = attrgetter(".".join(path))
        def getter(self: "SimpleInstanceLike") -> Any:
            return get_inner_instance(self).value

    # 3. Annotate the return type with the type of the constant
    getter.__annotations__ = {"return": meta.value_type}
    return getter


_DESIGN_NOTES = """
# create_value_getter — Reading the Value

## Purpose
Two getters in one function, chosen once when the class is built: no condition runs on each read.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.

"""
