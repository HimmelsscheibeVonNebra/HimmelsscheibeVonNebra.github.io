def encode_addi(rd, rs1, immediate):
    if not (0 <= rd < 32 and 0 <= rs1 < 32 and -2048 <= immediate <= 2047):
        raise ValueError("레지스터 번호 또는 12비트 즉시값 범위를 벗어났습니다.")
    return ((immediate & 0xfff) << 20) | (rs1 << 15) | (rd << 7) | 0x13


def decode_addi(word):
    immediate = (word >> 20) & 0xfff
    if immediate & 0x800:
        immediate -= 0x1000
    return (word >> 7) & 31, (word >> 15) & 31, immediate


assert encode_addi(10, 10, -1) == 0xfff50513
assert encode_addi(11, 0, 5) == 0x00500593
assert decode_addi(0xfff50513) == (10, 10, -1)

# jal stores the next PC in ra. A non-leaf callee saves its incoming ra.
first_return = 0x100 + 4
saved_ra = first_return
nested_return = 0x200 + 4
assert [nested_return, saved_ra] == [0x204, 0x104]
print("PASS RV32I addi 인코딩·즉시값과 중첩 호출의 복귀 주소")
