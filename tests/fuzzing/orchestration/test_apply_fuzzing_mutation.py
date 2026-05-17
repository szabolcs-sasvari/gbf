from fuzzing.orchestration.apply_fuzzing_mutation import apply_fuzzing_mutation
import pytest
from unittest.mock import MagicMock, patch


@pytest.fixture
def mock_mutation_config():
    with patch("fuzzing.orchestration.apply_fuzzing_mutation.create_mutation_config") as mock:
        yield mock


@pytest.fixture
def mock_mutation_registry():
    with patch("fuzzing.orchestration.apply_fuzzing_mutation.create_mutation_registry") as mock:
        yield mock


@pytest.fixture
def mock_random():
    with patch("fuzzing.orchestration.apply_fuzzing_mutation.random") as mock:
        yield mock


@pytest.fixture
def mock_get_length():
    with patch("fuzzing.orchestration.apply_fuzzing_mutation.get_scale_factors_and_join_information_fields_length") as mock:
        yield mock


def test_apply_fuzzing_mutation_frame_too_short():
    short_frame = bytearray([0x9C, 0x11, 0x22])
    with pytest.raises(UnboundLocalError):
        apply_fuzzing_mutation(short_frame)


def test_apply_fuzzing_mutation_no_mutations_triggered(mock_mutation_config, mock_mutation_registry, mock_random):
    mock_mutation_config.return_value = {"mutate_sbc_frame_syncword_field": 0.5}
    
    mock_func = MagicMock()
    mock_func.__name__ = "mutate_sbc_frame_syncword_field"
    mock_mutation_registry.return_value = [mock_func]

    mock_random.return_value = 1.0
    
    frame = bytearray([0x9C, 0x3d, 0x22, 0x11, 0x00])
    result = apply_fuzzing_mutation(frame)
    
    assert len(result) == 1
    assert result[0]["target_field"] == "syncword"
    assert result[0]["mutated_value"] == "-"

    mock_func.assert_not_called()


def test_apply_fuzzing_mutation_with_exception_in_mutation(mock_mutation_config, mock_mutation_registry, mock_random):
    mock_mutation_config.return_value = {"mutate_sbc_frame_sampling_frequency_field": 1.0}
    
    def buggy_mutation(frame):
        raise ValueError("Bug!")
    buggy_mutation.__name__ = "mutate_sbc_frame_sampling_frequency_field"
    
    mock_mutation_registry.return_value = [buggy_mutation]
    mock_random.return_value = 0.5
    
    frame = bytearray([0x9C, 0x3d, 0x22, 0x11, 0x00])
    original_frame = frame.copy()
    
    result = apply_fuzzing_mutation(frame)
    
    assert list(frame) == list(original_frame)
    assert result[0]["mutated_value"] == "-"


def test_apply_fuzzing_mutation_returns_none(mock_mutation_config, mock_mutation_registry, mock_random):
    mock_mutation_config.return_value = {"mutate_sbc_frame_blocks_field": 1.0}
    
    mock_func = MagicMock(return_value=None)
    mock_func.__name__ = "mutate_sbc_frame_blocks_field"
    
    mock_mutation_registry.return_value = [mock_func]
    mock_random.return_value = 0.5
    
    frame = bytearray([0x9C, 0x3d, 0x22, 0x11, 0x00])
    original_frame = frame.copy()
    
    result = apply_fuzzing_mutation(frame)
    
    assert list(frame) == list(original_frame)
    assert result[0]["mutated_value"] == "-"


def test_apply_fuzzing_mutation_unchanged_frame(mock_mutation_config, mock_mutation_registry, mock_random):
    mock_mutation_config.return_value = {"mutate_sbc_frame_channel_mode_field": 1.0}
    
    def identical_mutation(f):
        return bytearray(f)
    identical_mutation.__name__ = "mutate_sbc_frame_channel_mode_field"
    
    mock_mutation_registry.return_value = [identical_mutation]
    mock_random.return_value = 0.5
    
    frame = bytearray([0x9C, 0x3d, 0x22, 0x11, 0x00])
    result = apply_fuzzing_mutation(frame)
    
    assert result[0]["mutated_value"] == "-"


