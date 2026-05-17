from collections.abc import AsyncGenerator
from fuzzing.orchestration.apply_fuzzing_mutation import apply_fuzzing_mutation
from pipeline.generate_original_sbc_frames import generate_original_sbc_frames
from telemetry.log_fuzzed_frame import log_fuzzed_frame


async def generate_fuzzed_sbc_frames_from_mutation_config(sbc_file: bytes) -> AsyncGenerator[bytes, None]:
    sbc_frame_index = 0

    async for mutable_sbc_frame in generate_original_sbc_frames(sbc_file):
        mutated_sbc_frame           = bytearray(mutable_sbc_frame)
        sbc_frame_fuzzing_mutations = apply_fuzzing_mutation(mutated_sbc_frame)

        log_fuzzed_frame(sbc_frame_index, sbc_frame_fuzzing_mutations, bytes(mutated_sbc_frame))
        sbc_frame_index += 1

        yield bytes(mutated_sbc_frame)
