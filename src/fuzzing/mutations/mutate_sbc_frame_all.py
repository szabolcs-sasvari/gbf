from fuzzing.mutations.calculate_sbc_frame_crc_field import calculate_sbc_frame_crc_field
from fuzzing.mutations.mutate_sbc_frame_bits import mutate_sbc_frame_bits
from random import choice


def mutate_sbc_frame_syncword_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=0, end_bit=7, new_value=new_value)


def mutate_sbc_frame_sampling_frequency_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=8, end_bit=9, new_value=new_value)


def mutate_sbc_frame_blocks_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=10, end_bit=11, new_value=new_value)


def mutate_sbc_frame_channel_mode_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=12, end_bit=13, new_value=new_value)


def mutate_sbc_frame_allocation_method_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=14, end_bit=14, new_value=new_value)


def mutate_sbc_frame_subbands_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=15, end_bit=15, new_value=new_value)


def mutate_sbc_frame_bitpool_field(data: bytes, new_value: int = None) -> bytes:
    return mutate_sbc_frame_bits(data, start_bit=16, end_bit=23, new_value=new_value)


def mutate_sbc_frame_valid_crc_field(data: bytearray, scale_factors_and_join_information_fields_length: int) -> bytearray:
    if len(data) < 4 + scale_factors_and_join_information_fields_length:
        raise ValueError("Data too short!")
    
    mutated_frame      = bytearray(data)
    header_data        = mutated_frame[1:3]
    scale_factors_data = mutated_frame[4 : 4 + scale_factors_and_join_information_fields_length]
    data_to_crc        = header_data + scale_factors_data
    mutated_frame[3]   = calculate_sbc_frame_crc_field(data_to_crc)

    return mutated_frame


def mutate_sbc_frame_corrupt_crc_field(data: bytearray, scale_factors_and_join_information_fields_length: int) -> bytearray:
    if len(data) < 4 + scale_factors_and_join_information_fields_length:
        raise ValueError("Data too short!")
    
    mutated_frame      = bytearray(data)
    header_data        = mutated_frame[1:3]
    scale_factors_data = mutated_frame[4 : 4 + scale_factors_and_join_information_fields_length]
    data_to_crc        = header_data + scale_factors_data
    correct_crc        = calculate_sbc_frame_crc_field(data_to_crc)
    corrupt_crc        = choice([x for x in range(256) if x != correct_crc])
    mutated_frame[3]   = corrupt_crc

    return mutated_frame


def mutate_sbc_frame_join_information_field(data: bytes, new_value: int = None) -> bytes:
    if len(data) < 2:
        raise ValueError("Data too short!")
    
    channel_mode = (data[1] >> 2) & 0x03
    if channel_mode != 3:
        raise ValueError("Channel mode not join information!")
    
    if len(data) < 5:
        raise ValueError("Data too short!")
    
    subbands_flag = data[1] & 0x01
    num_subbands  = 8 if subbands_flag == 1 else 4
    start_bit     = 32
    end_bit       = start_bit + num_subbands - 1

    return mutate_sbc_frame_bits(data, start_bit=start_bit, end_bit=end_bit, new_value=new_value)


def mutate_sbc_frame_scale_factors_field(data: bytes, new_value: int = None) -> bytes:
    if len(data) < 2:
        raise ValueError("Data too short!")
    
    channel_mode      = (data[1] >> 2) & 0x03
    num_channels      = 1 if channel_mode == 0 else 2
    subbands_flag     = data[1] & 0x01
    num_subbands      = 8 if subbands_flag == 1 else 4
    join_info_len     = num_subbands if channel_mode == 3 else 0
    start_bit         = 32 + join_info_len
    scale_factors_len = 4 * num_channels * num_subbands
    end_bit           = start_bit + scale_factors_len - 1
    total_bits        = len(data) * 8

    if end_bit >= total_bits:
        raise ValueError("Data too short!")
    
    return mutate_sbc_frame_bits(data, start_bit=start_bit, end_bit=end_bit, new_value=new_value)


def mutate_sbc_frame_audio_samples_field(data: bytes, new_value: int = None) -> bytes:
    if len(data) < 4:
        raise ValueError("Data too short!")
    
    channel_mode      = (data[1] >> 2) & 0x03
    num_channels      = 1 if channel_mode == 0 else 2
    subbands_flag     = data[1] & 0x01
    num_subbands      = 8 if subbands_flag == 1 else 4
    join_info_len     = num_subbands if channel_mode == 3 else 0
    scale_factors_len = 4 * num_channels * num_subbands
    start_bit         = 32 + join_info_len + scale_factors_len
    total_bits        = len(data) * 8
    end_bit           = total_bits - 1

    if start_bit >= total_bits:
        raise ValueError("Invalid start bit!")
    
    return mutate_sbc_frame_bits(data, start_bit=start_bit, end_bit=end_bit, new_value=new_value)
