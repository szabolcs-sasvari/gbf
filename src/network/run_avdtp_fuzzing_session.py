from bumble.avdtp import find_avdtp_service_with_connection, Protocol
from bumble.core import PhysicalTransport
from bumble.device import Device
from collections.abc import Awaitable, Callable
from network.stream_packets import stream_packets


async def run_avdtp_fuzzing_session(dev: Device, sink_bluetooth_device_address: str, chunk: Callable[[int], Awaitable[bytes]]) -> None:
    connection = await dev.connect(sink_bluetooth_device_address, transport=PhysicalTransport.BR_EDR)
    
    await connection.authenticate()
    await connection.encrypt()
    
    service_version = await find_avdtp_service_with_connection(connection)
    if not service_version:
        return

    await stream_packets(chunk, await Protocol.connect(connection, service_version))
    await connection.disconnect()