@pytest.mark.parametrize("mock_name,expected_field,change_func,expected_mutated_value", [
    ("mutate_sbc_frame_syncword_field", "syncword", lambda f: bytearray([0x00, f[1], f[2], f[3], f[4]]), 0x00),
    ("mutate_sbc_frame_sampling_frequency_field", "sampling_frequency", lambda f: bytearray([f[0], f[1] ^ 0xC0, f[2], f[3], f[4]]), ((0x3F ^ 0xC0) >> 6) & 3),
    ("mutate_sbc_frame_blocks_field", "blocks", lambda f: bytearray([f[0], f[1] ^ 0x30, f[2], f[3], f[4]]), ((0x3F ^ 0x30) >> 4) & 3),
    ("mutate_sbc_frame_channel_mode_field", "channel_mode", lambda f: bytearray([f[0], f[1] ^ 0x0C, f[2], f[3], f[4]]), ((0x3F ^ 0x0C) >> 2) & 3),
    ("mutate_sbc_frame_allocation_method_field", "allocation_method", lambda f: bytearray([f[0], f[1] ^ 0x02, f[2], f[3], f[4]]), ((0x3F ^ 0x02) >> 1) & 1),
    ("mutate_sbc_frame_subbands_field", "subbands", lambda f: bytearray([f[0], f[1] ^ 0x01, f[2], f[3], f[4]]), (0x3F ^ 0x01) & 1),
    ("mutate_sbc_frame_bitpool_field", "bitpool", lambda f: bytearray([f[0], f[1], 0xFF, f[3], f[4]]), 0xFF),
    ("mutate_sbc_frame_valid_crc_field", "valid_crc", lambda f, l: bytearray([f[0], f[1], f[2], 0xFF, f[4]]), 0xFF),
    ("mutate_sbc_frame_corrupt_crc_field", "corrupt_crc", lambda f, l: bytearray([f[0], f[1], f[2], 0x00, f[4]]), 0x00),
    ("mutate_sbc_frame_join_information_field", "join_information", lambda f: bytearray([f[0], f[1], f[2], f[3], 0xAA]), 0xAA),
    ("mutate_sbc_frame_audio_samples_field", "audio_samples", lambda f: bytearray([0xDD, 0xDD, 0xDD, 0xDD, 0xDD]), "-")
])
def test_apply_fuzzing_mutation_field_modifications(
    mock_mutation_config, mock_mutation_registry, mock_random, mock_get_length,
    mock_name, expected_field, change_func, expected_mutated_value
):
    mock_mutation_config.return_value = {mock_name: 1.0}
    
    mock_func = MagicMock(side_effect=change_func)
    mock_func.__name__ = mock_name
    mock_mutation_registry.return_value = [mock_func]
    
    mock_random.return_value = 0.5
    mock_get_length.return_value = 2

    frame = bytearray([0x9C, 0x3F, 0x22, 0x11, 0x01])
    
    result = apply_fuzzing_mutation(frame)
    
    assert len(result) == 1
    assert result[0]["target_field"] == expected_field
    assert result[0]["mutated_value"] == expected_mutated_value

    if "crc" in mock_name:
        mock_get_length.assert_called_once_with(0x3F)


def test_apply_fuzzing_mutation_join_information_too_short(mock_mutation_config, mock_mutation_registry, mock_random):
    mock_mutation_config.return_value = {"mutate_sbc_frame_join_information_field": 1.0}

    mock_func = MagicMock(return_value=bytearray([0x9C, 0x3F, 0x22, 0x11]))
    mock_func.__name__ = "mutate_sbc_frame_join_information_field"
    
    mock_mutation_registry.return_value = [mock_func]
    mock_random.return_value = 0.5

    frame = bytearray([0x9C, 0x3F, 0x22, 0x77])
    
    result = apply_fuzzing_mutation(frame)

    assert len(result) == 1
    assert result[0]["target_field"] == "join_information"
    assert result[0]["mutated_value"] == "-"
