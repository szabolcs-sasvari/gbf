from bumble.a2dp import A2DP_SBC_CODEC_TYPE
from bumble.avdtp import AVDTP_AUDIO_MEDIA_TYPE
from network.stream_packets import stream_packets
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_stream_packets_no_sink():
    protocol = MagicMock()
    protocol.discover_remote_endpoints = AsyncMock()
    protocol.find_remote_sink_by_codec = MagicMock(return_value=None)
    chunk = AsyncMock()
    
    await stream_packets(chunk, protocol)
    
    protocol.discover_remote_endpoints.assert_awaited_once()
    protocol.find_remote_sink_by_codec.assert_called_once_with(AVDTP_AUDIO_MEDIA_TYPE, A2DP_SBC_CODEC_TYPE)
    protocol.add_source.assert_not_called()


@pytest.mark.asyncio
@patch("network.stream_packets.get_codec_capabilities")
@patch("network.stream_packets.MediaPacketPump")
@patch("network.stream_packets.SbcPacketSource")
async def test_stream_packets_with_sink(mock_sbc_packet_source, mock_media_packet_pump, mock_get_codec_capabilities):
    protocol = MagicMock()
    protocol.discover_remote_endpoints = AsyncMock()
    
    snk = MagicMock()
    protocol.find_remote_sink_by_codec = MagicMock(return_value=snk)
    protocol.l2cap_channel.peer_mtu = 672
    chunk = AsyncMock()
    
    mock_source_instance = MagicMock()
    mock_source_instance.packets = "packets"
    mock_sbc_packet_source.return_value = mock_source_instance
    
    mock_pump_instance = AsyncMock()
    mock_media_packet_pump.return_value = mock_pump_instance
    
    mock_capabilities = MagicMock()
    mock_get_codec_capabilities.return_value = mock_capabilities
    
    src = MagicMock()
    protocol.add_source = MagicMock(return_value=src)
    
    stream = MagicMock()
    stream.start = AsyncMock()
    stream.close = AsyncMock()
    protocol.create_stream = AsyncMock(return_value=stream)
    
    await stream_packets(chunk, protocol)
    
    protocol.discover_remote_endpoints.assert_awaited_once()
    protocol.find_remote_sink_by_codec.assert_called_once_with(AVDTP_AUDIO_MEDIA_TYPE, A2DP_SBC_CODEC_TYPE)
    mock_sbc_packet_source.assert_called_once_with(chunk, 672)
    mock_media_packet_pump.assert_called_once_with("packets")
    mock_get_codec_capabilities.assert_called_once()
    protocol.add_source.assert_called_once_with(mock_capabilities, mock_pump_instance)
    protocol.create_stream.assert_awaited_once_with(src, snk)
    stream.start.assert_awaited_once()
    mock_pump_instance.wait_for_completion.assert_awaited_once()
    stream.close.assert_awaited_once()
