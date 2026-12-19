"""Stand-ins for the layers above, so that the writing of this layer can be tried on its own.

An atom is a real constant. A composite is a small fake with the three things the write asks of one: the
owner slots, `_compose` (its value calculated from the parts) and `_plan_down` (the writes of a value).
"""
from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import create_constant_class
from simplibs.sentinels import UNSET


class NoRule:
    """A declared class that has no rule of its own."""


class WithRule:
    """A declared class with a rule: the value has to be even."""
    calls = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        cls.calls += 1
        return value % 2 == 0


class Sum:
    """A composite: its value is the sum of its parts; a value written to it is split into equal halves."""

    def __init__(self, parts, owner_class=NoRule, compose=None):
        self.parts = parts
        self._owner = UNSET
        self._locked = False
        self.meta = SimpleNamespace(owner_class=owner_class)
        self._compose_override = compose
        for part in parts:
            part._owner = self
        self._value = sum(part._value for part in parts)

    def _compose(self, planned):
        if self._compose_override is not None:
            return self._compose_override(self, planned)
        total, changed = 0, False
        for part in self.parts:
            entry = planned.get(id(part))
            changed = changed or entry is not None
            total += entry[1] if entry is not None else part._value
        return total, changed

    def _plan_down(self, value, pairs):
        pairs.append((self, value))
        share = value // len(self.parts)
        for part in self.parts:
            part._plan_down(share, pairs)

    def normalize(self, value, *, process_none=False):
        return self.validate(value)

    def validate(self, value):
        self.validate_type(value)
        rule = getattr(self.meta.owner_class, "_validate", None)
        if rule is not None and not rule(value):
            raise SimpleRuntimeError(error_name="CONSTANT_VALIDATE_REJECTED_VALUE_ERROR", problem="odd")
        return value

    def validate_type(self, value):
        if not isinstance(value, int):
            raise SimpleRuntimeError(error_name="CONSTANT_VALUE_NOT_OF_TYPE_ERROR", problem="not an int")
        return value


Part = create_constant_class("Part", 0, int)


@pytest.fixture
def parts():
    """Two fresh atoms."""
    return Part(), Part()


@pytest.fixture
def total(parts):
    """A composite of two atoms, without a rule."""
    return Sum(parts)


@pytest.fixture
def events(monkeypatch):
    """The `set` events that reach the hook of the settings."""
    from simplibs.constant import settings
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append((cls, value, event)))
    return received


@pytest.fixture
def make_sum():
    """Makes a composite of the given parts."""
    return Sum


@pytest.fixture
def no_rule():
    return NoRule


@pytest.fixture
def with_rule():
    WithRule.calls = 0
    return WithRule
