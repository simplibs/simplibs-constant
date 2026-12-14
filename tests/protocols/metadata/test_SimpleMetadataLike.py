from simplibs.constant.protocols import SimpleConstantMetadataProtocol, SimpleMetadataLike


def test_the_name_is_another_name_of_the_constant_metadata_protocol() -> None:
    assert SimpleMetadataLike is SimpleConstantMetadataProtocol
