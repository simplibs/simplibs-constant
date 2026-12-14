import typing

import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import raise_type_refuses_isinstance
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(("member", "type_name"), [(typing.Any, "Any"), (str, "str")], ids=["any", "class"])
def test_raise_type_refuses_isinstance_contract(subtests, member, type_name) -> None:
    owner = type("Price", (), {})
    intercepted = TypeError("cannot be used")
    acceptable_definitions = (
        "Acceptable definitions:",
        "class Price(SimpleConstant):",
        "    _type = int",
        "    _type = int | str",
        "    _type = (int, str)",
        "    ...",
    )

    exc = assert_exception_function(
        subtests,
        raise_type_refuses_isinstance,
        invalid_params=(member, intercepted, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_NOT_VALID_ERROR",
        label="_type",
        value=member,
        problem=f"The type '{type_name}' cannot be used with 'isinstance' (cannot be used).",
        expected="A type that 'isinstance' accepts, because every value is checked with it.",
        how_to_fix=(
            "For 'typing.Any' use 'object': every value is an instance of it.",
            "For a 'Protocol' add the decorator '@runtime_checkable', or use a real class.",
            "A 'TypedDict' cannot be checked with 'isinstance': use 'dict'.",
            "Replace the type, or remove it from the union or the tuple.",
        ) + acceptable_definitions,
        context="Metadata validation for: Price._type",
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
