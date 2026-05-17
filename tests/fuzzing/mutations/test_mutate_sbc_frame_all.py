from fuzzing.mutations.mutate_sbc_frame_all import (
    mutate_sbc_frame_allocation_method_field,
    mutate_sbc_frame_audio_samples_field,
    mutate_sbc_frame_bitpool_field,
    mutate_sbc_frame_blocks_field,
    mutate_sbc_frame_channel_mode_field,
    mutate_sbc_frame_corrupt_crc_field,
    mutate_sbc_frame_join_information_field,
    mutate_sbc_frame_sampling_frequency_field,
    mutate_sbc_frame_scale_factors_field,
    mutate_sbc_frame_subbands_field,
    mutate_sbc_frame_syncword_field,
    mutate_sbc_frame_valid_crc_field,
)
import pytest
from unittest.mock import patch


@pytest.mark.parametrize(
    "data, new_value, expected",
    [
        (b"\x9C\x39\x04\x00\x00\x00", 0x42, b"\x42\x39\x04\x00\x00\x00"),
        (b"\x00\xFF", 0xFF, b"\xFF\xFF"),
        (b"\x00", 0x7F, b"\x7F"),
    ]
)
def test_mutate_sbc_frame_syncword_field_with_value(data, new_value, expected):
    result = mutate_sbc_frame_syncword_field(data, new_value=new_value)
    assert result == expected


@patch("fuzzing.mutations.mutate_sbc_frame_bits.getrandbits")
def test_mutate_sbc_frame_syncword_field_random_value(mock_getrandbits):
    mock_getrandbits.return_value = 0x55
    data = b"\x9C\x39\x04"
    expected = b"\x55\x39\x04"
    
    result = mutate_sbc_frame_syncword_field(data, new_value=None)
    
    assert result == expected
    mock_getrandbits.assert_called_once_with(8)


@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_syncword_field_forwards_arguments(mock_mutate_bits):
    mock_mutate_bits.return_value = b"\x12\x34"
    data = b"\x9C\x00"

    result = mutate_sbc_frame_syncword_field(data, new_value=0x99)

    mock_mutate_bits.assert_called_once_with(data, start_bit=0, end_bit=7, new_value=0x99)
    assert result == b"\x12\x34"


def test_mutate_sbc_frame_syncword_field_empty_data():
    with pytest.raises(ValueError, match="Invalid bit range!"):
        mutate_sbc_frame_syncword_field(b"")


@pytest.mark.parametrize(
    "data, new_value",
    [
        (b'\x9c\x30\x04\x12', None),
        (b'\x9c\x30\x04\x12', 0),
        (b'\x9c\x30\x04\x12', 3),
        (b'\x00\x00', 1),
    ]
)
@patch('fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits')
def test_mutate_sbc_frame_sampling_frequency_field_calls_dependent_function(mock_mutate_sbc_frame_bits, data, new_value):
    expected_result = b'\x9c\xff\x04\x12'
    mock_mutate_sbc_frame_bits.return_value = expected_result
    
    result = mutate_sbc_frame_sampling_frequency_field(data, new_value)

    assert result == expected_result
    mock_mutate_sbc_frame_bits.assert_called_once_with(data, start_bit=8, end_bit=9, new_value=new_value)


@pytest.mark.parametrize(
    "data, new_value, expected_exception, exception_match",
    [
        (b'\x9c', 2, ValueError, "Invalid bit range!"),
        (b'', None, ValueError, "Invalid bit range!"),
    ]
)
def test_mutate_sbc_frame_sampling_frequency_field_exceptions(data, new_value, expected_exception, exception_match):
    with pytest.raises(expected_exception, match=exception_match):
        mutate_sbc_frame_sampling_frequency_field(data, new_value)


