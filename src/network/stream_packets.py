from bumble.a2dp import (
    A2DP_SBC_CODEC_TYPE,
    SbcPacketSource
)
from bumble.avdtp import (
    AVDTP_AUDIO_MEDIA_TYPE,
    MediaPacketPump,
    Protocol
)
from collections.abc import Awaitable, Callable
from network.get_codec_capabilities import get_codec_capabilities


async def stream_packets(chunk: Callable[[int], Awaitable[bytes]], protocol: Protocol) -> None:
    await protocol.discover_remote_endpoints()

    snk = protocol.find_remote_sink_by_codec(AVDTP_AUDIO_MEDIA_TYPE, A2DP_SBC_CODEC_TYPE)
    if snk is None:
        return
    
    packet_source = SbcPacketSource(chunk, protocol.l2cap_channel.peer_mtu)
    packet_pump   = MediaPacketPump(packet_source.packets)

    src    = protocol.add_source(get_codec_capabilities(), packet_pump)
    stream = await protocol.create_stream(src, snk)

    await stream.start()
    await packet_pump.wait_for_completion()
    await stream.close()
