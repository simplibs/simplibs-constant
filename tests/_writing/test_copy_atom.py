import copy

from simplibs.constant import create_constant_class
from simplibs.constant._writing import copy_atom
from simplibs.sentinels import UNSET



class Holder:
    """A hashable value that can be told from a copy of itself."""

    def __init__(self, number: int) -> None:
        self.number = number

    def __hash__(self) -> int:
        return id(self)


Box = create_constant_class("Box", Holder(0), Holder)


def test_a_shallow_copy_shares_the_value_and_takes_the_lock() -> None:
    source, target = Box(), Box()
    source._value, source._locked = Holder(2), True

    copy_atom(target, source, None)

    assert target._value is source._value
    assert target._locked is True


def test_a_deep_copy_copies_the_value_through_the_memo() -> None:
    source, target = Box(), Box()
    source._value = Holder(2)
    memo = {}

    copy_atom(target, source, memo)

    assert target._value.number == 2
    assert target._value is not source._value
    assert memo[id(source._value)] is target._value


def test_the_owner_is_not_taken_over() -> None:
    source, target = Box(), Box()
    source._owner = object()

    copy_atom(target, source, None)

    assert target._owner is UNSET


def test_copy_of_an_atom_goes_through_the_hook() -> None:
    source = Box()
    source._value = Holder(3)

    shallow, deep = copy.copy(source), copy.deepcopy(source)

    assert shallow._value is source._value
    assert deep._value.number == 3 and deep._value is not source._value