@pytest.mark.parametrize(
    "data, new_value, expected_return",
    [
        (b"\x9c\x35", 0, b"mock_return_1"),
        (b"\x00\x00", 3, b"mock_return_2"),
        (b"\xff\xff", None, b"mock_return_3"),
    ]
)
@patch('fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits')
def test_mutate_sbc_frame_blocks_field(mock_mutate_bits, data, new_value, expected_return):
    mock_mutate_bits.return_value = expected_return

    result = mutate_sbc_frame_blocks_field(data, new_value=new_value)

    mock_mutate_bits.assert_called_once_with(data, start_bit=10, end_bit=11, new_value=new_value)

    assert result == expected_return


@pytest.mark.parametrize(
    "data, new_value, expected_value",
    [
        (b'\x9C\xBD\x35\x00', 0, b'\x9C\xB1\x35\x00'),
        (b'\x9C\xBD\x35\x00', 1, b'\x9C\xB5\x35\x00'),
        (b'\x9C\xBD\x35\x00', 2, b'\x9C\xB9\x35\x00'),
        (b'\x9C\xBD\x35\x00', 3, b'\x9C\xBD\x35\x00'),
        (b'\x9C\xBD', 0, b'\x9C\xB1'),
        (b'\x00\x00', 3, b'\x00\x0C'),
    ]
)
def test_mutate_sbc_frame_channel_mode_field_happy_path(data, new_value, expected_value):
    result = mutate_sbc_frame_channel_mode_field(data, new_value)
    assert result == expected_value


def test_mutate_sbc_frame_channel_mode_field_random_value():
    data = b'\x9C\xBD\x35\x00'
    with patch('fuzzing.mutations.mutate_sbc_frame_bits.getrandbits', return_value=1) as mock_getrandbits:
        result = mutate_sbc_frame_channel_mode_field(data)
        assert result == b'\x9C\xB5\x35\x00'
        mock_getrandbits.assert_called_once_with(2)


@pytest.mark.parametrize(
    "data, expected_exception",
    [
        (b'\x00', ValueError),
        (b'', ValueError),
    ]
)
def test_mutate_sbc_frame_channel_mode_field_exceptions(data, expected_exception):
    with pytest.raises(expected_exception, match="Invalid bit range!"):
        mutate_sbc_frame_channel_mode_field(data)


@pytest.mark.parametrize(
    "data, new_value, expected_mock_return",
    [
        (b'\x00\x00\x00\x00', None, b'\x00\x00\x00\x00'),
        (b'\xff\xff\xff\xff', 1, b'\xff\xff\xff\xff'),
        (b'\x12\x34\x56\x78', 0, b'\x12\x34\x56\x78'),
    ]
)
@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_allocation_method_field(mock_mutate_sbc_frame_bits, data, new_value, expected_mock_return):
    mock_mutate_sbc_frame_bits.return_value = expected_mock_return

    result = mutate_sbc_frame_allocation_method_field(data, new_value=new_value)

    assert result == expected_mock_return
    mock_mutate_sbc_frame_bits.assert_called_once_with(data, start_bit=14, end_bit=14, new_value=new_value)


@pytest.mark.parametrize(
    "data, new_value, expected_start_bit, expected_end_bit",
    [
        (b'\x9c\xb0\x00\x00', 0, 15, 15),
        (b'\x00\x00\x00\x00', 1, 15, 15),
        (b'\xff\xff\xff\xff', None, 15, 15),
        (b'\xab', 1, 15, 15),
    ]
)
def test_mutate_sbc_frame_subbands_field_mocked(data, new_value, expected_start_bit, expected_end_bit):
    with patch('fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits') as mock_mutate:
        mock_mutate.return_value = b'mocked_data_return'
        result = mutate_sbc_frame_subbands_field(data, new_value=new_value)
        
        mock_mutate.assert_called_once_with(
            data, 
            start_bit=expected_start_bit, 
            end_bit=expected_end_bit, 
            new_value=new_value
        )
        assert result == b'mocked_data_return'


