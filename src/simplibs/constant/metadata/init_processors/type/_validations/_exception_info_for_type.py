from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def _exception_info_for_type(
    owner_class: "SimpleClassLike",
) -> tuple[str, str, tuple[str, ...]]:
    """Collect what the `_type` errors share: the class name, the context and the accepted forms.

    Args:
        owner_class: The constant class.

    Returns:
        `(class_name, context, acceptable_definitions)`; the last is a tuple of text lines.
    """

    # 1. The names for the message
    attribute_name = "_type"
    class_name = owner_class.__name__

    # 2. The nearest core parent, for the example
    class_parent = next(
        (
            base.__name__
            for base in owner_class.__mro__[1:]
            if base.__dict__.get("__core_class__", False) and base.__name__ != "SimpleBase"
        ),
        "SimpleConstant",
    )

    # 3. The context line
    context = f"Metadata validation for: {class_name}.{attribute_name}"

    # 4. The example of valid definitions
    acceptable_definitions = (
        "Acceptable definitions:",
        f"class {class_name}({class_parent}):",
        f"    {attribute_name} = int",
        f"    {attribute_name} = int | str",
        f"    {attribute_name} = (int, str)",
        "    ...",
    )
    return (
        class_name,
        context,
        acceptable_definitions,
    )


_DESIGN_NOTES = """
# _exception_info_for_type — What the `_type` Errors Share

## Purpose
The seven errors about `_type` show the same context and the same list of valid definitions. They
are built once here. Each error has its own `error_name`, so the helper does not return one.

## The Example Uses the Real Parent
The example class derives from the nearest core parent (for example `SimpleObject`), not always from
`SimpleConstant`, so the shown code is valid for the class being defined.
"""
