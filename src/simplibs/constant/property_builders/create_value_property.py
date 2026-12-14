from typing import Optional, TYPE_CHECKING
# Inners
from .value_helpers import create_value_getter, create_value_setter
from .value_helpers._validations import raise_locked_value_error
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleMetadataLike


def create_value_property(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
    path: Optional[tuple[str, ...]] = None,
) -> property:
    """Create the `value` property of an instance class.

    Args:
        meta: The metadata of the constant class.
        mutable: Add a setter.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A property whose setter always refuses for an immutable instance, otherwise a normal one.
    """

    # 1. The getter
    getter = create_value_getter(meta, path)

    # 2. The text of the property
    doc_string = (
        f"Value of type `{meta.value_type_name}`.\n\n"
        f"Getter returns the value "
        f"{'of this element' if path is None else 'of the inner element'}.\n"
    )

    # 3. Immutable: the setter only gives the error of the library
    if not mutable:
        def immutable_setter(self, value):
            raise_locked_value_error(value, self)

        return property(
            fget=getter,
            fset=immutable_setter,
            doc=doc_string + "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR.",
        )

    # 4. Mutable: add the setter and its description
    setter = create_value_setter(meta, path)
    doc_string += (
        "The setter normalizes the value, stores it, and "
        "triggers an update cascade upwards."
    )

    # 5. The property with a setter
    return property(
        fget=getter,
        fset=setter,
        doc=doc_string,
    )


_DESIGN_NOTES = """
# create_value_property — The `value` Property

## Purpose
Builds the property in one place for both uses: the atom class of a constant (`path=None`) and, in
the layers above, an inner node reached through a path.

## Immutable Means a Refusing Setter
An immutable instance gets a setter that only raises `CONSTANT_VALUE_LOCKED_ERROR` (text for an immutable
instance), so assignment fails with the error of the library and not with Python's bare `AttributeError`.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.

"""
