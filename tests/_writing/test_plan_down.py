from simplibs.constant._writing import plan_down
from simplibs.constant import create_constant_class

Age = create_constant_class("Age", 1, int)


def test_an_atom_adds_itself_with_the_value_to_the_list() -> None:
    atom, pairs = Age(), []

    plan_down(atom, 5, pairs)

    assert pairs == [(atom, 5)]


def test_the_pair_is_added_to_what_is_already_in_the_list() -> None:
    first, second, pairs = Age(), Age(), []

    plan_down(first, 1, pairs)
    plan_down(second, 2, pairs)

    assert pairs == [(first, 1), (second, 2)]


def test_nothing_is_stored_by_planning() -> None:
    atom = Age()

    plan_down(atom, 9, [])

    assert atom.value == 1