@pytest.mark.parametrize(
    "data, expected_error, match_message",
    [
        (b'\x00', ValueError, "Invalid bit range!"),
        (b'', ValueError, "Invalid bit range!"),
    ]
)
def test_mutate_sbc_frame_subbands_field_edge_cases_exceptions(data, expected_error, match_message):
    with pytest.raises(expected_error, match=match_message):
        mutate_sbc_frame_subbands_field(data)


@pytest.mark.parametrize(
    "data, new_value, expected_result",
    [
        (b'\x9c\xb0\x00\x00', 1, b'\x9c\xb1\x00\x00'),
        (b'\x9c\xb1\x00\x00', 0, b'\x9c\xb0\x00\x00'),
        (b'\x9c\xb1', 0, b'\x9c\xb0'),
    ]
)
def test_mutate_sbc_frame_subbands_field_integration(data, new_value, expected_result):
    result = mutate_sbc_frame_subbands_field(data, new_value=new_value)
    assert result == expected_result


@pytest.mark.parametrize(
    "data, new_value, expected_return",
    [
        (b"\x00\x00\x00\x00", 42, b"\x00\x00\x2A\x00"),
        (b"\xFF\xFF\xFF\xFF", None, b"\xFF\xFF\x00\xFF"),
        (b"\x12\x34\x56\x78", 0, b"\x12\x34\x00\x78"),
        (b"", 10, b""), 
    ]
)
@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_bitpool_field_success(mock_mutate_sbc_frame_bits, data, new_value, expected_return):
    mock_mutate_sbc_frame_bits.return_value = expected_return
    
    result = mutate_sbc_frame_bitpool_field(data, new_value=new_value)
    
    mock_mutate_sbc_frame_bits.assert_called_once_with(data, start_bit=16, end_bit=23, new_value=new_value)
    assert result == expected_return


@pytest.mark.parametrize(
    "data, new_value, error_exception, error_message",
    [
        (b"\x00", 255, ValueError, "Invalid bit range!"),
        (b"", None, ValueError, "Invalid bit range!"),
    ]
)
@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_bitpool_field_exceptions(mock_mutate_sbc_frame_bits, data, new_value, error_exception, error_message):
    mock_mutate_sbc_frame_bits.side_effect = error_exception(error_message)
    
    with pytest.raises(error_exception, match=error_message):
        mutate_sbc_frame_bitpool_field(data, new_value=new_value)
        
    mock_mutate_sbc_frame_bits.assert_called_once_with(data, start_bit=16, end_bit=23, new_value=new_value)


@pytest.mark.parametrize(
    "data, sf_length",
    [
        (bytearray([0x00, 0x00, 0x00]), 0),
        (bytearray([0x00, 0x00, 0x00, 0x00]), 2),
        (bytearray(), 0),
    ]
)
def test_mutate_sbc_frame_valid_crc_field_exceptions(data, sf_length):
    with pytest.raises(ValueError, match="Data too short!"):
        mutate_sbc_frame_valid_crc_field(data, sf_length)


@pytest.mark.parametrize(
    "data, sf_length, mock_crc_return, expected_mutated",
    [
        (bytearray([0xAA, 0xBB, 0xCC, 0xDD]), 0, 0x99, bytearray([0xAA, 0xBB, 0xCC, 0x99])),
        (bytearray([0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF]), 2, 0x99, bytearray([0xAA, 0xBB, 0xCC, 0x99, 0xEE, 0xFF])),
        (bytearray([0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07]), 3, 0x42, bytearray([0x01, 0x02, 0x03, 0x42, 0x05, 0x06, 0x07])),
    ]
)
@patch("fuzzing.mutations.mutate_sbc_frame_all.calculate_sbc_frame_crc_field")
def test_mutate_sbc_frame_valid_crc_field_happy_path(mock_calc_crc, data, sf_length, mock_crc_return, expected_mutated):
    mock_calc_crc.return_value = mock_crc_return
    
    result = mutate_sbc_frame_valid_crc_field(data, sf_length)
    
    assert result == expected_mutated
    assert result is not data
    
    header_data = data[1:3]
    scale_factors_data = data[4 : 4 + sf_length]
    expected_data_to_crc = header_data + scale_factors_data
    mock_calc_crc.assert_called_once_with(expected_data_to_crc)


