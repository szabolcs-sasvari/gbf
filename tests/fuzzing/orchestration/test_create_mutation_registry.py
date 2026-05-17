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
from fuzzing.orchestration.create_mutation_registry import create_mutation_registry
import pytest


def test_create_mutation_registry():
    expected_registry = [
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
    
    registry = create_mutation_registry()
    
    assert registry == expected_registry
    assert len(registry) == 12
