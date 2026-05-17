from argparse import ArgumentParser


def parse_cli_arguments(argv: list[str]) -> dict[str, str]:
    argument_parser = ArgumentParser()

    for argument in ["bumble_device_config", "source_bluetooth_device_id", "sink_bluetooth_device_address", "input_data_path"]:
        argument_parser.add_argument(argument)

    return vars(argument_parser.parse_args(argv[1:]))
