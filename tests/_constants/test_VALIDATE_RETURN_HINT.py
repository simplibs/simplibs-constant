from simplibs.constant._constants import VALIDATE_RETURN_HINT


def test_the_hint_says_what_the_rule_may_return() -> None:
    assert VALIDATE_RETURN_HINT == "Return 'True' or 'None' to accept the value, 'False' to reject it."
