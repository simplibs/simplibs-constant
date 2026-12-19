import pytest
from simplibs.constant import create_constant_class, settings
from simplibs.constant._writing import commit_changes

Age = create_constant_class("Age", 1, int)
Size = create_constant_class("Size", 10, int)


def test_every_planned_value_is_stored() -> None:
    first, second = Age(), Size()

    commit_changes([(first, 5), (second, 20)])

    assert (first.value, second.value) == (5, 20)


def test_every_change_is_reported_with_the_declared_class_in_the_order_given(events) -> None:
    first, second = Age(), Size()

    commit_changes([(first, 5), (second, 20)])

    assert events == [(Age, 5, "set"), (Size, 20, "set")]


def test_nothing_is_reported_when_logging_is_off(events) -> None:
    commit_changes([(Age(), 5)], log=False)

    assert events == []


def test_nothing_is_stored_or_reported_for_an_empty_list(events) -> None:
    commit_changes([])

    assert events == []


def test_a_hook_sees_the_finished_tree(monkeypatch) -> None:
    first, second = Age(), Size()
    seen = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: seen.append((first.value, second.value)))

    commit_changes([(first, 5), (second, 20)])

    assert seen == [(5, 20), (5, 20)]


def test_a_hook_that_raises_does_not_undo_the_values(monkeypatch) -> None:
    atom = Age()

    def failing(cls, value, event):
        raise RuntimeError("hook")

    monkeypatch.setattr(settings, "on_value_change", failing)

    with pytest.raises(RuntimeError, match="hook"):
        commit_changes([(atom, 5)])

    assert atom.value == 5
