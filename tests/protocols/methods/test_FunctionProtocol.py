from simplibs.constant.protocols.methods.FunctionProtocol import FunctionProtocol


def plain_function(value):
    return value


def test_a_function_has_the_shape_of_the_protocol() -> None:
    assert isinstance(plain_function, FunctionProtocol)
    assert isinstance(lambda: None, FunctionProtocol)


def test_a_builtin_and_a_number_do_not_have_the_shape() -> None:
    assert not isinstance(print, FunctionProtocol)
    assert not isinstance(5, FunctionProtocol)
