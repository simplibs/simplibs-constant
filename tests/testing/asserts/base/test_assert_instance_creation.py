import pytest
from types import SimpleNamespace

from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant

FAILS = (AssertionError, pytest.fail.Exception)


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0
from simplibs.constant.testing import assert_instance_creation, TestMixin


GOOD = dict(
    _test_slot="test_value",
    test_property="test_value",
    test_method=lambda: "[TestMixin] property=test_value",
    test_contributed_method=lambda: "contributed_method_ok",
)


class GoodClass:
    test_class_attribute = "class_level_ok"


def fake(**changes):
    attributes = {**GOOD, **changes}
    body = {"test_class_attribute": attributes.pop("test_class_attribute", "class_level_ok")}
    cls = type("Fake", (), body)
    return lambda mixins: SimpleNamespace(**attributes, __class__=cls) if False else _instance(cls, attributes)


def _instance(cls, attributes):
    instance = cls()
    for name, value in attributes.items():
        setattr(instance, name, value)
    return instance


def test_a_constant_gets_all_the_features_of_the_test_mixin(subtests) -> None:
    instance = assert_instance_creation(subtests, Age, verbose=False)

    assert instance.test_property == "test_value"
    assert instance.test_method() == "[TestMixin] property=test_value"
    assert instance.test_contributed_method() == "contributed_method_ok"
    assert type(instance).test_class_attribute == "class_level_ok"
    assert type(instance).__mixins__ == (TestMixin,)


def test_the_checks_pass_for_an_object_that_behaves_like_that(subtests) -> None:
    assert assert_instance_creation(subtests, fake(), verbose=False) is not None


@pytest.mark.parametrize(
    "change",
    [
        {"_test_slot": "other"},
        {"test_property": "other"},
        {"test_method": lambda: "other"},
        {"test_class_attribute": "other"},
        {"test_contributed_method": lambda: "other"},
    ],
    ids=["slot", "property", "method", "class-attribute", "contributed-method"],
)
def test_a_feature_that_does_not_behave_as_expected_fails_the_test(subtests, change) -> None:
    with pytest.raises(AssertionError):
        assert_instance_creation(subtests, fake(**change), verbose=False)


def test_a_class_that_returns_nothing_fails_the_test(subtests) -> None:
    with pytest.raises(FAILS):
        assert_instance_creation(subtests, lambda mixins: None, verbose=False)


def test_a_class_that_cannot_be_created_with_the_test_mixin_fails_the_test(subtests) -> None:
    def refusing(mixins):
        raise ValueError("refused")

    with pytest.raises(pytest.fail.Exception):
        assert_instance_creation(subtests, refusing, verbose=False)


def test_a_class_that_cannot_be_created_ends_the_check_when_the_failure_is_swallowed(swallowing) -> None:
    def broken(mixins):
        raise RuntimeError("refused")

    assert assert_instance_creation(swallowing, broken, verbose=True) is None
    assert swallowing.failed
