# 3주차: 링커가 섹션을 플래시와 RAM 에 배치하고, 스타트업 코드가 .data 를 복사하고 .bss 를 0 으로 채운다
FLASH_ORG, FLASH_LEN = 0x00000000, 64 * 1024
RAM_ORG, RAM_LEN = 0x20000000, 8 * 1024
# (섹션, 크기 바이트, 실행 주소가 놓이는 곳, 플래시에 실리는가)
SECTIONS = [(".isr_vector", 192, "FLASH", True), (".text", 9001, "FLASH", True), (".rodata", 1200, "FLASH", True),
            (".data", 300, "RAM", True), (".bss", 1500, "RAM", False)]
STACK_RESERVE = 1024


def align4(x):
    return (x + 3) & ~3


def link(sections):
    """섹션마다 (VMA, LMA, 크기)를 정한다.  LMA 가 None 이면 플래시에 실리지 않는다."""
    flash, ram, layout = FLASH_ORG, RAM_ORG, {}
    for name, size, where, loaded in sections:
        flash, ram = align4(flash), align4(ram)
        lma = flash if loaded else None
        vma = flash if where == "FLASH" else ram
        layout[name] = (vma, lma, size)
        if loaded:
            flash += size
        if where == "RAM":
            ram += size
    return layout, flash - FLASH_ORG, ram - RAM_ORG


def startup(layout, flash_image):
    """Reset_Handler 가 하는 일: .data 복사, .bss 0 채우기.  RAM 은 전원 직후 쓰레기 값(0xAA)이라고 둔다."""
    ram = [0xAA] * RAM_LEN
    vma, lma, size = layout[".data"]
    for i in range(size):
        ram[vma - RAM_ORG + i] = flash_image[lma + i]
    vma, _, size = layout[".bss"]
    for i in range(size):
        ram[vma - RAM_ORG + i] = 0
    return ram


layout, flash_used, ram_used = link(SECTIONS)
print("섹션          VMA          LMA          크기")
for name, (vma, lma, size) in layout.items():
    lma_text = f"0x{lma:08X}" if lma is not None else "(없음)    "
    print(f"{name:<12}  0x{vma:08X}   {lma_text}   {size:>5}")
free = RAM_LEN - ram_used - STACK_RESERVE
print(f"플래시 사용 {flash_used} / {FLASH_LEN} 바이트 ({flash_used / FLASH_LEN:.1%})")
print(f"RAM 사용 {ram_used} 바이트(.data + .bss), 스택 {STACK_RESERVE} 을 빼면 {free} 바이트가 남는다")

image = [0xFF] * FLASH_LEN                       # 지운 플래시는 0xFF
data_vma, data_lma, data_size = layout[".data"]
image[data_lma:data_lma + 4] = [7, 0, 0, 0]      # int counter = 7;  의 초깃값은 플래시에 있다
before = [0xAA] * 4
ram = startup(layout, image)
bss_vma = layout[".bss"][0]
print("counter(.data) 스타트업 전:", before, "→ 후:", ram[data_vma - RAM_ORG:data_vma - RAM_ORG + 4])
print("total(.bss)    스타트업 후:", ram[bss_vma - RAM_ORG:bss_vma - RAM_ORG + 4])

assert layout[".text"][0] == 0xC0 and layout[".rodata"][0] == 0x23EC
assert layout[".data"][:2] == (0x20000000, 0x289C) and layout[".bss"] == (0x2000012C, None, 1500)
assert (flash_used, ram_used, free) == (10696, 1800, 5368)
assert ram[0:4] == [7, 0, 0, 0] and ram[300:304] == [0, 0, 0, 0] and ram[1800] == 0xAA
print("PASS 플래시 10696 바이트, RAM 1800 바이트.  .data 는 LMA 0x289C 에서 VMA 0x20000000 으로 복사된다")
