import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import create_constant_class
from simplibs.constant._writing import write_value

Even = create_constant_class("Even", 2, int, validate=lambda value: value % 2 == 0)
Anything = create_constant_class("Anything", 0, object)


def test_a_new_value_is_stored_and_the_answer_is_true(events) -> None:
    atom = Even()

    assert write_value(atom, 4) is True
    assert atom.value == 4
    assert [(value, event) for _, value, event in events] == [(4, "set")]


def test_the_same_value_changes_nothing_and_the_answer_is_false(events) -> None:
    atom = Even()

    assert write_value(atom, 2) is False
    assert events == []


def test_none_stands_for_the_default() -> None:
    atom = Even()
    atom._value = 8

    assert write_value(atom, None) is True
    assert atom.value == 2


def test_a_refused_value_changes_nothing() -> None:
    atom = Even()

    with pytest.raises(SimpleRuntimeError):
        write_value(atom, 3)

    assert atom.value == 2


def test_a_value_that_cannot_be_hashed_changes_nothing() -> None:
    atom = Anything()

    with pytest.raises(SimpleRuntimeError) as caught:
        write_value(atom, [1])

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_HASHABLE_ERROR"
    assert atom.value == 0


def test_a_locked_atom_refuses_a_new_value() -> None:
    atom = Even()
    atom._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        write_value(atom, 4)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert atom.value == 2


def test_the_rule_runs_once_for_an_atom() -> None:
    calls = []
    Counted = create_constant_class("Counted", 2, int, validate=lambda value: calls.append(value) or True)

    atom = Counted()
    calls.clear()  # the rule also ran on the default when the class was made

    write_value(atom, 4)

    assert calls == [4]


def test_an_atom_with_an_owner_updates_the_owner(parts, total, events) -> None:
    assert write_value(parts[0], 5) is True

    assert (parts[0].value, total._value) == (5, 5)
    assert [value for _, value, _ in events] == [5, 5]


def test_the_rule_runs_once_for_a_composite_written_as_a_whole(parts, make_sum, with_rule) -> None:
    total = make_sum(parts, owner_class=with_rule)

    assert write_value(total, 8) is True

    assert (parts[0].value, parts[1].value, total._value) == (4, 4, 8)
    assert with_rule.calls == 1


def test_a_composite_that_cannot_be_split_exactly_holds_what_its_parts_give(parts, total) -> None:
    write_value(total, 7)

    assert (parts[0].value, parts[1].value, total._value) == (3, 3, 6)


def test_the_answer_is_false_for_a_value_that_comes_out_as_the_one_already_held(parts, total) -> None:
    write_value(total, 6)

    assert write_value(total, 7) is False
    assert total._value == 6


def test_a_failure_in_the_tree_changes_nothing(parts, make_sum, with_rule) -> None:
    total = make_sum(parts, owner_class=with_rule)

    with pytest.raises(SimpleRuntimeError):
        write_value(parts[0], 3)

    assert (parts[0].value, total._value) == (0, 0)
