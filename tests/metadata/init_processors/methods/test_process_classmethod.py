from typing import Any

import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.sentinels import UNSET
from simplibs.constant import SimpleConstant
from simplibs.constant.metadata.init_processors.methods import process_classmethod

EXPECTED = dict(
    method_name="_validate",
    expected_params=("cls", "value", "return_bool"),
    expected_args_params_count=2,
    expected_args_defaults=(),
    expected_kwargs_defaults={"return_bool": False},
    expected_return_type=bool | None,
)


def rule_bare(cls, value, *, return_bool):
    return value > 0


def rule_annotated(cls, value: Any, *, return_bool: bool = False) -> bool | None:
    return value > 0


def rule_wrong_annotation(cls, value: int, *, return_bool):
    return True


def rule_wrong_default(cls, value, *, return_bool=True):
    return True


def rule_wrong_names(cls, val, *, return_bool):
    return True


def rule_crashing(cls, value, *, return_bool):
    raise KeyError("missing")


def rule_returns_text(cls, value, *, return_bool):
    return "yes"


def owner_with(raw_method, name="_validate"):
    return type("Price", (), {name: raw_method})


def run(owner, **overrides):
    return process_classmethod(owner_class=owner, **{**EXPECTED, **overrides})


def test_a_method_the_class_does_not_define_itself_is_used_as_it_is() -> None:
    class Price(SimpleConstant):
        _type = int
        _default = 5

    original = SimpleConstant.__dict__["_validate"].__func__
    before = (original.__defaults__, original.__kwdefaults__)

    bound_method = run(Price, test_value=(5,))

    assert bound_method == Price._validate
    assert (original.__defaults__, original.__kwdefaults__) == before


def test_a_valid_classmethod_gets_the_defaults_of_the_contract_injected() -> None:
    owner = owner_with(classmethod(rule_bare))

    bound_method = run(owner, test_value=(5,))

    func = bound_method.__func__
    assert func.__defaults__ == ()
    assert func.__kwdefaults__ == {"return_bool": False}
    assert func.__annotations__ == {}
    assert bound_method.__self__ is owner


def test_a_method_that_already_follows_the_contract_is_accepted() -> None:
    owner = owner_with(classmethod(rule_annotated))

    assert run(owner, test_value=(5,)) == owner._validate


def test_the_injected_defaults_make_the_method_callable_without_the_keyword() -> None:
    owner = owner_with(classmethod(rule_bare))

    run(owner, test_value=(5,))

    assert owner._validate(5) is True


@pytest.mark.parametrize(
    ("func", "error_name"),
    [
        (rule_wrong_default, "CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR"),
        (rule_wrong_names, "CONSTANT_METHOD_PARAMS_MISMATCH_ERROR"),
        (rule_crashing, "CONSTANT_METHOD_DRY_RUN_RAISED_ERROR"),
        (rule_returns_text, "CONSTANT_METHOD_RETURN_TYPE_ERROR"),
    ],
    ids=["kwargs-default", "names", "dry-run-raises", "return-type"],
)
def test_a_classmethod_that_breaks_the_contract_is_refused_with_the_error_of_what_is_wrong(func, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner_with(classmethod(func)), test_value=(5,))

    assert caught.value.error_name == error_name


@pytest.mark.parametrize(
    ("raw_method", "error_name"),
    [(rule_bare, "CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR"), (5, "CONSTANT_METHOD_NOT_CALLABLE_ERROR")],
    ids=["function", "number"],
)
def test_a_method_that_is_not_a_classmethod_is_refused_before_anything_else(raw_method, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner_with(raw_method), test_value=(5,))

    assert caught.value.error_name == error_name


def test_the_calculated_value_can_be_returned_with_the_method() -> None:
    owner = owner_with(classmethod(rule_bare))

    bound_method, calculated = run(owner, test_value=(5,), return_calculated_value=True)

    assert bound_method == owner._validate
    assert calculated is True


def test_the_verifier_of_the_outcome_gets_the_value_the_class_and_the_method() -> None:
    seen = []
    owner = owner_with(classmethod(rule_bare))

    run(owner, test_value=(5,), outcome_verifier=lambda value, cls, method: seen.append((value, cls, method)))

    assert seen == [(True, owner, owner._validate)]


def test_a_verifier_of_the_outcome_may_refuse_the_result() -> None:
    def refusing(value, cls, method):
        raise SimpleDefinitionError(error_name="OWN_REFUSAL", exception=ValueError)

    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner_with(classmethod(rule_bare)), test_value=(5,), outcome_verifier=refusing)

    assert caught.value.error_name == "OWN_REFUSAL"


def test_the_annotations_of_the_method_are_neither_checked_nor_changed() -> None:
    owner = owner_with(classmethod(rule_wrong_annotation))

    bound_method = run(owner, test_value=(5,))

    assert bound_method.__func__.__annotations__ == {"value": int}


def test_the_test_keywords_are_passed_to_the_dry_run() -> None:
    seen = []

    def rule(cls, value, *, return_bool):
        seen.append(return_bool)
        return True

    run(owner_with(classmethod(rule)), test_value=(5,), test_kwargs={"return_bool": True})

    assert seen == [True]


def test_the_return_hint_reaches_the_fix_of_the_wrong_result_type() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(owner_with(classmethod(rule_returns_text)), test_value=(5,), return_hint="OWN HINT")

    assert "OWN HINT" in caught.value.how_to_fix


def test_an_optional_method_that_is_not_defined_returns_unset_without_any_check() -> None:
    calls = []

    def verifier(**kwargs):
        calls.append(kwargs["method_name"])
        return False, UNSET

    result = run(owner_with(classmethod(rule_crashing)), classmethod_verifier=verifier)

    assert result is UNSET
    assert calls == ["_validate"]


def test_an_optional_method_that_is_not_defined_returns_two_unsets_when_the_value_is_asked() -> None:
    result = run(
        owner_with(classmethod(rule_crashing)),
        return_calculated_value=True,
        classmethod_verifier=lambda **kwargs: (False, UNSET),
    )

    assert result == (UNSET, UNSET)
