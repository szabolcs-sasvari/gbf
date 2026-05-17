from fuzzing.mutations.calculate_sbc_frame_crc_field import calculate_sbc_frame_crc_field
import pytest


@pytest.mark.parametrize(
    "data_to_crc, expected_crc",
    [
        (b"", 15),
        (b"\x00", 187),
        (b"\xFF", 127),
        (b"\x01\x02\x03", 182),
        (b"hello world", 213),
        (bytes([i for i in range(256)]), 133),
    ]
)
def test_calculate_sbc_frame_crc_field(data_to_crc, expected_crc):
    assert calculate_sbc_frame_crc_field(data_to_crc) == expected_crc


@pytest.mark.parametrize(
    "invalid_input, expected_exception",
    [
        ("not bytes", TypeError),
        (123, TypeError),
        (None, TypeError),
        ([1, "a", 3], TypeError),
    ]
)
def test_calculate_sbc_frame_crc_field_invalid_type(invalid_input, expected_exception):
    with pytest.raises(expected_exception):
        calculate_sbc_frame_crc_field(invalid_input)
