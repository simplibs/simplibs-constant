import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant.metadata.atom_class._validations import raise_value_not_hashable_error
from simplibs.exception.testing import assert_exception_function


class Price:
    pass


@pytest.mark.parametrize("value", [[1], {"a": 1}, {1, 2}], ids=["list", "dict", "set"])
def test_raise_value_not_hashable_error_contract(subtests, value) -> None:
    original = TypeError(f"unhashable type: '{type(value).__name__}'")

    exc = assert_exception_function(
        subtests,
        raise_value_not_hashable_error,
        invalid_params=(Price, value, original),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALUE_NOT_HASHABLE_ERROR",
        label="value",
        value=value,
        expected="A hashable value (int, str, tuple, frozenset, ...).",
        problem=f"A value of type '{type(value).__name__}' cannot be hashed, so an instance of 'Price' cannot hold it.",
        context=f"Price.value = {value!r}",
        how_to_fix=(
            "Use an immutable value: a tuple instead of a list, a frozenset instead of a set.",
            "A value that cannot be hashed is a mutable one; the instance keeps the very object it receives, "
            "so a later change of it would change the value without any check.",
            "The class itself accepts such values in 'validate', 'is_valid' and 'normalize'.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
    assert exc.__cause__ is original
