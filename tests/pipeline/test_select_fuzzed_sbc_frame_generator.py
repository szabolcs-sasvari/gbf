from pathlib import Path
from pipeline.select_fuzzed_sbc_frame_generator import select_fuzzed_sbc_frame_generator
import pytest
from unittest.mock import mock_open, patch


def test_select_fuzzed_sbc_frame_generator_file_not_found():
    with patch.object(Path, 'exists', return_value=False):
        with pytest.raises(FileNotFoundError, match="Input data file not found!"):
            select_fuzzed_sbc_frame_generator(Path("non_existent.file"))


@pytest.mark.parametrize("suffix", [".jsonl", ".JSONL", ".JsOnL"])
@patch("pipeline.select_fuzzed_sbc_frame_generator.generate_fuzzed_sbc_frames_from_log")
def test_select_fuzzed_sbc_frame_generator_jsonl(mock_generate, suffix):
    mock_generate.return_value = "mocked_jsonl_generator"
    test_path = Path(f"data{suffix}")
    with patch.object(Path, 'exists', return_value=True):
        result = select_fuzzed_sbc_frame_generator(test_path)
        mock_generate.assert_called_once_with(test_path)
        assert result == "mocked_jsonl_generator"


@pytest.mark.parametrize("suffix", [".sbc", ".SBC", ".SbC"])
@patch("pipeline.select_fuzzed_sbc_frame_generator.generate_fuzzed_sbc_frames_from_mutation_config")
def test_select_fuzzed_sbc_frame_generator_sbc(mock_generate, suffix):
    mock_generate.return_value = "mocked_sbc_generator"
    mock_file_content = b"fake_sbc_data"
    test_path = Path(f"data{suffix}")
    
    with patch.object(Path, 'exists', return_value=True):
        with patch("builtins.open", mock_open(read_data=mock_file_content)) as mock_file:
            result = select_fuzzed_sbc_frame_generator(test_path)
            
            mock_file.assert_called_once_with(test_path, 'rb')
            mock_generate.assert_called_once_with(mock_file_content)
            assert result == "mocked_sbc_generator"


@pytest.mark.parametrize("suffix", [".txt", ".csv", ".mp3", ""])
def test_select_fuzzed_sbc_frame_generator_other_suffix(suffix):
    test_path = Path(f"data{suffix}")
    with patch.object(Path, 'exists', return_value=True):
        result = select_fuzzed_sbc_frame_generator(test_path)
        assert result is None
