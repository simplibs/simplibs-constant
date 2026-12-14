from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def exception_info_for_default(
    owner_class: "SimpleClassLike",
) -> tuple[str, str]:
    """Collect what the `_default` errors share: the class name and the context.

    Args:
        owner_class: The constant class.

    Returns:
        `(class_name, context)`.
    """

    # 1. The names for the message
    attribute_name = "_default"
    class_name = owner_class.__name__

    # 2. The context line
    context = f"Metadata validation for: {class_name}.{attribute_name}"
    return (
        class_name,
        context,
    )


_DESIGN_NOTES = """
# exception_info_for_default — What the `_default` Errors Share

## Purpose
The two errors about `_default` show the same context line. Each has its own `error_name`, so the
helper returns only the shared facts.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.

"""
