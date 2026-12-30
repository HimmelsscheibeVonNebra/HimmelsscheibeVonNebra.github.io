# 2주차: Cortex-M 의 4 GB 주소 공간 해석, 리틀 엔디언, 리셋 직후의 SP 와 PC
# Cortex-M 이 정해 둔 영역 (시작, 끝, 이름)
REGIONS = [(0x00000000, 0x1FFFFFFF, "Code"), (0x20000000, 0x3FFFFFFF, "SRAM"),
           (0x40000000, 0x5FFFFFFF, "Peripheral"), (0x60000000, 0x9FFFFFFF, "External RAM"),
           (0xA0000000, 0xDFFFFFFF, "External Device"), (0xE0000000, 0xE00FFFFF, "Private Peripheral Bus"),
           (0xE0100000, 0xFFFFFFFF, "Vendor")]
# 교육용 MCU: 플래시 64 KB, RAM 8 KB 만 실제로 들어 있다
FLASH_BASE, FLASH_SIZE = 0x00000000, 64 * 1024
RAM_BASE, RAM_SIZE = 0x20000000, 8 * 1024
PROBES = [0x00000004, 0x0000FFFF, 0x00010000, 0x20001FFC, 0x20002000, 0x40000000, 0xE000E010]
VECTOR0, VECTOR1 = 0x20002000, 0x000000C1     # 초기 SP, 리셋 핸들러 주소(비트 0 = Thumb)


def region(addr):
    return next(name for lo, hi, name in REGIONS if lo <= addr <= hi)


def implemented(addr):
    """플래시와 RAM 에 대해서만 실제 메모리가 있는지 판정한다.  나머지 영역은 None."""
    if region(addr) == "Code":
        return FLASH_BASE <= addr < FLASH_BASE + FLASH_SIZE
    if region(addr) == "SRAM":
        return RAM_BASE <= addr < RAM_BASE + RAM_SIZE
    return None


def to_bytes_le(word):
    return [(word >> (8 * i)) & 0xFF for i in range(4)]          # 낮은 바이트가 낮은 주소에


def read_word(mem, addr):
    return sum(mem[addr + i] << (8 * i) for i in range(4))


print("주소         영역                     실제 메모리")
table = {}
for addr in PROBES:
    table[addr] = (region(addr), implemented(addr))
    note = {True: "있음", False: "없음 → 버스 폴트", None: "-"}[table[addr][1]]
    print(f"0x{addr:08X}   {table[addr][0]:<24} {note}")

flash = to_bytes_le(VECTOR0) + to_bytes_le(VECTOR1)              # 플래시 맨 앞 8바이트 = 벡터 0, 1
print("플래시 0x00~0x07 바이트:", " ".join(f"{b:02X}" for b in flash))
sp, vec = read_word(flash, 0), read_word(flash, 4)
pc, thumb = vec & ~1, vec & 1
print(f"리셋 직후  SP = 0x{sp:08X}   PC = 0x{pc:08X}   Thumb 비트 = {thumb}")
print(f"스택 여유: RAM 끝 0x{RAM_BASE + RAM_SIZE:08X} 에서 아래로 자란다 (RAM {RAM_SIZE} 바이트)")

assert table[0x00010000] == ("Code", False) and table[0x20002000] == ("SRAM", False)
assert table[0x20001FFC] == ("SRAM", True) and table[0xE000E010][0] == "Private Peripheral Bus"
assert flash == [0x00, 0x20, 0x00, 0x20, 0xC1, 0x00, 0x00, 0x00]
assert (sp, pc, thumb) == (0x20002000, 0xC0, 1) and sp == RAM_BASE + RAM_SIZE
print("PASS 주소 7개의 영역을 해석했고, 리셋 벡터에서 SP = 0x20002000, PC = 0xC0 을 읽었다")
