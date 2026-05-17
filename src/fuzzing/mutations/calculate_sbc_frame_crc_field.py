def calculate_sbc_frame_crc_field(data_to_crc: bytes) -> int:
    crc_initial_value = 0x0F
    crc_msb_mask      = 0x80
    crc_polynomial    = 0x1D
    crc_byte_mask     = 0xFF
    crc_value         = crc_initial_value

    for byte in data_to_crc:
        crc_value ^= byte

        for _ in range(8):
            
            if crc_value & crc_msb_mask:
                crc_value = ((crc_value << 1) ^ crc_polynomial) & crc_byte_mask
            else:
                crc_value = (crc_value << 1) & crc_byte_mask

    return crc_value
