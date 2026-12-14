from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike


def exception_info_for_classmethod(
    owner_class: "SimpleClassLike",
    method_name: str,
) -> tuple[str, str, str]:
    """Collect what the method errors share: the class name, the method name and the context.

    Args:
        owner_class: The class that defines (or should define) the method.
        method_name: The name the method has in the class, for example `_validate`.

    Returns:
        `(class_name, method_name, context)`.
    """

    # 1. The context line
    class_name = owner_class.__name__
    context = f"Metadata validation for: {class_name}.{method_name}"
    return (
        class_name,
        method_name,
        context,
    )


_DESIGN_NOTES = """
# exception_info_for_classmethod — What the Method Errors Share

## Purpose
All errors about a classmethod show the same context line. A verifier calls this only when it has a
card to raise, so a correct class never pays for the text.

## The Names Are Given, Not Guessed
The class and the method name come from the caller. They used to be read from the bound method, which
does not exist for a method written without `@classmethod`, a data attribute or a `property`, and
whose function name may differ from the name it has in the class (a function made by a creator).

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.
"""
