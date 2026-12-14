import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.classmethod import verify_classmethod

PARAMS = ("cls", "value", "return_bool")


def rule(cls, value, return_bool=False):
    return True


def run(owner, name="_validate"):
    return verify_classmethod(name, owner, PARAMS, 2)


def test_a_method_that_the_class_does_not_define_itself_is_taken_from_the_parent_and_not_checked() -> None:
    parent = type("Parent", (), {"_validate": classmethod(rule)})
    child = type("Child", (parent,), {})

    need_validations, bound_method = run(child)

    assert need_validations is False
    assert bound_method == child._validate


def test_a_classmethod_defined_in_the_class_itself_is_returned_bound_and_to_be_checked() -> None:
    owner = type("Price", (), {"_validate": classmethod(rule)})

    need_validations, bound_method = run(owner)

    assert need_validations is True
    assert bound_method == owner._validate
    assert bound_method.__self__ is owner


@pytest.mark.parametrize(
    ("raw_method", "error_name"),
    [
        (rule, "CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR"),
        (staticmethod(rule), "CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR"),
        (5, "CONSTANT_METHOD_NOT_CALLABLE_ERROR"),
        ("text", "CONSTANT_METHOD_NOT_CALLABLE_ERROR"),
    ],
    ids=["function", "staticmethod", "number", "text"],
)
def test_a_method_that_is_not_a_classmethod_is_refused_with_the_error_of_what_is_wrong(raw_method, error_name) -> None:
    owner = type("Price", (), {"_validate": raw_method})

    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner)

    assert caught.value.error_name == error_name
    assert caught.value.value is raw_method
    assert isinstance(caught.value, TypeError)


def test_the_error_shows_the_expected_structure_of_the_method() -> None:
    owner = type("Price", (), {"_validate": rule})

    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner)

    assert "Expected structure:" in str(caught.value.how_to_fix)
    assert "def _validate(cls, value, *, return_bool):" in str(caught.value.how_to_fix)


def test_the_card_of_a_missing_classmethod_names_the_class_and_the_attribute() -> None:
    owner = type("Price", (), {"_validate": 5})

    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner)

    assert caught.value.context == "Metadata validation for: Price._validate"
    assert "<UnknownClass>" not in str(caught.value.how_to_fix)
