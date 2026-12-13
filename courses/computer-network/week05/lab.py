def remainder(bits, polynomial):
    while bits.bit_length() >= polynomial.bit_length():
        bits ^= polynomial << (bits.bit_length() - polynomial.bit_length())
    return bits

generator = 0b1011
data = 0b1101
shifted = data << 3
frame = shifted ^ remainder(shifted, generator)
assert remainder(frame, generator) == 0
assert all(remainder(frame ^ (1 << index), generator) for index in range(7))
print(f"PASS 원본 프레임 {frame:07b}와 단일 비트 오류 7개")
