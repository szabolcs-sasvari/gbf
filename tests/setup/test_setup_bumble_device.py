from bumble.transport import Transport
from setup.setup_bumble_device import setup_bumble_device
import pytest
from unittest.mock import AsyncMock, MagicMock, mock_open, patch


@pytest.fixture
def mock_hci_transport():
    transport = MagicMock(spec=Transport)
    transport.source = MagicMock()
    transport.sink = MagicMock()
    return transport


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "config_path, has_host",
    [
        ("valid_config.json", True),
        ("another_config.json", True),
    ]
)
@patch("setup.setup_bumble_device.Device")
@patch("setup.setup_bumble_device.makedirs")
@patch("builtins.open", new_callable=mock_open)
@patch("setup.setup_bumble_device.PcapSnooper")
@patch("setup.setup_bumble_device.make_audio_source_service_sdp_records")
@patch("setup.setup_bumble_device.datetime")
async def test_setup_bumble_device_happy_path(
    mock_datetime,
    mock_make_sdp,
    mock_snooper,
    mock_open_file,
    mock_makedirs,
    mock_device_class,
    config_path,
    has_host,
    mock_hci_transport
):
    mock_device = MagicMock()
    mock_device_class.from_config_file_with_hci.return_value = mock_device
    mock_device.host = MagicMock() if has_host else None
    mock_device.power_on = AsyncMock()
    
    mock_make_sdp.return_value = "mocked_sdp_record"
    
    mock_datetime.now.return_value.strftime.return_value = "01-01-2026_12-00-00"

    result = await setup_bumble_device(mock_hci_transport, config_path)

    mock_device_class.from_config_file_with_hci.assert_called_once_with(
        config_path, mock_hci_transport.source, mock_hci_transport.sink
    )
    mock_make_sdp.assert_called_once_with(0x00010001)
    assert mock_device.sdp_service_records == {0x00010001: "mocked_sdp_record"}
    assert mock_device.classic_enabled is True
    
    mock_makedirs.assert_called_once_with("logs", exist_ok=True)
    mock_open_file.assert_called_once_with("logs/session_01-01-2026_12-00-00.pcap", "wb", buffering=0)
    mock_snooper.assert_called_once_with(mock_open_file())
    assert mock_device.host.snooper == mock_snooper()
    
    mock_device.power_on.assert_awaited_once()
    assert result == mock_device


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "config_path",
    [
        ("invalid_config.json",),
        ("empty_config.json",),
    ]
)
@patch("setup.setup_bumble_device.Device")
@patch("setup.setup_bumble_device.makedirs")
@patch("builtins.open", new_callable=mock_open)
async def test_setup_bumble_device_no_host_raises_value_error(
    mock_open_file,
    mock_makedirs,
    mock_device_class,
    config_path,
    mock_hci_transport
):
    mock_device = MagicMock()
    mock_device_class.from_config_file_with_hci.return_value = mock_device
    mock_device.host = None

    with pytest.raises(ValueError, match="Device does not have an initialized host!"):
        await setup_bumble_device(mock_hci_transport, config_path)

    mock_device.power_on.assert_not_called()
    mock_open_file.assert_not_called()
