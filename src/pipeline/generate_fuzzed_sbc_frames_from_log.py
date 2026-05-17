from collections.abc import AsyncGenerator
from json import JSONDecodeError, loads
from pathlib import Path
from telemetry.log_fuzzed_frame import log_fuzzed_frame


async def generate_fuzzed_sbc_frames_from_log(log_path: Path) -> AsyncGenerator[bytes, None]:
    with open(log_path, 'r', encoding='utf-8') as log_file:
        for index, line in enumerate(log_file, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                fuzz_record  = loads(line)
                raw_hex_data = fuzz_record.get("sbc_frame_raw_hex_data")
                
                if not raw_hex_data:
                    continue

                bytes_hex_data = bytes.fromhex(raw_hex_data)

                log_fuzzed_frame(
                    fuzz_record.get("sbc_frame_index", index - 1),
                    fuzz_record.get("sbc_frame_fuzzing_mutations", []),
                    bytes_hex_data
                )

                yield bytes_hex_data
            except JSONDecodeError:
                continue
            except ValueError:
                continue
