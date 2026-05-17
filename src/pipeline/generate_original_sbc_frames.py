from bumble.a2dp import ( 
    SBC_DUAL_CHANNEL_MODE, 
    SBC_JOINT_STEREO_CHANNEL_MODE,
    SBC_MONO_CHANNEL_MODE, 
    SBC_SAMPLING_FREQUENCIES, 
    SbcFrame,
    SbcParser
)
from collections.abc import AsyncGenerator
from pipeline.read_original_bytes_from_sbc_file import read_original_bytes_from_sbc_file


def patched_frames(self) -> AsyncGenerator[SbcFrame, None]:
    async def generate_frames() -> AsyncGenerator[SbcFrame, None]:
        while True:
            header = await self.read(4)
            if len(header) != 4:
                return

            sampling_frequency = SBC_SAMPLING_FREQUENCIES[(header[1] >> 6) & 3]
            blocks             = 4 * (1 + ((header[1] >> 4) & 3))
            channel_mode       = (header[1] >> 2) & 3
            channels           = 1 if channel_mode == SBC_MONO_CHANNEL_MODE else 2
            allocation_method  = (header[1] >> 1) & 1
            subbands           = 8 if ((header[1]) & 1) else 4
            bitpool            = header[2]
            frame_length       = 4 + (4 * subbands * channels) // 8

            if channel_mode in (SBC_MONO_CHANNEL_MODE, SBC_DUAL_CHANNEL_MODE):
                frame_length += (blocks * channels * bitpool) // 8
            else:
                frame_length += (
                    (1 if channel_mode == SBC_JOINT_STEREO_CHANNEL_MODE else 0)
                    * subbands
                    + blocks * bitpool
                ) // 8

            payload = header + await self.read(frame_length - 4)

            yield SbcFrame(
                sampling_frequency,
                blocks,
                channel_mode,
                allocation_method,
                subbands,
                bitpool,
                payload,
            )

    return generate_frames()
SbcParser.frames = property(patched_frames)


async def generate_original_sbc_frames(sbc_file: bytes) -> AsyncGenerator[bytes, None]:
    if not sbc_file:
        return

    original_bytes_from_sbc_file_reader = read_original_bytes_from_sbc_file(sbc_file, False)
    sbc_parser                          = SbcParser(original_bytes_from_sbc_file_reader)

    async for parsed_sbc_frame in sbc_parser.frames:
        yield parsed_sbc_frame.payload
