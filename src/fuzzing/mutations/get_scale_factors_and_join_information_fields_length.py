def get_scale_factors_and_join_information_fields_length(config_byte: int) -> int:
    subbands     = 8 if (config_byte & 0x01) else 4
    channel_mode = (config_byte >> 2) & 0x03
    channels     = 1 if channel_mode == 0 else 2
    sf_bits      = channels * subbands * 4
    join_bits    = subbands if channel_mode == 3 else 0

    return (sf_bits + join_bits) // 8
