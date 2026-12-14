from simplibs.base.exceptions import SimpleDefinitionError


def validate_method_param_match_expected(
    method_params: tuple[str, ...],
    expected_params: tuple[str, ...],
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the parameter names and their order match the expected signature.

    Args:
        method_params: The names the method declares.
        expected_params: The expected names.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a different signature reaches the card
    if method_params != expected_params:
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_PARAMS_MISMATCH_ERROR",
            label=method_name,
            value=method_params,
            expected=repr(expected_params),
            problem="Parameter names or their order do not match the expected signature.",
            context=context,
            how_to_fix=(
                "Adjust the method signature to match the expected parameter layout.",
                "The first parameter must always be 'cls'.",
                "All other parameters must match the names in the expected structure below.",
            ) + expected_structure,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_method_param_match_expected — Parameter Names and Order

## Purpose
The first step of the signature check.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_PARAMS_MISMATCH_ERROR`. The fix says `cls` comes first and
the rest follow the expected names.
"""
