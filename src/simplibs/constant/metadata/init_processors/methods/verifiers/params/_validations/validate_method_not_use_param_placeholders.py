from simplibs.base.exceptions import SimpleDefinitionError


def validate_method_not_use_param_placeholders(
    has_varargs: bool,
    has_varkwargs: bool,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the method does not use `*args` or `**kwargs`.

    Args:
        has_varargs: The method has `*args`.
        has_varkwargs: The method has `**kwargs`.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a method with placeholders reaches the card
    if has_varargs or has_varkwargs:
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 Name the placeholders
        tokens = []
        if has_varargs:
            tokens.append("*args")
        if has_varkwargs:
            tokens.append("**kwargs")
        joined = ", ".join(tokens)

        # 1.3 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR",
            label=method_name,
            value=joined,
            expected="Explicitly named parameters.",
            problem=f"'{class_name}.{method_name}' uses prohibited placeholders: {joined}.",
            context=context,
            how_to_fix=(
                f"Remove '{joined}' from the method signature.",
                "Declare each parameter explicitly by its exact semantic name.",
            ) + expected_structure,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_method_not_use_param_placeholders — No `*args` and `**kwargs`

## Purpose
The engine compares the parameters by name, so each one has to be declared explicitly.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR`. The fix names the placeholders
to remove.
"""
