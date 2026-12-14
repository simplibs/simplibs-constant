import pytest
from simplibs.constant._tools import format_type_name
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.default._validations import validate_default_matches_annotation
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "default_value, expected_type",
    [("text", int), (1.5, int), (5, str), (None, int), (5, str | bytes), ([1], (int, str))],
    ids=["text-for-int", "float-for-int", "int-for-str", "none-for-int", "int-for-union", "list-for-tuple-of-types"],
)
def test_validate_default_matches_annotation_contract(subtests, default_value, expected_type) -> None:
    owner = OWNER
    class_name = "Price"
    attribute_name = "_default"
    context = f"Metadata validation for: {class_name}.{attribute_name}"

    exc = assert_exception_function(
        subtests,
        validate_default_matches_annotation,
        invalid_params=(default_value, expected_type, owner),
        valid_params=(5, int, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR",
        label="_default",
        value=default_value,
        problem="The default value does not match the declared type.",
        expected=f"A value of type {format_type_name(expected_type)}.",
        how_to_fix=(
            f"Change '_default' to match {format_type_name(expected_type)}.",
            "Or update '_type' to include the value's type.",
            "Constants require a type‑compliant default value.",
        ),
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
