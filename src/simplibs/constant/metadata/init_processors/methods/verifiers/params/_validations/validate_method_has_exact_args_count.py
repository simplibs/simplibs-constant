from simplibs.base.exceptions import SimpleDefinitionError


def validate_method_has_exact_args_count(
    expected_args_count: int,
    actual_args_count: int,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check the number of positional parameters of the method.

    Args:
        expected_args_count: The expected count.
        actual_args_count: The actual count.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a wrong count reaches the card
    if actual_args_count != expected_args_count:
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_ARGS_COUNT_ERROR",
            label=method_name,
            value=actual_args_count,
            expected=str(expected_args_count),
            problem="Incorrect number of positional arguments.",
            context=context,
            how_to_fix=(
                "Ensure all required positional parameters are declared after 'cls'.",
                "Verify that the classmethod signature matches the expected framework definition.",
            ) + expected_structure,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_method_has_exact_args_count — The Right Number of Positional Parameters

## Purpose
Called by `verify_params` after the names have been checked.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_ARGS_COUNT_ERROR`. The fix says to declare the missing
parameters after `cls`.
"""
