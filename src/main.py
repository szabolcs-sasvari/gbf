from asyncio import run
from bumble import logging
from bumble.transport import open_transport
import pathlib
from network.run_avdtp_fuzzing_session import run_avdtp_fuzzing_session
from pipeline.create_sbc_frame_chunker import create_sbc_frame_chunker
from pipeline.select_fuzzed_sbc_frame_generator import select_fuzzed_sbc_frame_generator
from setup.parse_cli_arguments import parse_cli_arguments
from setup.setup_bumble_device import setup_bumble_device
from sys import argv


async def run_gbf(argv: list[str]) -> None:
    cli_arguments = parse_cli_arguments(argv)

    async with await open_transport(cli_arguments["source_bluetooth_device_id"]) as hci_transport:

        bumble_device = await setup_bumble_device(hci_transport, cli_arguments["bumble_device_config"])

        fuzzed_sbc_frame_generator_function = select_fuzzed_sbc_frame_generator(pathlib.Path(cli_arguments["input_data_path"]))

        sbc_frame_chunker = create_sbc_frame_chunker(fuzzed_sbc_frame_generator_function)

        if cli_arguments["sink_bluetooth_device_address"]:
            await run_avdtp_fuzzing_session(bumble_device, cli_arguments["sink_bluetooth_device_address"], sbc_frame_chunker)
        else:
            return

if __name__=="__main__":
    logging.setup_basic_logging('DEBUG')
    run(run_gbf(argv))
