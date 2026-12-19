import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import create_constant_class
from simplibs.constant._writing import write_state

Even = create_constant_class("Even", 2, int, validate=lambda value: value % 2 == 0)


def test_all_the_changes_are_stored_and_returned() -> None:
    first, second = Even(), Even()

    changes = write_state([(first, 4), (second, 6)])

    assert changes == [(first, 4), (second, 6)]
    assert (first.value, second.value) == (4, 6)


def test_a_refused_value_stores_nothing_not_even_what_came_before_it() -> None:
    first, second = Even(), Even()

    with pytest.raises(SimpleRuntimeError):
        write_state([(first, 4), (second, 5)])

    assert (first.value, second.value) == (2, 2)


def test_the_owner_follows_the_parts_in_one_write(parts, total) -> None:
    changes = write_state([(parts[0], 3), (parts[1], 4)])

    assert (total, 7) in changes
    assert total._value == 7


def test_a_locked_owner_stores_nothing_of_the_write(parts, total) -> None:
    total._locked = True

    with pytest.raises(SimpleRuntimeError):
        write_state([(parts[0], 3), (parts[1], 4)])

    assert (parts[0].value, parts[1].value) == (0, 0)


def test_every_change_is_reported_by_default(events) -> None:
    write_state([(Even(), 4)])

    assert [(value, event) for _, value, event in events] == [(4, "set")]


def test_the_report_can_be_switched_off(events) -> None:
    write_state([(Even(), 4)], log=False)

    assert events == []


def test_a_write_that_changes_nothing_reports_nothing(events) -> None:
    assert write_state([(Even(), 2)]) == []
    assert events == []


def test_the_validated_instance_is_handed_on(parts, total) -> None:
    assert write_state([(parts[0], 3)], validated=parts[0]) == [(parts[0], 3), (total, 3)]