@pytest.mark.parametrize(
    "data, sf_len",
    [
        (bytearray([0x00, 0x01, 0x02, 0x03]), 1),
        (bytearray([]), 0),
        (bytearray([0x00, 0x01, 0x02]), 0),
    ]
)
def test_mutate_sbc_frame_corrupt_crc_field_too_short(data, sf_len):
    with pytest.raises(ValueError, match="Data too short!"):
        mutate_sbc_frame_corrupt_crc_field(data, sf_len)


@pytest.mark.parametrize(
    "data, sf_len, expected_data_to_crc",
    [
        (bytearray([0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66]), 2, bytearray([0x11, 0x22, 0x44, 0x55])),
        (bytearray([0x9C, 0xBD, 0x35, 0x00, 0x12, 0x34]), 0, bytearray([0xBD, 0x35])),
    ]
)
@patch('fuzzing.mutations.mutate_sbc_frame_all.choice')
@patch('fuzzing.mutations.mutate_sbc_frame_all.calculate_sbc_frame_crc_field')
def test_mutate_sbc_frame_corrupt_crc_field_happy_path(mock_calculate_crc, mock_choice, data, sf_len, expected_data_to_crc):
    mock_calculate_crc.return_value = 0xAA
    mock_choice.return_value = 0xBB

    result = mutate_sbc_frame_corrupt_crc_field(data, sf_len)

    mock_calculate_crc.assert_called_once_with(expected_data_to_crc)

    assert mock_choice.called
    args, _ = mock_choice.call_args
    choices = args[0]
    assert 0xAA not in choices
    assert len(choices) == 255
    
    assert result[3] == 0xBB
    assert result[:3] == data[:3]
    assert result[4:] == data[4:]


@pytest.mark.parametrize("data, expected_error_msg", [
    (b"", "Data too short!"),
    (b"\x00", "Data too short!"),
])
def test_mutate_sbc_frame_join_information_field_too_short_initially(data, expected_error_msg):
    with pytest.raises(ValueError, match=expected_error_msg):
        mutate_sbc_frame_join_information_field(data)


@pytest.mark.parametrize("data, expected_error_msg", [
    (b"\x00\x00\x00\x00\x00", "Channel mode not join information!"),
    (b"\x00\x04\x00\x00\x00", "Channel mode not join information!"),
    (b"\x00\x08\x00\x00\x00", "Channel mode not join information!"),
    (b"\x00\x40\x00\x00\x00", "Channel mode not join information!"),
])
def test_mutate_sbc_frame_join_information_field_wrong_channel_mode(data, expected_error_msg):
    with pytest.raises(ValueError, match=expected_error_msg):
        mutate_sbc_frame_join_information_field(data)


@pytest.mark.parametrize("data, expected_error_msg", [
    (b"\x00\x0c", "Data too short!"),
    (b"\x00\x0c\x00", "Data too short!"),
    (b"\x00\x0d\x00\x00", "Data too short!"),
])
def test_mutate_sbc_frame_join_information_field_too_short_later(data, expected_error_msg):
    with pytest.raises(ValueError, match=expected_error_msg):
        mutate_sbc_frame_join_information_field(data)


@pytest.mark.parametrize("data, expected_end_bit, new_value", [
    (b"\x00\x0c\x00\x00\x00", 35, None),
    (b"\x00\x0d\x00\x00\x00", 39, 42),
    (b"\x00\xff\x00\x00\x00\x00", 39, 0),
])
@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_join_information_field_success(mock_mutate, data, expected_end_bit, new_value):
    mock_mutate.return_value = b"mutated_data"
    result = mutate_sbc_frame_join_information_field(data, new_value=new_value)
    
    mock_mutate.assert_called_once_with(data, start_bit=32, end_bit=expected_end_bit, new_value=new_value)
    assert result == b"mutated_data"


