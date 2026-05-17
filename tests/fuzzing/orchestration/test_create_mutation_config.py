from fuzzing.orchestration.create_mutation_config import create_mutation_config
import pytest


@pytest.fixture
def mutation_config():
    return create_mutation_config()


def test_create_mutation_config_returns_dict():
    config = create_mutation_config()
    assert isinstance(config, dict)


def test_create_mutation_config_length(mutation_config):
    assert len(mutation_config) == 12


@pytest.mark.parametrize("expected_key, expected_type", [
    ("mutate_sbc_frame_syncword_field", float),
    ("mutate_sbc_frame_sampling_frequency_field", float),
    ("mutate_sbc_frame_blocks_field", float),
    ("mutate_sbc_frame_channel_mode_field", float),
    ("mutate_sbc_frame_allocation_method_field", float),
    ("mutate_sbc_frame_subbands_field", float),
    ("mutate_sbc_frame_bitpool_field", float),
    ("mutate_sbc_frame_valid_crc_field", float),
    ("mutate_sbc_frame_corrupt_crc_field", float),
    ("mutate_sbc_frame_join_information_field", float),
    ("mutate_sbc_frame_scale_factors_field", float),
    ("mutate_sbc_frame_audio_samples_field", float),
])
def test_create_mutation_config_keys_and_types(mutation_config, expected_key, expected_type):
    assert expected_key in mutation_config
    assert isinstance(mutation_config[expected_key], expected_type)


@pytest.mark.parametrize("expected_key, expected_value", [
    ("mutate_sbc_frame_syncword_field", 0.0),
    ("mutate_sbc_frame_sampling_frequency_field", 0.0),
    ("mutate_sbc_frame_blocks_field", 0.0),
    ("mutate_sbc_frame_channel_mode_field", 0.0),
    ("mutate_sbc_frame_allocation_method_field", 0.0),
    ("mutate_sbc_frame_subbands_field", 0.0),
    ("mutate_sbc_frame_bitpool_field", 0.0),
    ("mutate_sbc_frame_valid_crc_field", 0.0),
    ("mutate_sbc_frame_corrupt_crc_field", 0.0),
    ("mutate_sbc_frame_join_information_field", 0.0),
    ("mutate_sbc_frame_scale_factors_field", 0.0),
    ("mutate_sbc_frame_audio_samples_field", 0.0),
])
def test_create_mutation_config_values(mutation_config, expected_key, expected_value):
    assert mutation_config[expected_key] == expected_value
