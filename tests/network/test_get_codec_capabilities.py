from bumble.a2dp import A2DP_SBC_CODEC_TYPE, SbcMediaCodecInformation
from bumble.avdtp import AVDTP_AUDIO_MEDIA_TYPE, MediaCodecCapabilities
from network.get_codec_capabilities import get_codec_capabilities
import pytest
from unittest.mock import patch


@pytest.mark.parametrize("expected_media_type, expected_codec", [
    (AVDTP_AUDIO_MEDIA_TYPE, A2DP_SBC_CODEC_TYPE)
])
def test_get_codec_capabilities_returns_expected_structure(expected_media_type, expected_codec):
    result = get_codec_capabilities()
    
    assert isinstance(result, MediaCodecCapabilities)
    assert result.media_type == expected_media_type
    assert result.media_codec_type == expected_codec
    
    info = result.media_codec_information
    assert isinstance(info, SbcMediaCodecInformation)
    assert info.sampling_frequency == SbcMediaCodecInformation.SamplingFrequency.SF_44100
    assert info.channel_mode == SbcMediaCodecInformation.ChannelMode.JOINT_STEREO
    assert info.block_length == SbcMediaCodecInformation.BlockLength.BL_16
    assert info.subbands == SbcMediaCodecInformation.Subbands.S_8
    assert info.allocation_method == SbcMediaCodecInformation.AllocationMethod.LOUDNESS
    assert info.minimum_bitpool_value == 2
    assert info.maximum_bitpool_value == 53


@pytest.mark.parametrize("execution_count", [1, 3])
@patch("network.get_codec_capabilities.MediaCodecCapabilities")
@patch("network.get_codec_capabilities.SbcMediaCodecInformation")
def test_get_codec_capabilities_mocked_calls(mock_sbc_info, mock_media_caps, execution_count):
    for _ in range(execution_count):
        result = get_codec_capabilities()
        assert result == mock_media_caps.return_value
        
    assert mock_sbc_info.call_count == execution_count
    assert mock_media_caps.call_count == execution_count

    mock_sbc_info.assert_called_with(
        sampling_frequency=mock_sbc_info.SamplingFrequency.SF_44100,
        channel_mode=mock_sbc_info.ChannelMode.JOINT_STEREO,
        block_length=mock_sbc_info.BlockLength.BL_16,
        subbands=mock_sbc_info.Subbands.S_8,
        allocation_method=mock_sbc_info.AllocationMethod.LOUDNESS,
        minimum_bitpool_value=2,
        maximum_bitpool_value=53,
    )
    
    mock_media_caps.assert_called_with(
        media_type=AVDTP_AUDIO_MEDIA_TYPE,
        media_codec_type=A2DP_SBC_CODEC_TYPE,
        media_codec_information=mock_sbc_info.return_value
    )