def test_data_too_short_less_than_2_bytes():
    with pytest.raises(ValueError, match="Data too short!"):
        mutate_sbc_frame_scale_factors_field(b"\x00")


@pytest.mark.parametrize(
    "config_byte, data_len",
    [
        (0x00, 5),
        (0x05, 11),
        (0x0C, 8),
        (0x0D, 12),
    ]
)
def test_data_too_short_for_scale_factors(config_byte, data_len):
    data = bytearray([0x9C, config_byte]) + bytearray(data_len - 2)
    with pytest.raises(ValueError, match="Data too short!"):
        mutate_sbc_frame_scale_factors_field(bytes(data))


@pytest.mark.parametrize(
    "config_byte, expected_start_bit, expected_end_bit, data_len",
    [
        (0x00, 32, 47, 6),
        (0x05, 32, 95, 12),
        (0x0C, 36, 67, 9),
        (0x0D, 40, 103, 13),
    ]
)
@patch("fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits")
def test_mutate_sbc_frame_scale_factors_field_happy_path(mock_mutate_bits, config_byte, expected_start_bit, expected_end_bit, data_len):
    mock_mutate_bits.return_value = b"mutated_data"

    data = bytearray([0x9C, config_byte]) + bytearray(data_len - 2)
    new_value = 42
    
    result = mutate_sbc_frame_scale_factors_field(bytes(data), new_value=new_value)
    
    assert result == b"mutated_data"
    mock_mutate_bits.assert_called_once_with(
        bytes(data),
        start_bit=expected_start_bit,
        end_bit=expected_end_bit,
        new_value=new_value
    )


@pytest.mark.parametrize("data, new_value, expected_error_msg", [
    (b'\x00\x00\x00', None, "Data too short!"),
    (b'\x00\x00\x00\x00', None, "Invalid start bit!"),
    (b'\x00\x00\x00\x00\x00\x00', None, "Invalid start bit!"),
    (b'\x00\x0D\x00\x00' + b'\x00' * 9, None, "Invalid start bit!"),
])
def test_mutate_sbc_frame_audio_samples_field_exceptions(data, new_value, expected_error_msg):
    with pytest.raises(ValueError, match=expected_error_msg):
        mutate_sbc_frame_audio_samples_field(data, new_value)


@pytest.mark.parametrize("data, expected_start, expected_end, new_value", [
    (b'\x00\x00\x00\x00\x00\x00\x00', 48, 55, None),
    (b'\x00\x01\x00\x00\x00\x00\x00\x00\x00', 64, 71, 42),
    (b'\x00\x04\x00\x00\x00\x00\x00\x00\x00', 64, 71, 0xFF),
    (b'\x00\x09\x00\x00' + b'\x00' * 9, 96, 103, 10),
    (b'\x00\x0c\x00\x00' + b'\x00' * 5, 68, 71, None),
    (b'\x00\x0d\x00\x00' + b'\x00' * 10, 104, 111, 1),
    (b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00', 48, 87, None),
])
def test_mutate_sbc_frame_audio_samples_field_happy_paths(data, expected_start, expected_end, new_value):
    expected_mutated_data = b'mutated_mock_data'
    with patch('fuzzing.mutations.mutate_sbc_frame_all.mutate_sbc_frame_bits', return_value=expected_mutated_data) as mock_mutate_frame_bits:
        result = mutate_sbc_frame_audio_samples_field(data, new_value=new_value)
        
        assert result == expected_mutated_data
        mock_mutate_frame_bits.assert_called_once_with(
            data,
            start_bit=expected_start,
            end_bit=expected_end,
            new_value=new_value
        )
