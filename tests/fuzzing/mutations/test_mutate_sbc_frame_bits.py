from fuzzing.mutations.mutate_sbc_frame_bits import mutate_sbc_frame_bits
import pytest
from unittest.mock import patch


@pytest.mark.parametrize(
    "data, start_bit, end_bit, new_value, expected",
    [
        (b'\x00', 0, 0, 1, b'\x80'),
        (b'\x00', 4, 7, 15, b'\x0f'),
        (b'\xff', 0, 7, 0, b'\x00'),
        (b'\x00\x00', 7, 8, 3, b'\x01\x80'),
        (b'\x00', 7, 7, 3, b'\x01'), 
    ]
)
def test_mutate_sbc_frame_bits_success(data, start_bit, end_bit, new_value, expected):
    result = mutate_sbc_frame_bits(data, start_bit, end_bit, new_value)
    assert result == expected


@pytest.mark.parametrize(
    "data, start_bit, end_bit",
    [
        (b'\x00', -1, 0),
        (b'\x00', 0, 8),
        (b'\x00', 4, 3),
        (b'', 0, 0),
        (b'\x00\x00', 0, 16),
    ]
)
def test_mutate_sbc_frame_bits_exceptions(data, start_bit, end_bit):
    with pytest.raises(ValueError, match="Invalid bit range!"):
        mutate_sbc_frame_bits(data, start_bit, end_bit, new_value=1)


@patch('fuzzing.mutations.mutate_sbc_frame_bits.getrandbits')
def test_mutate_sbc_frame_bits_random(mock_getrandbits):
    mock_getrandbits.return_value = 10

    result = mutate_sbc_frame_bits(b'\x00', 4, 7, new_value=None)

    mock_getrandbits.assert_called_once_with(4) 
    assert result == b'\x0a'
