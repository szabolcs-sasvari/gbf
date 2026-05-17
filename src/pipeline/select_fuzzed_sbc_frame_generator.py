from collections.abc import AsyncGenerator
from pathlib import Path
from pipeline.generate_fuzzed_sbc_frames_from_log import generate_fuzzed_sbc_frames_from_log
from pipeline.generate_fuzzed_sbc_frames_from_mutation_config import generate_fuzzed_sbc_frames_from_mutation_config


def select_fuzzed_sbc_frame_generator(input_data_path: Path) -> AsyncGenerator[bytes, None]:
    if not input_data_path.exists():
        raise FileNotFoundError("Input data file not found!")

    if input_data_path.suffix.lower() == '.jsonl':
        return generate_fuzzed_sbc_frames_from_log(input_data_path)

    elif input_data_path.suffix.lower() == '.sbc':
        with open(input_data_path, 'rb') as input_sbc_file:
            return generate_fuzzed_sbc_frames_from_mutation_config(input_sbc_file.read())
