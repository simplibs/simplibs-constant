from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike


def expected_structure_for_classmethod(
    owner_class: "SimpleClassLike",
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
) -> tuple[str, ...]:
    """Build the lines that show the expected shape of a classmethod.

    Args:
        owner_class: The class that defines (or should define) the method.
        method_name: The name the method has in the class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.

    Returns:
        The lines of an example class with the method.
    """

    # 1. The class and its parent, as the author wrote them
    class_name = owner_class.__name__
    class_parent = owner_class.__bases__[0].__name__

    # 2. The signature, with `*` before the keyword-only parameters
    args_params = ", ".join(expected_params[:expected_args_params_count])
    kwargs_params = ", ".join(expected_params[expected_args_params_count:])
    params_signature = (
        f"{args_params}"
        + (f", *, {kwargs_params}" if kwargs_params else "")
    )

    # 3. The example
    expected_structure = (
        "Expected structure:",
        f"class {class_name}({class_parent}):",
        "    ...",
        "    @classmethod",
        f"    def {method_name}({params_signature}):",
        "        ...",
    )
    return expected_structure


_DESIGN_NOTES = """
# expected_structure_for_classmethod — The Example in the Fix

## Purpose
Every verifier ends its fix with the code the author should write. The example is built from the
contract, so it always matches what is checked.

## The Parent Is the Real Parent
The example derives from `owner_class.__bases__[0]`, the class the author derived from, so a layer
built on this library shows its own root class and this module names none of them.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.
"""
