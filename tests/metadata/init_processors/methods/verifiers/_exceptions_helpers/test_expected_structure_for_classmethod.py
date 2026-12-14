from simplibs.constant.metadata.init_processors.methods.verifiers._exceptions_helpers import expected_structure_for_classmethod

PARAMS = ("cls", "value", "return_bool")


def owner_of(name="Price", parent=None):
    return type(name, (parent or type("SimpleConstant", (), {}),), {})


def test_the_structure_shows_the_class_and_the_signature_with_the_keyword_only_part() -> None:
    assert expected_structure_for_classmethod(owner_of(), "_validate", PARAMS, 2) == (
        "Expected structure:",
        "class Price(SimpleConstant):",
        "    ...",
        "    @classmethod",
        "    def _validate(cls, value, *, return_bool):",
        "        ...",
    )


def test_without_keyword_only_parameters_the_signature_has_no_star() -> None:
    structure = expected_structure_for_classmethod(owner_of(), "_validate", PARAMS, 3)

    assert structure[4] == "    def _validate(cls, value, return_bool):"


def test_the_parent_in_the_example_is_the_real_parent_of_the_class() -> None:
    parent = type("SimpleObject", (), {})

    structure = expected_structure_for_classmethod(owner_of("Order", parent), "_validate", PARAMS, 2)

    assert structure[1] == "class Order(SimpleObject):"


def test_the_method_name_in_the_example_is_the_given_one() -> None:
    structure = expected_structure_for_classmethod(owner_of(), "_logic", PARAMS, 2)

    assert structure[4] == "    def _logic(cls, value, *, return_bool):"
