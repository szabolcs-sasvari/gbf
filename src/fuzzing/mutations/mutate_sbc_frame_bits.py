from random import getrandbits


def mutate_sbc_frame_bits(data: bytes, start_bit: int, end_bit: int, new_value: int = None) -> bytes:
    total_bits = len(data) * 8
    if start_bit < 0 or end_bit >= total_bits or start_bit > end_bit:
        raise ValueError("Invalid bit range!")
    
    num_bits = end_bit - start_bit + 1
    if new_value is None:
        new_value = getrandbits(num_bits)
    else:
        new_value &= (1 << num_bits) - 1

    data_int    = int.from_bytes(data, byteorder='big')
    shift       = total_bits - 1 - end_bit
    full_mask   = (1 << total_bits) - 1
    target_mask = ((1 << num_bits) - 1) << shift
    clear_mask  = full_mask ^ target_mask
    mutated_int = (data_int & clear_mask) | (new_value << shift)
    
    return mutated_int.to_bytes(len(data), byteorder='big')
