from setup.parse_cli_arguments import parse_cli_arguments
import pytest


@pytest.mark.parametrize(
    "argv, expected",
    [
        (
            ["main.py", "config.json", "usb:0", "00:11:22:33:44:55", "data.sbc"],
            {
                "bumble_device_config": "config.json",
                "source_bluetooth_device_id": "usb:0",
                "sink_bluetooth_device_address": "00:11:22:33:44:55",
                "input_data_path": "data.sbc",
            },
        ),
        (
            ["script", "A", "B", "C", "D"],
            {
                "bumble_device_config": "A",
                "source_bluetooth_device_id": "B",
                "sink_bluetooth_device_address": "C",
                "input_data_path": "D",
            },
        ),
        (
            ["", "1", "2", "3", "4"],
            {
                "bumble_device_config": "1",
                "source_bluetooth_device_id": "2",
                "sink_bluetooth_device_address": "3",
                "input_data_path": "4",
            },
        ),
    ],
)
def test_parse_cli_arguments_success(argv, expected):
    assert parse_cli_arguments(argv) == expected


@pytest.mark.parametrize(
    "argv",
    [
        ["main.py"],
        ["main.py", "config.json"],
        ["main.py", "config.json", "usb:0"],
        ["main.py", "config.json", "usb:0", "00:11:22:33:44:55"],
    ]
)
def test_parse_cli_arguments_missing_arguments(argv, capsys):
    with pytest.raises(SystemExit) as exc_info:
        parse_cli_arguments(argv)
    assert exc_info.value.code == 2


@pytest.mark.parametrize(
    "argv",
    [
        ["main.py", "1", "2", "3", "4", "5"],
        ["main.py", "1", "2", "3", "4", "5", "6"],
    ]
)
def test_parse_cli_arguments_too_many_arguments(argv, capsys):
    with pytest.raises(SystemExit) as exc_info:
        parse_cli_arguments(argv)
    assert exc_info.value.code == 2


@pytest.mark.parametrize(
    "argv",
    [
        ["main.py", "-h"],
        ["main.py", "--help"],
    ]
)
def test_parse_cli_arguments_help(argv, capsys):
    with pytest.raises(SystemExit) as exc_info:
        parse_cli_arguments(argv)
    assert exc_info.value.code == 0
