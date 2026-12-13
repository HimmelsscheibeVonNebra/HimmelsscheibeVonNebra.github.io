import struct

def multiply(left, right):
    total = 0
    while right:
        if right & 1:
            total += left
        left <<= 1
        right >>= 1
    return total

def fields(number):
    bits = int.from_bytes(struct.pack(">f", number), "big")
    return bits >> 31, (bits >> 23) & 255, bits & 0x7fffff

assert multiply(6, 5) == 30
assert divmod(29, 6) == (4, 5)
assert fields(-2.5) == (1, 128, 0x200000)
assert fields(.75) == (0, 126, 0x400000)
print("PASS 시프트 곱셈과 IEEE 754 단정밀도")
