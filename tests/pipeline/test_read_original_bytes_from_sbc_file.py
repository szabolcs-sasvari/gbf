from pipeline.generate_original_sbc_frames import generate_original_sbc_frames
from pipeline.read_original_bytes_from_sbc_file import read_original_bytes_from_sbc_file
import pytest
from unittest.mock import MagicMock, patch


@pytest.mark.asyncio
@pytest.mark.parametrize("sbc_bytes,requests,expected_responses", [
    (b"12345", [5], [b"12345"]),
    (b"12345", [2, 3], [b"12", b"345"]),
    (b"12345", [10, 2], [b"12345", b""]),
    (b"", [5], [b""]),
    (b"12345", [3, 10], [b"123", b"45"])
])
async def test_read_original_bytes_from_sbc_file_finite(sbc_bytes: bytes, requests: list[int], expected_responses: list[bytes]):
    reader = read_original_bytes_from_sbc_file(sbc_bytes, infinite_stream=False)
    for req_size, expected in zip(requests, expected_responses):
        assert await reader(req_size) == expected


@pytest.mark.asyncio
async def test_read_original_bytes_from_sbc_file_infinite():
    sbc_bytes = b"abc"
    reader = read_original_bytes_from_sbc_file(sbc_bytes, infinite_stream=True)

    assert await reader(4) == b"abca"
    assert await reader(5) == b"bcabc"
    assert await reader(1) == b"a"


@pytest.mark.asyncio
async def test_generate_original_sbc_frames_empty():
    results = [frame async for frame in generate_original_sbc_frames(b"")]
    assert results == []


@pytest.mark.asyncio
@patch("pipeline.generate_original_sbc_frames.SbcParser")
async def test_generate_original_sbc_frames_with_data(mock_sbc_parser_class):
    mock_frame_1 = MagicMock()
    mock_frame_1.payload = b"payload1"
    
    mock_frame_2 = MagicMock()
    mock_frame_2.payload = b"payload2"

    async def mock_frames_generator():
        yield mock_frame_1
        yield mock_frame_2
        
    mock_parser_instance = mock_sbc_parser_class.return_value
    mock_parser_instance.frames = mock_frames_generator()

    results = [frame async for frame in generate_original_sbc_frames(b"dummy_data")]
    
    assert results == [b"payload1", b"payload2"]
    mock_sbc_parser_class.assert_called_once()
