from bumble.a2dp import make_audio_source_service_sdp_records
from bumble.device import Device
from bumble.snoop import PcapSnooper
from bumble.transport import Transport
from datetime import datetime
from os import makedirs


async def setup_bumble_device(hci_transport: Transport, bumble_device_config: str) -> Device:
    device                     = Device.from_config_file_with_hci(bumble_device_config, hci_transport.source, hci_transport.sink)
    device.sdp_service_records = {0x00010001: make_audio_source_service_sdp_records(0x00010001)}
    device.classic_enabled     = True

    makedirs("logs", exist_ok=True)

    if device.host:
        device.host.snooper = PcapSnooper(open(f"logs/session_{datetime.now().strftime("%d-%m-%Y_%H-%M-%S")}.pcap", "wb", buffering=0))
    else:
        raise ValueError("Device does not have an initialized host!")

    await device.power_on()
    return device
