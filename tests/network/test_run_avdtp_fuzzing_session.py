from bumble.core import PhysicalTransport
from network.run_avdtp_fuzzing_session import run_avdtp_fuzzing_session
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture
def mock_connection():
    connection = MagicMock()
    connection.authenticate = AsyncMock()
    connection.encrypt = AsyncMock()
    connection.disconnect = AsyncMock()
    return connection


@pytest.fixture
def mock_device(mock_connection):
    device = MagicMock()
    device.connect = AsyncMock(return_value=mock_connection)
    return device


@pytest.fixture
def mock_chunk():
    return AsyncMock()


@pytest.mark.asyncio
@pytest.mark.parametrize("sink_address, service_version", [
    ('00:11:22:33:44:55', 'v1.3'),
    ('AA:BB:CC:DD:EE:FF', 'v1.2'),
])
@patch('network.run_avdtp_fuzzing_session.find_avdtp_service_with_connection')
@patch('network.run_avdtp_fuzzing_session.Protocol.connect')
@patch('network.run_avdtp_fuzzing_session.stream_packets')
async def test_run_avdtp_fuzzing_session_success(mock_stream_packets, mock_protocol_connect, mock_find_avdtp, mock_device, mock_connection, mock_chunk, sink_address, service_version):
    mock_find_avdtp.return_value = service_version
    mock_protocol_connect.return_value = 'mock_protocol'
    
    await run_avdtp_fuzzing_session(mock_device, sink_address, mock_chunk)
    
    mock_device.connect.assert_awaited_once_with(sink_address, transport=PhysicalTransport.BR_EDR)
    mock_connection.authenticate.assert_awaited_once()
    mock_connection.encrypt.assert_awaited_once()
    mock_find_avdtp.assert_awaited_once_with(mock_connection)
    mock_protocol_connect.assert_awaited_once_with(mock_connection, service_version)
    mock_stream_packets.assert_awaited_once_with(mock_chunk, 'mock_protocol')
    mock_connection.disconnect.assert_awaited_once()


@pytest.mark.asyncio
@patch('network.run_avdtp_fuzzing_session.find_avdtp_service_with_connection')
@patch('network.run_avdtp_fuzzing_session.Protocol.connect')
@patch('network.run_avdtp_fuzzing_session.stream_packets')
async def test_run_avdtp_fuzzing_session_no_service_version(mock_stream_packets, mock_protocol_connect, mock_find_avdtp, mock_device, mock_connection, mock_chunk):
    mock_find_avdtp.return_value = None
    
    await run_avdtp_fuzzing_session(mock_device, '00:11:22:33:44:55', mock_chunk)
    
    mock_device.connect.assert_awaited_once_with('00:11:22:33:44:55', transport=PhysicalTransport.BR_EDR)
    mock_connection.authenticate.assert_awaited_once()
    mock_connection.encrypt.assert_awaited_once()
    mock_find_avdtp.assert_awaited_once_with(mock_connection)
    
    mock_protocol_connect.assert_not_called()
    mock_stream_packets.assert_not_called()
    mock_connection.disconnect.assert_not_called()


@pytest.mark.asyncio
async def test_run_avdtp_fuzzing_session_connection_error(mock_device, mock_chunk):
    mock_device.connect.side_effect = ConnectionError("Failed to connect")
    
    with pytest.raises(ConnectionError, match="Failed to connect"):
        await run_avdtp_fuzzing_session(mock_device, '00:11:22:33:44:55', mock_chunk)
