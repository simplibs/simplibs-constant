import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.sentinels import UNSET
from simplibs.constant.automate_creators._validations import validate_constant_has_default
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("default", [UNSET, None], ids=["unset", "none"])
def test_validate_constant_has_default_contract(subtests, default) -> None:
    class_name = "Price"

    exc = assert_exception_function(
        subtests,
        validate_constant_has_default,
        invalid_params=(class_name, default),
        valid_params=(class_name, 0),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_CREATOR_DEFAULT_MISSING_ERROR",
        label="default",
        expected="A default value that is neither UNSET nor None.",
        problem=f"Attempted to create constant class '{class_name}' with an invalid default value ({default!r}). Constant default values cannot be UNSET or None.",
        context=f"Dynamic creator requires a concrete non-None default value for constant '{class_name}' to infer the type of the value from it.",
        how_to_fix=(
            "Provide a concrete initial value for 'default' (e.g. 0, '', False, or a specific domain object).",
            "Do not use None as a default value: a constant never holds None.",
            "Supported optional parameters for constants: 'value_type', 'validate'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
    assert exc.value is default


@pytest.mark.parametrize("default", [0, "", False, [], 0.0, "text"], ids=["zero", "empty-text", "false", "empty-list", "zero-float", "text"])
def test_a_falsy_default_is_still_a_default(default) -> None:
    assert validate_constant_has_default("Price", default) is None
