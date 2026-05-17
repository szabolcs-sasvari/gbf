from pipeline.generate_original_sbc_frames import generate_original_sbc_frames
import pytest
from unittest.mock import MagicMock, patch


async def mock_async_generator(items):
    for item in items:
        yield item


class MockFrame:
    def __init__(self, payload):
        self.payload = payload


@pytest.mark.asyncio
@pytest.mark.parametrize("sbc_file", [b"", None])
async def test_generate_original_sbc_frames_empty(sbc_file):
    frames = [f async for f in generate_original_sbc_frames(sbc_file)]
    assert frames == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mock_payloads",
    [
        [],
        [b"frame1"],
        [b"frame1", b"frame2", b"frame3"],
    ]
)
@patch("pipeline.generate_original_sbc_frames.read_original_bytes_from_sbc_file")
@patch("pipeline.generate_original_sbc_frames.SbcParser")
async def test_generate_original_sbc_frames_with_data(mock_sbc_parser_class, mock_read, mock_payloads):
    mock_file = b"mockfiledata"
    
    mock_reader = MagicMock()
    mock_read.return_value = mock_reader
    
    mock_parser_instance = MagicMock()
    mock_frames = [MockFrame(payload) for payload in mock_payloads]
    mock_parser_instance.frames = mock_async_generator(mock_frames)
    mock_sbc_parser_class.return_value = mock_parser_instance
    
    result = [f async for f in generate_original_sbc_frames(mock_file)]
    
    assert result == mock_payloads
    mock_read.assert_called_once_with(mock_file, False)
    mock_sbc_parser_class.assert_called_once_with(mock_reader)


@pytest.mark.asyncio
@patch("pipeline.generate_original_sbc_frames.read_original_bytes_from_sbc_file")
@patch("pipeline.generate_original_sbc_frames.SbcParser")
async def test_generate_original_sbc_frames_parser_exception(mock_sbc_parser_class, mock_read):
    mock_file = b"mockfiledata"
    
    mock_reader = MagicMock()
    mock_read.return_value = mock_reader
    
    async def failing_generator():
        yield MockFrame(b"good frame")
        raise ValueError("Parser error in frames stream")
        
    mock_parser_instance = MagicMock()
    mock_parser_instance.frames = failing_generator()
    mock_sbc_parser_class.return_value = mock_parser_instance
    
    generator = generate_original_sbc_frames(mock_file)
    first_frame = await anext(generator)
    assert first_frame == b"good frame"
    
    with pytest.raises(ValueError, match="Parser error in frames stream"):
        await anext(generator)
