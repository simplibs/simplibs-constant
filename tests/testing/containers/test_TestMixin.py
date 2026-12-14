from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant
from simplibs.constant.testing import TestMixin


class Age(SimpleConstant):
    _type = int
    _default = 5


def test_the_mixin_is_a_simple_mixin_that_pytest_does_not_collect() -> None:
    assert issubclass(TestMixin, SimpleMixin)
    assert TestMixin.__test__ is False


def test_the_mixin_has_no_restrictions_and_one_state_slot() -> None:
    assert TestMixin.__slots__ == ()
    assert TestMixin._state_slots == ("_test_slot",)
    assert TestMixin._constant_only is False
    assert TestMixin._composite_only is False
    assert TestMixin._mutable_only is False
    assert TestMixin._immutable_only is False


def test_the_hook_fills_the_slot() -> None:
    instance = Age(mixins=(TestMixin,))

    assert instance._test_slot == "test_value"


def test_the_property_reads_and_writes_the_slot() -> None:
    instance = Age(mixins=(TestMixin,))

    instance.test_property = "changed"

    assert instance.test_property == "changed"
    assert instance._test_slot == "changed"


def test_the_method_shows_the_slot() -> None:
    instance = Age(mixins=(TestMixin,))
    instance.test_property = "x"

    assert instance.test_method() == "[TestMixin] property=x"


def test_the_contribution_adds_a_class_attribute_and_a_method() -> None:
    contribution = TestMixin.contribute(object(), object())

    assert set(contribution) == {"test_class_attribute", "test_contributed_method"}
    assert contribution["test_class_attribute"] == "class_level_ok"
    assert contribution["test_contributed_method"](object()) == "contributed_method_ok"


def test_the_contribution_reaches_the_instance_class() -> None:
    instance = Age(mixins=(TestMixin,))

    assert type(instance).test_class_attribute == "class_level_ok"
    assert instance.test_contributed_method() == "contributed_method_ok"
