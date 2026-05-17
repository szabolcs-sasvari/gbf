from fuzzing.mutations.get_scale_factors_and_join_information_fields_length import get_scale_factors_and_join_information_fields_length
import pytest


@pytest.mark.parametrize(
    "config_byte, expected_length",
    [
        (0b00000000, 2),
        (0b00000001, 4),
        (0b00000100, 4),
        (0b00000101, 8),
        (0b00001000, 4),
        (0b00001001, 8),
        (0b00001100, 4),
        (0b00001101, 9),
        (0b11111100, 4),
        (0b11111101, 9),
    ]
)
def test_get_scale_factors_and_join_information_fields_length_valid_inputs(config_byte, expected_length):
    length = get_scale_factors_and_join_information_fields_length(config_byte)
    assert length == expected_length


@pytest.mark.parametrize(
    "config_byte",
    [-1, 256, 1000]
)
def test_get_scale_factors_and_join_information_fields_length_extreme_edges(config_byte):
    length = get_scale_factors_and_join_information_fields_length(config_byte)
    assert isinstance(length, int)
    assert length >= 0


def test_get_scale_factors_and_join_information_fields_length_invalid_type():
    with pytest.raises(TypeError):
        get_scale_factors_and_join_information_fields_length("invalid_string_input")

    with pytest.raises(TypeError):
        get_scale_factors_and_join_information_fields_length(None)
