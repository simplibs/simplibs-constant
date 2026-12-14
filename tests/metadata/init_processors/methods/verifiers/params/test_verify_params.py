import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.params import verify_params

PARAMS = ("cls", "value", "return_bool")

def good(cls, value, *, return_bool=False):
    return True


def wrong_names(cls, val, *, return_bool=False):
    return True


def three_positional(cls, value, return_bool):
    return True


def with_varargs(cls, value, *args, return_bool=False):
    return True


def with_varkwargs(cls, value, *, return_bool=False, **kwargs):
    return True


def with_both(cls, value, *args, return_bool=False, **kwargs):
    return True


OWNER = type("Price", (), {})


def bound(func):
    return classmethod(func).__get__(None, OWNER)


def run(func):
    return verify_params(OWNER, "_validate", PARAMS, 2, bound(func))


def test_a_method_with_the_expected_parameters_passes() -> None:
    assert run(good) is None


@pytest.mark.parametrize(
    ("func", "error_name", "value"),
    [
        (wrong_names, "CONSTANT_METHOD_PARAMS_MISMATCH_ERROR", ("cls", "val", "return_bool")),
        (three_positional, "CONSTANT_METHOD_ARGS_COUNT_ERROR", 3),
        (with_varargs, "CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR", "*args"),
        (with_varkwargs, "CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR", "**kwargs"),
        (with_both, "CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR", "*args, **kwargs"),
    ],
    ids=["names", "positional-count", "varargs", "varkwargs", "both-placeholders"],
)
def test_a_method_with_other_parameters_is_refused_with_the_error_of_what_is_wrong(func, error_name, value) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(func)

    assert caught.value.error_name == error_name
    assert caught.value.value == value
    assert isinstance(caught.value, TypeError)


def test_the_error_shows_the_expected_structure_of_the_method() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(wrong_names)

    assert "def _validate(cls, value, *, return_bool):" in str(caught.value.how_to_fix)
