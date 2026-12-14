from simplibs.constant.metadata.init_processors.default._validations import exception_info_for_default


def test_the_info_names_the_class_and_the_context() -> None:
    owner = type("Price", (), {})

    assert exception_info_for_default(owner) == ("Price", "Metadata validation for: Price._default")
