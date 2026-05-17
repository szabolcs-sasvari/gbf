from pathlib import Path
from pipeline.generate_fuzzed_sbc_frames_from_log import generate_fuzzed_sbc_frames_from_log
import pytest
from unittest.mock import mock_open, patch


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "file_content, expected_yields, expected_log_calls",
    [
        (
            '{"sbc_frame_index": 5, "sbc_frame_fuzzing_mutations": [{"target_field": "syncword"}], "sbc_frame_raw_hex_data": "deadbeef"}\n',
            [b"\xde\xad\xbe\xef"],
            [((5, [{"target_field": "syncword"}], b"\xde\xad\xbe\xef"), {})]
        ),
        (
            '{"sbc_frame_raw_hex_data": "cafe"}\n',
            [b"\xca\xfe"],
            [((0, [], b"\xca\xfe"), {})]
        ),
        (
            '\n',
            [],
            []
        ),
        (
            '   \n',
            [],
            []
        ),
        (
            '{"invalid": json\n',
            [],
            []
        ),
        (
            '{"sbc_frame_index": 1}\n',
            [],
            []
        ),
        (
            '{"sbc_frame_raw_hex_data": ""}\n',
            [],
            []
        ),
        (
            '{"sbc_frame_raw_hex_data": "invalidhex"}\n',
            [],
            []
        ),
        (
            '{"sbc_frame_raw_hex_data": "aaaa"}\n\n{"invalid": json}\n{"sbc_frame_raw_hex_data": "invalidhex"}\n{"sbc_frame_raw_hex_data": "bbbb"}\n',
            [b"\xaa\xaa", b"\xbb\xbb"],
            [((0, [], b"\xaa\xaa"), {}), ((4, [], b"\xbb\xbb"), {})]
        )
    ]
)
async def test_generate_fuzzed_sbc_frames_from_log(file_content, expected_yields, expected_log_calls):
    mock_file_path = Path("dummy.jsonl")
    
    with patch("builtins.open", mock_open(read_data=file_content)) as mocked_open:
        with patch("pipeline.generate_fuzzed_sbc_frames_from_log.log_fuzzed_frame") as mocked_log:
            gen = generate_fuzzed_sbc_frames_from_log(mock_file_path)
            result = [frame async for frame in gen]
            
            assert result == expected_yields
            mocked_open.assert_called_once_with(mock_file_path, 'r', encoding='utf-8')
            
            assert mocked_log.call_count == len(expected_log_calls)
            for actual_call, expected_call in zip(mocked_log.call_args_list, expected_log_calls):
                assert actual_call.args == expected_call[0]


@pytest.mark.asyncio
async def test_generate_fuzzed_sbc_frames_from_log_exception():
    mock_file_path = Path("dummy.jsonl")
    with patch("builtins.open", side_effect=PermissionError("Access denied")):
        with pytest.raises(PermissionError):
            gen = generate_fuzzed_sbc_frames_from_log(mock_file_path)
            await anext(gen)
