import atexit
from datetime import datetime
from json import dumps
from os import makedirs
from time import time


def log_fuzzed_frame(sbc_frame_index: int, sbc_frame_fuzzing_mutations: list[dict], bytes_hex_data: bytes) -> None:
    if not hasattr(log_fuzzed_frame, "file"):
        makedirs("logs", exist_ok=True)
        log_fuzzed_frame.file = open(f"logs/session_{datetime.now().strftime("%d-%m-%Y_%H-%M-%S")}_fuzz.jsonl", "a", buffering=1)
        atexit.register(log_fuzzed_frame.file.close)

    if not sbc_frame_fuzzing_mutations:
        sbc_frame_fuzzing_mutations = []

    log_fuzzed_frame.file.write(dumps(
        {
            "timestamp": time(),
            "sbc_frame_index": sbc_frame_index,
            "sbc_frame_fuzzing_mutations": sbc_frame_fuzzing_mutations,
            "sbc_frame_raw_hex_data": bytes_hex_data.hex()
        }
    ) + "\n")
