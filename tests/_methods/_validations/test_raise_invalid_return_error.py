import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods._validations import raise_invalid_return_error


class Count(SimpleConstant):
    _type = int
    _default = 1

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value and value > 0


@pytest.mark.parametrize("result", [0, "", [], 7], ids=["zero", "empty-text", "empty-list", "number"])
def test_the_card_names_the_class_the_result_and_shows_the_rule(result) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        raise_invalid_return_error(Count, 0, result)

    exc = caught.value
    assert exc.error_name == "CONSTANT_VALUE_INVALID_RETURN_ERROR".replace("VALUE", "VALIDATE")
    assert isinstance(exc, TypeError)
    assert exc.value == 0
    assert f"returned {result!r} (type '{type(result).__name__}')" in exc.problem
    assert "Count" in exc.context
    assert "return value and value > 0" in str(exc.how_to_fix)
    assert "Return 'True' or 'None' to accept the value, 'False' to reject it." in exc.how_to_fix


def test_a_rule_without_source_code_gets_the_placeholder() -> None:
    namespace = {}
    exec("def rule(cls, value, *, return_bool=False):\n    return value and True", namespace)
    Dynamic = type("Dynamic", (SimpleConstant,), {"_type": int, "_default": 1, "_validate": classmethod(namespace["rule"])})

    with pytest.raises(SimpleRuntimeError) as caught:
        raise_invalid_return_error(Dynamic, 0, 0)

    assert "<source code not available>" in str(caught.value.how_to_fix)
