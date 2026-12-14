import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.calculation import verify_calculation


def add(cls, left, right):
    return left + right


def crashing(cls, value):
    raise KeyError("missing")


def returns_text(cls, value):
    return "text"


def returns_nothing(cls, value):
    return None


def bound(func):
    return classmethod(func).__get__(None, type("Price", (), {}))


OWNER = type("Price", (), {})


def calc(method, test_value, expected_type, **extra):
    return verify_calculation(
        owner_class=OWNER,
        method_name="_validate",
        bound_method=method,
        test_value=test_value,
        expected_return_type=expected_type,
        **extra,
    )


def test_the_method_is_called_with_the_test_values_and_its_result_is_returned() -> None:
    assert calc(bound(add), (2, 3), int) == 5


@pytest.mark.parametrize(("func", "expected_type"), [(add, int | float), (returns_nothing, bool | None)], ids=["union", "union-with-none"])
def test_a_result_of_a_type_in_the_union_is_accepted(func, expected_type) -> None:
    test_value = (1, 2) if func is add else (1,)

    calc(bound(func), test_value, expected_type)


def test_an_exception_of_the_method_is_refused_with_the_dry_run_error_that_keeps_the_original() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        calc(bound(crashing), (1,), int)

    assert caught.value.error_name == "CONSTANT_METHOD_DRY_RUN_RAISED_ERROR"
    assert isinstance(caught.value.exception, KeyError)


def test_a_result_of_another_type_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        calc(bound(returns_text), (1,), int)

    assert caught.value.error_name == "CONSTANT_METHOD_RETURN_TYPE_ERROR"
    assert caught.value.value == "text"
    assert isinstance(caught.value, TypeError)


def test_the_verifier_of_the_outcome_gets_the_result_the_class_and_the_method() -> None:
    seen = []
    method = bound(add)

    calc(method, (2, 3), int, outcome_verifier=lambda value, cls, func: seen.append((value, cls, func)))

    assert seen == [(5, OWNER, method)]


def test_the_verifier_of_the_outcome_is_not_asked_when_the_type_is_wrong() -> None:
    seen = []

    with pytest.raises(SimpleDefinitionError):
        calc(bound(returns_text), (1,), int, outcome_verifier=lambda *args: seen.append(args))

    assert seen == []


def test_a_verifier_of_the_outcome_may_refuse_the_result() -> None:
    def refusing(value, cls, func):
        raise SimpleDefinitionError(error_name="OWN_REFUSAL", exception=ValueError)

    with pytest.raises(SimpleDefinitionError) as caught:
        calc(bound(add), (2, 3), int, outcome_verifier=refusing)

    assert caught.value.error_name == "OWN_REFUSAL"


def test_the_test_keywords_are_passed_to_the_method() -> None:
    def with_keyword(cls, value, *, return_bool=False):
        return return_bool

    assert calc(bound(with_keyword), (1,), bool, test_kwargs={"return_bool": True}) is True


def test_the_card_of_a_dry_run_error_names_the_given_method() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        calc(bound(crashing), (1,), int)

    assert caught.value.context == "Metadata validation for: Price._validate"


def test_the_return_hint_is_in_the_fix_of_a_wrong_result_type() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        calc(bound(returns_text), (1,), int, return_hint="OWN HINT")

    assert "OWN HINT" in caught.value.how_to_fix
