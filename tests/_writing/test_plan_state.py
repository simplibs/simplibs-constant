import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import create_constant_class
from simplibs.constant._writing import plan_state

Even = create_constant_class("Even", 2, int, validate=lambda value: value % 2 == 0)


def names(changes):
    return [(type(node).__name__, value) for node, value in changes]


def test_the_change_of_an_atom_is_returned_without_storing_it() -> None:
    atom = Even()

    changes = plan_state([(atom, 4)])

    assert changes == [(atom, 4)]
    assert atom.value == 2


def test_the_default_stands_for_none() -> None:
    atom = Even()
    atom._value = 8

    assert plan_state([(atom, None)]) == [(atom, 2)]


def test_a_value_that_does_not_change_is_not_listed() -> None:
    assert plan_state([(Even(), 2)]) == []


def test_a_refused_value_raises_and_nothing_is_planned() -> None:
    first, second = Even(), Even()

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(first, 4), (second, 3)])

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert (first.value, second.value) == (2, 2)


def test_a_value_that_cannot_be_hashed_is_refused() -> None:
    Anything = create_constant_class("Anything", 0, object)

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(Anything(), [1])])

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_HASHABLE_ERROR"


def test_the_owner_is_recalculated_from_the_new_value_and_listed_after_it(parts, total) -> None:
    changes = plan_state([(parts[0], 3)])

    assert changes == [(parts[0], 3), (total, 3)]


def test_the_owner_sees_all_the_new_values_of_its_parts(parts, total) -> None:
    changes = plan_state([(parts[0], 3), (parts[1], 4)])

    assert (total, 7) in changes


def test_an_owner_whose_value_stays_is_not_listed(parts, total) -> None:
    parts[0]._value, parts[1]._value, total._value = 3, 2, 5

    changes = plan_state([(parts[0], 2), (parts[1], 3)])

    assert [node for node, _ in changes] == [parts[0], parts[1]]


def test_a_composite_that_nothing_touches_is_left_alone(parts, make_sum) -> None:
    untouched = make_sum([Even(), Even()])
    inner = make_sum(parts)

    changes = plan_state([(parts[0], 3)])

    assert untouched not in [node for node, _ in changes]
    assert inner in [node for node, _ in changes]


def test_the_owners_of_the_owner_follow_in_order(make_sum, parts) -> None:
    middle = make_sum(parts)
    other = Even()
    top = make_sum([middle, other])

    changes = plan_state([(parts[0], 6)])

    assert changes == [(parts[0], 6), (middle, 6), (top, 8)]


def test_a_composite_that_was_asked_for_keeps_the_value_its_parts_give(parts, total) -> None:
    # The value 7 was asked for, the parts hold 3 and 3, so the composite holds 6
    changes = plan_state([(total, 7), (parts[0], 3), (parts[1], 3)])

    assert (total, 6) in changes


def test_a_composite_that_was_asked_for_and_agrees_is_checked_only_once(parts, make_sum, with_rule) -> None:
    total = make_sum(parts, owner_class=with_rule)

    plan_state([(total, 6), (parts[0], 3), (parts[1], 3)], validated=total)

    assert with_rule.calls == 0


def test_the_validated_instance_is_not_normalized_again(parts, total) -> None:
    changes = plan_state([(parts[0], 3)], validated=parts[0])

    assert changes == [(parts[0], 3), (total, 3)]


def test_the_calculated_value_of_the_owner_has_to_pass_its_rule(parts, make_sum, with_rule) -> None:
    make_sum(parts, owner_class=with_rule)

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(parts[0], 3)])

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"


def test_the_calculated_value_of_an_owner_without_a_rule_runs_no_rule(parts, make_sum, no_rule) -> None:
    total = make_sum(parts, owner_class=no_rule)
    total.validate = lambda value: pytest.fail("the rule must not run")

    assert plan_state([(parts[0], 3)]) == [(parts[0], 3), (total, 3)]


def test_the_calculated_value_has_to_be_of_the_type_of_the_owner(parts, make_sum) -> None:
    make_sum(parts, compose=lambda node, planned: ("many", True))

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(parts[0], 3)])

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"


def test_the_calculated_value_has_to_be_hashable(parts, make_sum) -> None:
    class Unhashable(int):
        __hash__ = None

    make_sum(parts, compose=lambda node, planned: (Unhashable(5), True))

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(parts[0], 3)])

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_HASHABLE_ERROR"


def test_a_function_of_the_owner_that_raises_goes_through_and_nothing_is_stored(parts, make_sum) -> None:
    def failing(node, planned):
        raise ZeroDivisionError("division")

    make_sum(parts, compose=failing)

    with pytest.raises(ZeroDivisionError):
        plan_state([(parts[0], 3)])

    assert parts[0].value == 0


def test_a_locked_node_refuses_a_change() -> None:
    atom = Even()
    atom._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(atom, 4)])

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"


def test_a_locked_node_refuses_a_write_that_was_asked_for_even_with_the_same_value() -> None:
    atom = Even()
    atom._locked = True

    with pytest.raises(SimpleRuntimeError):
        plan_state([(atom, 2)])


def test_a_locked_owner_refuses_to_be_recalculated(parts, total) -> None:
    total._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        plan_state([(parts[0], 3)])

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert parts[0].value == 0


def test_a_locked_owner_whose_value_stays_does_not_refuse(parts, total) -> None:
    parts[0]._value, parts[1]._value, total._value = 3, 2, 5
    total._locked = True

    assert plan_state([(parts[0], 2), (parts[1], 3)]) == [(parts[0], 2), (parts[1], 3)]


def test_an_owner_whose_parts_stay_the_same_is_left_alone(parts, total) -> None:
    assert plan_state([(parts[0], 0)]) == []


def test_values_that_cannot_be_compared_count_as_a_change() -> None:
    class Stubborn:
        def __eq__(self, other):
            raise RuntimeError("cannot compare")

        def __hash__(self) -> int:
            return 1

    Holder = create_constant_class("Holder", Stubborn(), Stubborn)
    atom, new_value = Holder(), Stubborn()

    assert plan_state([(atom, new_value)]) == [(atom, new_value)]
