# 1주차: 기계어 바이트 <-> 어셈블리. IA-32 명령 일곱 가지만 아는 작은 조립기·역어셈블러 (단순화한 모형)
REG = ["eax", "ecx", "edx", "ebx", "esp", "ebp", "esi", "edi"]   # 레지스터 번호 0~7
ORG = 0x8049000                                                   # .text 가 놓이는 주소
# asm-lab 01_intro/machine.asm 을 nasm -f bin 으로 조립한 30바이트
CODE = bytes.fromhex("b801000000 bb00000000 b978563412 50 40 83c064 b801000000 31db cd80 c3")


def encode(text):
    """'mov ecx, 0x12345678' 같은 한 줄을 기계어로 바꾼다."""
    op, _, rest = text.partition(" ")
    args = [a.strip() for a in rest.split(",")] if rest else []
    if op == "mov":                       # mov r32, imm32 : B8+r, 즉치값 4바이트(리틀 엔디언)
        return bytes([0xB8 + REG.index(args[0])]) + int(args[1], 0).to_bytes(4, "little")
    if op == "push":                      # push r32 : 50+r
        return bytes([0x50 + REG.index(args[0])])
    if op == "inc":                       # inc r32 : 40+r (32비트 모드)
        return bytes([0x40 + REG.index(args[0])])
    if op == "xor":                       # xor r32, r32 : 31, ModRM(11 src dst)
        return bytes([0x31, 0xC0 | REG.index(args[1]) << 3 | REG.index(args[0])])
    if op == "add":                       # add r32, imm8 : 83, ModRM(11 000 dst), 즉치값 1바이트
        return bytes([0x83, 0xC0 | REG.index(args[0]), int(args[1], 0) & 0xFF])
    if op == "int":                       # int imm8 : CD, 번호
        return bytes([0xCD, int(args[0], 0)])
    if op == "ret":
        return b"\xc3"
    raise ValueError("모르는 명령: " + text)


def decode(code, pos):
    """code[pos] 에서 시작하는 명령 하나의 (길이, 글)을 돌려준다."""
    b = code[pos]
    if 0xB8 <= b <= 0xBF:
        return 5, f"mov {REG[b - 0xB8]}, {hex(int.from_bytes(code[pos + 1:pos + 5], 'little'))}"
    if 0x50 <= b <= 0x57:
        return 1, f"push {REG[b - 0x50]}"
    if 0x40 <= b <= 0x47:
        return 1, f"inc {REG[b - 0x40]}"
    if b == 0x31 and code[pos + 1] >> 6 == 3:
        return 2, f"xor {REG[code[pos + 1] & 7]}, {REG[code[pos + 1] >> 3 & 7]}"
    if b == 0x83 and code[pos + 1] >> 3 == 0b11000:
        return 3, f"add {REG[code[pos + 1] & 7]}, {hex(code[pos + 2])}"
    if b == 0xCD:
        return 2, f"int {hex(code[pos + 1])}"
    if b == 0xC3:
        return 1, "ret"
    raise ValueError(f"모르는 바이트 {b:02x}")


pos, lengths, again = 0, [], b""
print("주소       기계어            명령")
while pos < len(CODE):
    n, text = decode(CODE, pos)
    print(f"{ORG + pos:08x}   {CODE[pos:pos + n].hex(' '):<16}  {text}")
    again += encode(text)                 # 되돌린 글을 다시 조립해 본다
    lengths.append(n)
    pos += n
print("명령 길이:", lengths, "합계", sum(lengths), "바이트")
assert lengths == [5, 5, 5, 1, 1, 3, 5, 2, 2, 1] and sum(lengths) == 30
assert again == CODE                      # 역어셈블 -> 조립이 원래 바이트와 같다
assert encode("mov ecx, 0x12345678").hex(" ") == "b9 78 56 34 12"

# hello.asm 의 .text: mov 다섯 번, xor 한 번, int 두 번
HELLO = ["mov eax, 4", "mov ebx, 1", "mov ecx, 0x804a000", "mov edx, 16", "int 0x80",
         "mov eax, 1", "xor ebx, ebx", "int 0x80"]
hello = b"".join(encode(line) for line in HELLO)
print("hello .text", len(hello), "바이트, 셋째 명령:", encode(HELLO[2]).hex(" "))
assert len(hello) == 31 and encode(HELLO[2]).hex(" ") == "b9 00 a0 04 08"
print("PASS 기계어 30바이트를 명령 10개로 되돌리고 다시 조립해 같은 바이트를 얻었다")
