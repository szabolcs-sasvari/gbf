from pipeline.create_sbc_frame_chunker import create_sbc_frame_chunker
import pytest


async def mock_async_generator(frames_to_yield):
    for frame in frames_to_yield:
        yield frame


@pytest.mark.asyncio
async def test_create_sbc_frame_chunker_empty_generator():
    gen = mock_async_generator([])
    chunk_func = create_sbc_frame_chunker(gen)
    result = await chunk_func(5)
    assert result == b""


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "frames_to_yield, requests, expected_chunks",
    [
        (
            [b"12", b"34"],
            [2, 2, 2],
            [b"12", b"34", b""]
        ),
        (
            [b"12", b"345"],
            [3, 3],
            [b"123", b"45"]
        ),
        (
            [b"12345"],
            [2, 2, 2],
            [b"12", b"34", b"5"]
        ),
        (
            [b"a", b"bc", b"def"],
            [2, 3, 2],
            [b"ab", b"cde", b"f"]
        ),
        (
            [],
            [1],
            [b""]
        ),
        (
            [b"xyz"],
            [0],
            [b""]
        ),
        (
            [b"abc"],
            [10],
            [b"abc"]
        )
    ]
)
async def test_create_sbc_frame_chunker_parametrized(frames_to_yield, requests, expected_chunks):
    gen = mock_async_generator(frames_to_yield)
    chunker = create_sbc_frame_chunker(gen)
    
    results = []
    for req in requests:
        res = await chunker(req)
        results.append(res)
    
    assert results == expected_chunks


@pytest.mark.asyncio
async def test_create_sbc_frame_chunker_state_retention():
    gen = mock_async_generator([b"hello", b"world", b"!"])
    chunk_func = create_sbc_frame_chunker(gen)

    assert await chunk_func(2) == b"he"
    assert await chunk_func(1) == b"l"
    assert await chunk_func(5) == b"lowor"
    assert await chunk_func(4) == b"ld!"
    assert await chunk_func(10) == b""
