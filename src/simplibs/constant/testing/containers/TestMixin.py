from simplibs.base import SimpleMixin


class TestMixin(SimpleMixin):
    """Synthetic mixin used to verify that mixin machinery reaches the runtime instance.

    It contributes one slot, one property, one method (all declared in the mixin itself),
    plus one class attribute and one more method delivered through `contribute`. The method from
    `contribute` is an ordinary instance method; it only reaches the class by another way.
    """
    __test__ = False  # Prevents pytest from discovering this class as a test suite

    # Compatibility flags (unrestricted for test flexibility)
    _constant_only = False
    _composite_only = False
    _mutable_only = False
    _immutable_only = False

    # Slots
    __slots__ = ()
    _state_slots = ("_test_slot",)

    def init_mixins(self) -> None:
        """Set the test slot."""
        self._test_slot = "test_value"

    @property
    def test_property(self) -> str:
        """The value of the test slot."""
        return self._test_slot

    @test_property.setter
    def test_property(self, value: str) -> None:
        """Set the test slot."""
        self._test_slot = value

    def test_method(self) -> str:
        """Show the value of the test slot."""
        return f"[TestMixin] property={self._test_slot}"

    @staticmethod
    def contribute(blueprint, profile) -> dict:
        """Contribute one class attribute and one method."""
        def test_contributed_method(self) -> str:
            return "contributed_method_ok"

        return {
            "test_class_attribute": "class_level_ok",
            "test_contributed_method": test_contributed_method,
        }


_DESIGN_NOTES = """
# TestMixin — A Mixin That Tests the Mixin Machinery

## Purpose
Contributes one slot, one property, one method, and, through `contribute`, one class attribute and
one more method (`test_contributed_method`: it is a method of the instance, only delivered by `contribute`).
`assert_instance_creation` checks that each of them reaches the instance.

## `__test__ = False`
Stops pytest from collecting the class as a test suite, because its name starts with `Test`.
"""
