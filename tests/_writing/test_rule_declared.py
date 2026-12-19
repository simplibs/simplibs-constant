import gc
import weakref

from simplibs.constant import SimpleConstant, create_constant_class
from simplibs.constant._writing import rule_declared
import sys

MODULE = sys.modules["simplibs.constant._writing.rule_declared"]


class Plain(SimpleConstant):
    _type = int
    _default = 1


class Ruled(SimpleConstant):
    _type = int
    _default = 2

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value % 2 == 0


class Inheriting(Ruled):
    pass


class Overriding(Plain):
    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return True


def test_a_class_without_a_rule_of_its_own_has_none_declared() -> None:
    assert rule_declared(Plain) is False


def test_the_core_class_itself_has_none_declared() -> None:
    assert rule_declared(SimpleConstant) is False


def test_a_class_that_defines_the_rule_has_one_declared() -> None:
    assert rule_declared(Ruled) is True


def test_a_class_inherits_the_rule_of_its_parent() -> None:
    assert rule_declared(Inheriting) is True


def test_a_class_that_adds_a_rule_to_a_parent_without_one_has_one_declared() -> None:
    assert rule_declared(Overriding) is True


def test_a_class_made_by_the_creator_has_a_rule_only_when_one_was_given() -> None:
    assert rule_declared(create_constant_class("NoRuleMade", 1, int)) is False
    assert rule_declared(create_constant_class("RuleMade", 1, int, validate=lambda value: value > 0)) is True


def test_the_answer_is_remembered_per_class() -> None:
    rule_declared(Plain)

    assert MODULE._CACHE[Plain] is False
    assert rule_declared(Plain) is False


def test_a_class_that_is_gone_is_not_kept_alive_by_the_cache() -> None:
    made = create_constant_class("Short", 1, int)
    rule_declared(made)
    reference = weakref.ref(made)

    del made
    gc.collect()

    assert reference() is None
