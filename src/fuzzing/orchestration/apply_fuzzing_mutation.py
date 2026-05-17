from fuzzing.mutations.get_scale_factors_and_join_information_fields_length import get_scale_factors_and_join_information_fields_length
from fuzzing.orchestration.create_mutation_config import create_mutation_config
from fuzzing.orchestration.create_mutation_registry import create_mutation_registry
from random import random


def apply_fuzzing_mutation(mutable_sbc_frame: bytearray) -> list[dict]:
    sbc_frame_fuzzing_mutations_log = []

    if len(mutable_sbc_frame) >= 4:
        sbc_frame_fields = {
            "syncword": mutable_sbc_frame[0],
            "sampling_frequency": (mutable_sbc_frame[1] >> 6) & 3,
            "blocks": (mutable_sbc_frame[1] >> 4) & 3,
            "channel_mode": (mutable_sbc_frame[1] >> 2) & 3,
            "allocation_method": (mutable_sbc_frame[1] >> 1) & 1,
            "subbands": mutable_sbc_frame[1] & 1,
            "bitpool": mutable_sbc_frame[2],
            "valid_crc": mutable_sbc_frame[3],
            "corrupt_crc": mutable_sbc_frame[3],
            "join_information": mutable_sbc_frame[4] if ((mutable_sbc_frame[1] >> 2) & 3) == 3 and len(mutable_sbc_frame) > 4 else "-",
            "scale_factors": "-",
            "audio_samples": "-"
        }

    for probability, mutation in zip(create_mutation_config().values(), create_mutation_registry()):
        field = mutation.__name__.replace("mutate_sbc_frame_", "").replace("_field", "")

        sbc_frame_fuzzing_mutations_log.append({
            "target_field": field,
            "original_value": sbc_frame_fields.get(field, "-"),
            "mutated_value": "-"
        })

        if random() <= probability:
            original_sbc_frame_copy = bytearray(mutable_sbc_frame)

            try:
                if mutation.__name__ in ("mutate_sbc_frame_valid_crc_field", "mutate_sbc_frame_corrupt_crc_field"):
                    scale_factors_and_join_information_length = get_scale_factors_and_join_information_fields_length(mutable_sbc_frame[1])
                    mutation_frame = mutation(mutable_sbc_frame, scale_factors_and_join_information_length)
                else:
                    mutation_frame = mutation(mutable_sbc_frame)
            except Exception:
                mutation_frame = None

            if mutation_frame is not None:
                mutable_sbc_frame[:] = mutation_frame

            if original_sbc_frame_copy != mutable_sbc_frame:
                mutation_value = "-"
                if field == "syncword":
                    mutation_value = mutable_sbc_frame[0]
                elif field == "sampling_frequency":
                    mutation_value = (mutable_sbc_frame[1] >> 6) & 3
                elif field == "blocks":
                    mutation_value = (mutable_sbc_frame[1] >> 4) & 3
                elif field == "channel_mode":
                    mutation_value = (mutable_sbc_frame[1] >> 2) & 3
                elif field == "allocation_method":
                    mutation_value = (mutable_sbc_frame[1] >> 1) & 1
                elif field == "subbands":
                    mutation_value = mutable_sbc_frame[1] & 1
                elif field == "bitpool":
                    mutation_value = mutable_sbc_frame[2]
                elif "crc" in field:
                    mutation_value = mutable_sbc_frame[3]
                elif field == "join_information":
                    mutation_value = mutable_sbc_frame[4] if ((mutable_sbc_frame[1] >> 2) & 3) == 3 and len(mutable_sbc_frame) > 4 else "-"   
                sbc_frame_fuzzing_mutations_log[-1]["mutated_value"] = mutation_value

    return sbc_frame_fuzzing_mutations_log
