import json
from telemetry.log_fuzzed_frame import log_fuzzed_frame
import pytest
from unittest.mock import MagicMock, mock_open, patch


@pytest.fixture(autouse=True)
def reset_log_fuzzed_frame_state():
    if hasattr(log_fuzzed_frame, "file"):
        delattr(log_fuzzed_frame, "file")
    yield
    if hasattr(log_fuzzed_frame, "file"):
        delattr(log_fuzzed_frame, "file")


@pytest.fixture
def mock_dependencies():
    with patch("telemetry.log_fuzzed_frame.makedirs") as mock_makedirs, \
         patch("telemetry.log_fuzzed_frame.open", new_callable=mock_open) as mock_file_open, \
         patch("telemetry.log_fuzzed_frame.atexit.register") as mock_atexit_register, \
         patch("telemetry.log_fuzzed_frame.datetime") as mock_datetime, \
         patch("telemetry.log_fuzzed_frame.time") as mock_time:

        mock_time.return_value = 1620000000.0

        mock_datetime_instance = MagicMock()
        mock_datetime_instance.strftime.return_value = "01-01-2023_12-00-00"
        mock_datetime.now.return_value = mock_datetime_instance
        
        yield {
            "makedirs": mock_makedirs,
            "open": mock_file_open,
            "atexit": mock_atexit_register,
            "datetime": mock_datetime,
            "time": mock_time
        }


@pytest.mark.parametrize(
    "sbc_frame_index, sbc_frame_fuzzing_mutations, bytes_hex_data, expected_mutations",
    [
        (1, [{"target_field": "syncword", "original_value": 156, "mutated_value": 0}], b"\x9c", [{"target_field": "syncword", "original_value": 156, "mutated_value": 0}]),
        (0, [], b"", []),
        (99, None, b"\x00\xff", []),
        (-1, [{"mutated": True}], b"\x12\x34\x56\x78", [{"mutated": True}]),
    ]
)
def test_log_fuzzed_frame_first_call(mock_dependencies, sbc_frame_index, sbc_frame_fuzzing_mutations, bytes_hex_data, expected_mutations):
    log_fuzzed_frame(sbc_frame_index, sbc_frame_fuzzing_mutations, bytes_hex_data)

    mock_dependencies["makedirs"].assert_called_once_with("logs", exist_ok=True)

    expected_filename = "logs/session_01-01-2023_12-00-00_fuzz.jsonl"
    mock_dependencies["open"].assert_called_once_with(expected_filename, "a", buffering=1)

    file_handle = mock_dependencies["open"]()
    mock_dependencies["atexit"].assert_called_once_with(file_handle.close)

    expected_data = {
        "timestamp": 1620000000.0,
        "sbc_frame_index": sbc_frame_index,
        "sbc_frame_fuzzing_mutations": expected_mutations,
        "sbc_frame_raw_hex_data": bytes_hex_data.hex()
    }
    expected_json_string = json.dumps(expected_data) + "\n"
    
    file_handle.write.assert_called_once_with(expected_json_string)


def test_log_fuzzed_frame_subsequent_calls(mock_dependencies):
    log_fuzzed_frame(1, [], b"\x01")

    mock_dependencies["makedirs"].reset_mock()
    mock_dependencies["open"].reset_mock()
    mock_dependencies["atexit"].reset_mock()
    file_handle = mock_dependencies["open"]()
    file_handle.write.reset_mock()

    log_fuzzed_frame(2, [{"field": "test"}], b"\x02")

    mock_dependencies["makedirs"].assert_not_called()

    expected_data = {
        "timestamp": 1620000000.0,
        "sbc_frame_index": 2,
        "sbc_frame_fuzzing_mutations": [{"field": "test"}],
        "sbc_frame_raw_hex_data": "02"
    }
    expected_json_string = json.dumps(expected_data) + "\n"
    file_handle.write.assert_called_once_with(expected_json_string)
