from simplibs.constant.metadata.init_processors.methods.verifiers._exceptions_helpers import exception_info_for_classmethod


def test_the_class_the_method_and_the_context_come_from_the_given_names() -> None:
    owner = type("Price", (), {})

    assert exception_info_for_classmethod(owner, "_validate") == (
        "Price",
        "_validate",
        "Metadata validation for: Price._validate",
    )


def test_the_name_is_the_one_the_method_has_in_the_class_not_the_name_of_its_function() -> None:
    def is_positive(cls, value):
        return value > 0

    owner = type("Count", (), {"_validate": classmethod(is_positive)})

    assert exception_info_for_classmethod(owner, "_validate")[1:] == (
        "_validate",
        "Metadata validation for: Count._validate",
    )


def test_an_attribute_that_is_not_a_method_is_still_described_by_the_given_names() -> None:
    owner = type("Price", (), {"_validate": 5})

    assert exception_info_for_classmethod(owner, "_validate")[2] == "Metadata validation for: Price._validate"
