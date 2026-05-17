from pipeline.generate_fuzzed_sbc_frames_from_mutation_config import generate_fuzzed_sbc_frames_from_mutation_config
import pytest
from unittest.mock import call, patch


async def mock_generate_original_sbc_frames_impl(frames):
    for frame in frames:
        yield frame


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "sbc_file_content, original_frames, mutated_frames, mutations_log, expected_yields",
    [
        (b"", [], [], [], []),
        (
            b"dummy_sbc_content",
            [b"\x9c\xb0\x00\x00"],
            [bytearray(b"\x9c\xb0\xff\x00")],
            [[{"target_field": "bitpool", "mutated_value": 255}]],
            [b"\x9c\xb0\xff\x00"]
        ),
        (
            b"large_dummy_sbc",
            [b"\x9c\x01\x00", b"\x9c\x02\x00", b"\x9c\x03\x00"],
            [bytearray(b"\xff\x01\x00"), bytearray(b"\xff\x02\x00"), bytearray(b"\xff\x03\x00")],
            [[{"target": "1"}], [{"target": "2"}], [{"target": "3"}]],
            [b"\xff\x01\x00", b"\xff\x02\x00", b"\xff\x03\x00"]
        ),
    ]
)
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.generate_original_sbc_frames")
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.apply_fuzzing_mutation")
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.log_fuzzed_frame")
async def test_generate_fuzzed_sbc_frames_from_mutation_config_happy_paths(
    mock_log,
    mock_apply,
    mock_generate,
    sbc_file_content,
    original_frames,
    mutated_frames,
    mutations_log,
    expected_yields
):
    mock_generate.return_value = mock_generate_original_sbc_frames_impl(original_frames)

    def side_effect(mutable_frame):
        idx = original_frames.index(bytes(mutable_frame))
        if mutated_frames:
            mutable_frame[:] = mutated_frames[idx]
        return mutations_log[idx] if mutations_log else []
    
    mock_apply.side_effect = side_effect

    generator = generate_fuzzed_sbc_frames_from_mutation_config(sbc_file_content)
    
    results = []
    async for frame in generator:
        results.append(frame)
        
    assert results == expected_yields
    mock_generate.assert_called_once_with(sbc_file_content)
    
    assert mock_apply.call_count == len(original_frames)
    assert mock_log.call_count == len(original_frames)

    expected_log_calls = []
    for i in range(len(original_frames)):
        expected_log_calls.append(
            call(i, mutations_log[i] if mutations_log else [], expected_yields[i])
        )
    mock_log.assert_has_calls(expected_log_calls)


@pytest.mark.asyncio
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.generate_original_sbc_frames")
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.apply_fuzzing_mutation")
@patch("pipeline.generate_fuzzed_sbc_frames_from_mutation_config.log_fuzzed_frame")
async def test_generate_fuzzed_sbc_frames_from_mutation_config_edge_case_exception(
    mock_log,
    mock_apply,
    mock_generate
):
    async def mock_gen():
        yield b"\x00\x00"
        
    mock_generate.return_value = mock_gen()
    mock_apply.side_effect = Exception("Deliberate fuzzer crash!")
    
    generator = generate_fuzzed_sbc_frames_from_mutation_config(b"crash_content")
    
    with pytest.raises(Exception, match="Deliberate fuzzer crash!"):
        async for _ in generator:
            pass
            
    mock_generate.assert_called_once_with(b"crash_content")
    assert mock_apply.call_count == 1
    mock_log.assert_not_called()
