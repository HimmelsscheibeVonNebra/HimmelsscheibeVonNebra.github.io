# 3주차 · addi 인코딩, 32비트 상수 만들기, 중첩 호출의 복귀 주소
ADDIS = [(10, 10, -1), (2, 2, -16), (12, 11, 12)]    # (rd, rs1, 즉시값)
CONSTANT = 0x12345FFF                                # lui + addi 로 만들 값
SAVE_RA = True                                       # f 가 들어올 때의 ra 를 스택에 보존하는가
MAX_STEPS = 10


def encode_addi(rd, rs1, immediate):
    if not (0 <= rd < 32 and 0 <= rs1 < 32 and -2048 <= immediate <= 2047):
        raise ValueError("레지스터 번호 또는 12비트 즉시값 범위를 벗어났습니다.")
    return ((immediate & 0xfff) << 20) | (rs1 << 15) | (rd << 7) | 0x13


def decode_addi(word):
    immediate = (word >> 20) & 0xfff
    if immediate & 0x800:
        immediate -= 0x1000
    return (word >> 7) & 31, (word >> 15) & 31, immediate


def split_constant(value):               # value = hi × 4096 + lo,  −2048 ≤ lo ≤ 2047
    hi = ((value + 0x800) >> 12) & 0xfffff
    lo = decode_addi((value & 0xfff) << 20)[2]
    return hi, lo


print("[1] imm[11:0]    rs1   f3  rd    opcode   명령어 값")
for rd, rs1, imm in ADDIS:
    word = encode_addi(rd, rs1, imm)
    bits = f"{imm % 4096:012b}", f"{rs1:05b}", "000", f"{rd:05b}", "0010011"
    print(f"    {' '.join(bits)}  0x{word:08x}  addi x{rd}, x{rs1}, {imm}")
    assert word == int("".join(bits), 2) and decode_addi(word) == (rd, rs1, imm)
assert encode_addi(10, 10, -1) == 0xfff50513
assert encode_addi(11, 0, 5) == 0x00500593
assert decode_addi(0xfff50513) == (10, 10, -1)
assert all(decode_addi(encode_addi(5, 6, i)) == (5, 6, i) for i in range(-2048, 2048))

hi, lo = split_constant(CONSTANT)
naive = (CONSTANT >> 12 << 12) + decode_addi((CONSTANT & 0xfff) << 20)[2]
print(f"[2] 상수 0x{CONSTANT:08x}: lui 0x{hi:05x}, addi {lo} → 0x{((hi << 12) + lo) % 2 ** 32:08x}")
print(f"    16진수를 그대로 자르면            → 0x{naive % 2 ** 32:08x}")
assert ((hi << 12) + lo) % 2 ** 32 == CONSTANT, "lui + addi 가 원하는 상수를 만들지 못한다"

# main 이 0x100 에서 f 를, f 가 0x200 에서 g 를 부른다. jal 은 다음 PC 를 ra 에 쓴다.
CODE = {0x100: ("jal", 0x1fc), 0x1fc: ("save",), 0x200: ("jal", 0x300), 0x204: ("restore",), 0x208: ("ret",),
        0x300: ("ret",)}
pc, ra, stack, ra_values = 0x100, 0, [], []
print("[3] PC     명령        실행 뒤 ra  스택의 사본  다음 PC")
while pc in CODE and len(ra_values) < MAX_STEPS:
    op, here = CODE[pc], pc
    pc += 4
    if op[0] == "jal":
        ra, pc = pc, op[1]
    elif op[0] == "ret":
        pc = ra
    elif op[0] == "save" and SAVE_RA:
        stack.append(ra)
    elif op[0] == "restore" and SAVE_RA:
        ra = stack.pop()
    ra_values.append(ra)
    name = " ".join([op[0]] + [f"0x{a:x}" for a in op[1:]])
    print(f"    0x{here:x}  {name:10s}  0x{ra:x}       {'0x%x' % stack[-1] if stack else '없음 ':5s}        0x{pc:x}")
assert pc == 0x104, f"main 으로 돌아가지 못했다: PC 0x{pc:x}, ra 0x{ra:x}"
assert ra_values == [0x104, 0x104, 0x204, 0x204, 0x104, 0x104]
print("PASS RV32I addi 인코딩·즉시값과 중첩 호출의 복귀 주소")
