from main import run_gbf
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "cli_args, expected_avdtp_called",
    [
        (
            {
                "source_bluetooth_device_id": "usb:0",
                "bumble_device_config": "device.json",
                "input_data_path": "data.sbc",
                "sink_bluetooth_device_address": "00:11:22:33:44:55",
            },
            True,
        ),
        (
            {
                "source_bluetooth_device_id": "usb:0",
                "bumble_device_config": "device.json",
                "input_data_path": "data.sbc",
                "sink_bluetooth_device_address": "",
            },
            False,
        ),
        (
            {
                "source_bluetooth_device_id": "usb:0",
                "bumble_device_config": "device.json",
                "input_data_path": "data.sbc",
                "sink_bluetooth_device_address": None,
            },
            False,
        ),
    ],
)
@patch("main.parse_cli_arguments")
@patch("main.open_transport", new_callable=AsyncMock)
@patch("main.setup_bumble_device", new_callable=AsyncMock)
@patch("main.select_fuzzed_sbc_frame_generator")
@patch("main.create_sbc_frame_chunker")
@patch("main.run_avdtp_fuzzing_session", new_callable=AsyncMock)
async def test_run_gbf(
    mock_run_avdtp_fuzzing_session,
    mock_create_sbc_frame_chunker,
    mock_select_fuzzed_sbc_frame_generator,
    mock_setup_bumble_device,
    mock_open_transport,
    mock_parse_cli_arguments,
    cli_args,
    expected_avdtp_called,
):
    mock_parse_cli_arguments.return_value = cli_args
    mock_transport = AsyncMock()

    mock_transport_context = AsyncMock()
    mock_transport_context.__aenter__.return_value = mock_transport
    mock_transport_context.__aexit__.return_value = False
    mock_open_transport.return_value = mock_transport_context

    mock_bumble_device = MagicMock()
    mock_setup_bumble_device.return_value = mock_bumble_device

    mock_generator = MagicMock()
    mock_select_fuzzed_sbc_frame_generator.return_value = mock_generator

    mock_chunker = MagicMock()
    mock_create_sbc_frame_chunker.return_value = mock_chunker

    argv = ["main.py", "--some", "args"]
    await run_gbf(argv)

    mock_parse_cli_arguments.assert_called_once_with(argv)
    mock_open_transport.assert_called_once_with(cli_args["source_bluetooth_device_id"])
    mock_setup_bumble_device.assert_called_once_with(mock_transport, cli_args["bumble_device_config"])
    
    import pathlib
    mock_select_fuzzed_sbc_frame_generator.assert_called_once_with(pathlib.Path(cli_args["input_data_path"]))
    mock_create_sbc_frame_chunker.assert_called_once_with(mock_generator)

    if expected_avdtp_called:
        mock_run_avdtp_fuzzing_session.assert_called_once_with(
            mock_bumble_device, cli_args["sink_bluetooth_device_address"], mock_chunker
        )
    else:
        mock_run_avdtp_fuzzing_session.assert_not_called()


def test_main_execution():
    import main
    
    with open(main.__file__, 'r', encoding='utf-8') as f:
        code = compile(f.read(), main.__file__, 'exec')
    
    mock_argv = ['main.py', 'config.json', 'hci0', '11:22:33:44:55:66', 'data.sbc']
    
    with patch('main.logging.setup_basic_logging') as mock_setup, \
         patch('asyncio.run') as mock_run, \
         patch('sys.argv', mock_argv):

        def fake_run(coro):
            coro.close()
        mock_run.side_effect = fake_run
        
        d = main.__dict__.copy()
        d['__name__'] = '__main__'
        
        exec(code, d)

        mock_setup.assert_called_once_with('DEBUG')
        mock_run.assert_called_once()
