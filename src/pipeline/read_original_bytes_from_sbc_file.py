from collections.abc import Callable, Awaitable


def read_original_bytes_from_sbc_file(sbc_file: bytes, infinite_stream: bool = False) -> Callable[[int], Awaitable[bytes]]:
    processed_original_bytes_index  = 0
    processed_original_bytes_buffer = bytearray()

    async def process_original_bytes_from_sbc_file(requested_bytes: int) -> bytes:
        nonlocal sbc_file, processed_original_bytes_index, processed_original_bytes_buffer

        while len(processed_original_bytes_buffer) < requested_bytes:
            if processed_original_bytes_index >= len(sbc_file) and infinite_stream:
                processed_original_bytes_index = 0

            original_bytes_needed     = requested_bytes - len(processed_original_bytes_buffer)
            next_original_bytes_chunk = sbc_file[processed_original_bytes_index:processed_original_bytes_index + original_bytes_needed]

            if not next_original_bytes_chunk:
                break
            else:
                processed_original_bytes_index += len(next_original_bytes_chunk)
                processed_original_bytes_buffer.extend(next_original_bytes_chunk)

        if processed_original_bytes_buffer:
            processed_original_bytes_chunk = bytes(processed_original_bytes_buffer[:requested_bytes])
            del processed_original_bytes_buffer[:requested_bytes]
            return processed_original_bytes_chunk
        else:
            return bytes()

    return process_original_bytes_from_sbc_file
