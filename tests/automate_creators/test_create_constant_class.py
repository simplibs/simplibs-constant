import pytest
from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.constant import SimpleConstant, create_constant_class
from simplibs.sentinels import UNSET


def positive(cls, value, *, return_bool=False):
    return value > 0


def test_the_created_class_is_a_constant_with_the_given_name_and_default() -> None:
    price = create_constant_class("Price", 5)

    assert price.__name__ == "Price"
    assert issubclass(price, SimpleConstant)
    assert price.meta.default == 5
    assert price().value == 5


@pytest.mark.parametrize(
    ("default", "value_type"),
    [(5, int), ("text", str), (1.5, float), (True, bool), ((1, 2), tuple)],
    ids=["int", "text", "float", "bool", "tuple"],
)
def test_the_type_is_taken_from_the_default_when_it_is_not_given(default, value_type) -> None:
    assert create_constant_class("Price", default).meta.value_type is value_type


def test_a_given_type_is_used_instead_of_the_type_of_the_default() -> None:
    number = create_constant_class("Number", 5, value_type=int | float)

    assert number.meta.value_type == int | float
    assert number.is_valid(1.5) is True
    assert number.is_valid("x") is False


def test_a_rule_given_as_a_function_becomes_the_validation_of_the_class() -> None:
    price = create_constant_class("Price", 5, validate=positive)

    assert price.is_valid(3) is True
    assert price.is_valid(-3) is False


def test_a_rule_given_as_a_lambda_is_wrapped() -> None:
    price = create_constant_class("Price", 5, validate=lambda value: value > 0)

    assert price.is_valid(3) is True
    assert price.is_valid(-3) is False


def test_a_class_without_a_rule_accepts_every_value_of_its_type() -> None:
    assert create_constant_class("Price", 5).is_valid(-100) is True


def test_a_class_is_created_again_on_every_call() -> None:
    assert create_constant_class("Price", 5) is not create_constant_class("Price", 5)


@pytest.mark.parametrize("class_name", [5, None, "", "   "], ids=["number", "none", "empty", "blank"])
def test_a_class_name_that_is_not_a_non_empty_string_is_refused(class_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class(class_name, 5)

    assert caught.value.error_name == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


@pytest.mark.parametrize("default", [None, UNSET], ids=["none", "unset"])
def test_a_default_that_is_none_or_unset_is_refused(default) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("Price", default)

    assert caught.value.error_name == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"


def test_a_bad_class_name_is_reported_before_a_bad_default() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("", None)

    assert caught.value.error_name == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


def test_the_rules_of_a_declared_class_apply_to_the_created_class_as_well() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("Price", "text", value_type=int)

    assert caught.value.error_name == "CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR"

    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("Price", -1, validate=positive)

    assert caught.value.error_name == "CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR"

    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("bad_name", 5)

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"


def test_a_rule_with_a_wrong_signature_is_refused() -> None:
    def wrong(first, second):
        return True

    with pytest.raises(SimpleDefinitionError) as caught:
        create_constant_class("Price", 5, validate=wrong)

    assert caught.value.error_name == "CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR"


def test_a_named_function_with_one_argument_works_like_a_lambda() -> None:
    def positive(value):
        return value > 0

    price = create_constant_class("Price", 5, validate=positive)

    assert price.is_valid(3) is True
    assert price.is_valid(-3) is False


def test_the_class_belongs_to_the_module_of_the_caller() -> None:
    price = create_constant_class("Price", 5)

    assert price.__module__ == __name__


def test_the_card_of_a_rejected_value_shows_the_code_of_the_rule_of_the_user() -> None:
    def positive(value):
        return value > 0

    price = create_constant_class("Price", 5, validate=positive)

    with pytest.raises(SimpleRuntimeError) as caught:
        price.validate(-1)

    assert "return value > 0" in str(caught.value.how_to_fix)
    assert "return validate(value)" not in str(caught.value.how_to_fix)


def test_a_default_with_a_hostile_equality_is_accepted() -> None:
    class Hostile(int):
        def __eq__(self, other):
            raise RuntimeError("no ==")

        __hash__ = int.__hash__

    default = Hostile(5)

    assert create_constant_class("Price", default).meta.default is default


def test_the_created_class_gives_instances_without_a_dict() -> None:
    price = create_constant_class("Price", 10)()

    assert not hasattr(price, "__dict__")
    with pytest.raises(AttributeError):
        price.note = "x"


def test_the_module_can_be_given_and_is_then_not_taken_from_the_caller() -> None:
    price = create_constant_class("Price", 1, module="shop.prices")

    assert price.__module__ == "shop.prices"
