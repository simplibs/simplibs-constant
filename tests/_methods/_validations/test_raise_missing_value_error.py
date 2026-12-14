import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods._validations import raise_missing_value_error
from simplibs.exception.testing import assert_exception_function


class Age(SimpleConstant):
    _type = int
    _default = 5


class Name(SimpleConstant):
    _type = (str, bytes)
    _default = "x"


@pytest.mark.parametrize("cls", [Age, Name], ids=["int", "tuple-of-types"])
def test_raise_missing_value_error_contract(subtests, cls) -> None:
    class_name = cls.__name__
    expected_type = cls.meta.value_type_name

    exc = assert_exception_function(
        subtests,
        raise_missing_value_error,
        invalid_params=(cls,),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALUE_IS_NONE_ERROR",
        label="value",
        expected=f"A valid instance of type '{expected_type}' (not None).",
        value=None,
        problem=f"The class '{class_name}' requires a concrete value, but received None.",
        context=f"Normalization phase for '{class_name}' rejected a None value because a constant never holds None.",
        how_to_fix=(
            "Provide a valid value or an instance of the required type.",
            "If you want the system to automatically substitute the default value when None is provided, call the method with 'process_none=True'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
