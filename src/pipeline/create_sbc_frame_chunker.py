from collections.abc import AsyncGenerator, Callable, Awaitable


def create_sbc_frame_chunker(fuzzed_sbc_frame_itr: AsyncGenerator[bytes, None]) -> Callable[[int], Awaitable[bytes]]:
    processed_fuzzed_sbc_frames_counter = 0
    processed_fuzzed_sbc_frames_buffer  = bytearray()

    async def process_fuzzed_sbc_frames(requested_bytes: int) -> bytes:
        nonlocal fuzzed_sbc_frame_itr, processed_fuzzed_sbc_frames_counter, processed_fuzzed_sbc_frames_buffer

        while len(processed_fuzzed_sbc_frames_buffer) < requested_bytes:
            next_fuzzed_sbc_frame = await anext(fuzzed_sbc_frame_itr, None)
            
            if not next_fuzzed_sbc_frame:
                break
            else:
                processed_fuzzed_sbc_frames_counter += 1
                processed_fuzzed_sbc_frames_buffer.extend(next_fuzzed_sbc_frame)

        if processed_fuzzed_sbc_frames_buffer:
            processed_fuzzed_sbc_frames_chunk = bytes(processed_fuzzed_sbc_frames_buffer[:requested_bytes])
            del processed_fuzzed_sbc_frames_buffer[:requested_bytes]
            return processed_fuzzed_sbc_frames_chunk
        else:
            return bytes()

    return process_fuzzed_sbc_frames
