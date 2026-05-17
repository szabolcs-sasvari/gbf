from collections.abc import Callable
from fuzzing.mutations.mutate_sbc_frame_all import (
    mutate_sbc_frame_allocation_method_field,
    mutate_sbc_frame_audio_samples_field,
    mutate_sbc_frame_bitpool_field,
    mutate_sbc_frame_blocks_field,
    mutate_sbc_frame_channel_mode_field,
    mutate_sbc_frame_corrupt_crc_field,
    mutate_sbc_frame_join_information_field,
    mutate_sbc_frame_sampling_frequency_field,
    mutate_sbc_frame_scale_factors_field,
    mutate_sbc_frame_subbands_field,
    mutate_sbc_frame_syncword_field,
    mutate_sbc_frame_valid_crc_field,
)


def create_mutation_registry() -> list[Callable[[bytearray], None]]:
    return [
        mutate_sbc_frame_syncword_field,
        mutate_sbc_frame_sampling_frequency_field,
        mutate_sbc_frame_blocks_field,
        mutate_sbc_frame_channel_mode_field,
        mutate_sbc_frame_allocation_method_field,
        mutate_sbc_frame_subbands_field,
        mutate_sbc_frame_bitpool_field,
        mutate_sbc_frame_valid_crc_field,
        mutate_sbc_frame_corrupt_crc_field,
        mutate_sbc_frame_join_information_field,
        mutate_sbc_frame_scale_factors_field,
        mutate_sbc_frame_audio_samples_field
    ]
