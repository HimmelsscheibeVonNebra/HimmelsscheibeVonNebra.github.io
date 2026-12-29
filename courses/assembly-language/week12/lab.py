# 12주차: Elf32_Ehdr 52바이트를 읽고, 목적 파일의 재배치 R_386_32 와 R_386_PC32 를 적용한다 (단순화한 모형)
import struct

EHDR = "<16sHHIIIIIHHHHHH"                # e_ident, e_type, e_machine, e_version, e_entry, e_phoff, e_shoff,
#                                           e_flags, e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx
ident = bytes([0x7F, 0x45, 0x4C, 0x46, 1, 1, 1]) + bytes(9)    # \x7fELF, 32비트, 리틀 엔디언, 버전 1
header = struct.pack(EHDR, ident, 2, 3, 1, 0x8049000, 52, 0, 0, 52, 32, 2, 40, 0, 0)

print("1) ELF 헤더")
print("   앞 16바이트:", header[:16].hex(" "))
f = struct.unpack(EHDR, header)
kind = {1: "REL(목적 파일)", 2: "EXEC(실행 파일)", 3: "DYN(공유 객체·PIE)"}[f[1]]
print(f"   크기 {len(header)}  e_type={f[1]} {kind}  e_machine={f[2]}  e_entry={f[4]:#x}  e_phoff={f[5]}  e_phnum={f[10]}")
assert struct.calcsize(EHDR) == len(header) == 52 and header[:4] == b"\x7fELF"
assert (f[1], f[2], f[4]) == (2, 3, 0x8049000) and header[24:28].hex(" ") == "00 90 04 08"

# main.o 의 .text (nasm 이 낸 모양): 주소 칸은 비어 있고 재배치 항목이 따로 있다
#   0: a1 00 00 00 00     mov eax, [counter]     R_386_32   counter   (오프셋 1)
#   5: e8 fc ff ff ff     call bump              R_386_PC32 bump      (오프셋 6)
#   a: c3                 ret
text = bytearray.fromhex("a100000000 e8fcffffff c3")
RELOCS = [(1, "R_386_32", "counter"), (6, "R_386_PC32", "bump")]
TEXT_ADDR = 0x8049000                     # 링커가 이 .text 를 놓은 주소
SYMBOLS = {"counter": 0x804A010, "bump": 0x8049040}


def relocate(text, base, relocs, symbols):
    out = bytearray(text)
    for offset, kind, name in relocs:
        addend = struct.unpack_from("<i", out, offset)[0]      # A: 그 자리에 이미 들어 있는 값
        s, p = symbols[name], base + offset                    # S: 심볼의 주소, P: 고칠 자리의 주소
        value = s + addend if kind == "R_386_32" else s + addend - p
        struct.pack_into("<I", out, offset, value & 0xFFFFFFFF)
        print(f"   {kind:<11} {name:<8} S={s:#x} A={addend:<3} P={p:#x} -> {value & 0xFFFFFFFF:#010x}")
    return out


print("2) 재배치 적용")
linked = relocate(text, TEXT_ADDR, RELOCS, SYMBOLS)
print("   앞:", text.hex(" "))
print("   뒤:", linked.hex(" "))
assert linked.hex(" ") == "a1 10 a0 04 08 e8 36 00 00 00 c3"
rel = struct.unpack_from("<i", linked, 6)[0]
assert TEXT_ADDR + 10 + rel == SYMBOLS["bump"]         # call 의 도착지 = 다음 명령의 주소 + rel32

print("3) 같은 코드를 다른 주소(0x56555000)에 놓으면: 심볼도 같은 만큼 옮겨 간다")
delta = 0x56555000 - TEXT_ADDR
moved = relocate(text, TEXT_ADDR + delta, RELOCS, {k: v + delta for k, v in SYMBOLS.items()})
changed = [i for i in range(len(text)) if moved[i] != linked[i]]
print(f"   달라진 바이트의 위치 {changed}: 절대 주소 칸만 달라지고(쪽 단위로 옮겨 맨 아래 바이트는 같다) call 의 거리는 그대로다")
assert changed == [2, 3, 4] and moved[6:10] == linked[6:10]
print("PASS ELF 헤더 52바이트의 필드, R_386_32 = S+A, R_386_PC32 = S+A-P, 주소를 옮겼을 때의 차이를 확인했다")
