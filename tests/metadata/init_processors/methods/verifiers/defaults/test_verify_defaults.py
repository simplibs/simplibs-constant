from typing import Any

import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.defaults import verify_defaults

PARAMS = ("cls", "value", "return_bool")
OWNER = type("Price", (), {})


def bound(func):
    return classmethod(func).__get__(None, OWNER)


def bare(cls, value, *, return_bool):
    return True


def annotated_right(cls, value: Any, *, return_bool: bool) -> bool | None:
    return True


def annotated_wrong(cls, value: int, *, return_bool: bool = False) -> str:
    return True


def default_right(cls, value, *, return_bool=False):
    return True


def default_wrong(cls, value, *, return_bool=True):
    return True


def args_default_given(cls, value=1, *, return_bool=False):
    return True


def run(func, args_defaults=(), kwargs_defaults=None):
    return verify_defaults(
        owner_class=OWNER,
        method_name="_validate",
        bound_method=bound(func),
        expected_params=PARAMS,
        expected_args_params_count=2,
        expected_args_defaults=args_defaults,
        expected_kwargs_defaults={"return_bool": False} if kwargs_defaults is None else kwargs_defaults,
    )


@pytest.mark.parametrize("func", [bare, annotated_right, default_right], ids=["bare", "annotated", "default"])
def test_a_method_that_follows_the_contract_passes(func) -> None:
    assert run(func) is None


def test_the_annotations_are_not_checked() -> None:
    assert run(annotated_wrong) is None


def test_a_wrong_keyword_default_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(default_wrong)

    assert caught.value.error_name == "CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR"


def test_a_positional_default_that_the_contract_does_not_have_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(args_default_given)

    assert caught.value.error_name == "CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR"


def test_the_card_names_the_class_and_the_given_method() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(default_wrong)

    assert caught.value.context == "Metadata validation for: Price._validate"
