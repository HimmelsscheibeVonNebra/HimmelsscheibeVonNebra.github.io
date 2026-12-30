# 1주차: 플래시 배치와 부트 체인 — 부트로더·커널·디바이스 트리·루트 파일시스템을 한 장치에 놓는다
KIB, MIB = 1024, 1024 * 1024
FLASH_SIZE = 32 * MIB          # 플래시 전체 크기
ERASE_BLOCK = 64 * KIB         # 파티션은 지움 블록 경계에서 시작한다
# (이름, 이미지 크기, 이 이미지를 메모리에 올리는 쪽)
IMAGES = [("spl", 48 * KIB, "ROM"), ("u-boot", 600 * KIB, "spl"), ("env", 8 * KIB, None),
          ("kernel", 5200 * KIB, "u-boot"), ("dtb", 40 * KIB, "u-boot"), ("rootfs", 20 * MIB, "kernel")]


def round_up(n, unit):
    return (n + unit - 1) // unit * unit


def layout(images, flash_size=FLASH_SIZE, block=ERASE_BLOCK):
    """앞에서부터 블록 단위로 올림해 배치한다.  마지막 파티션은 남은 공간을 모두 쓴다."""
    table, offset = [], 0
    for i, (name, size, _) in enumerate(images):
        part = flash_size - offset if i == len(images) - 1 else round_up(size, block)
        if size > part:
            raise ValueError(f"{name}: 이미지 {size // KIB}K 가 파티션 {part // KIB}K 에 들어가지 않는다")
        table.append((name, offset, part, size))
        offset += part
    return table


def boot_chain(images):
    """ROM 에서 시작해 '누가 누구를 올리는가'를 따라간다."""
    chain, loader = ["ROM"], "ROM"
    while True:
        loaded = [name for name, _, by in images if by == loader]
        if not loaded:
            return chain
        chain.append("+".join(loaded))
        loader = loaded[0]


table = layout(IMAGES)
print("파티션     시작 오프셋   파티션 크기   이미지 크기   남는 공간")
for name, offset, part, size in table:
    print(f"{name:8} {offset:#12x} {part // KIB:>10}K {size // KIB:>11}K {(part - size) // KIB:>10}K")
mtdparts = "mtdparts=flash:" + ",".join(
    ("-" if i == len(table) - 1 else f"{part // KIB}k") + f"({name})" for i, (name, _, part, _) in enumerate(table))
chain = boot_chain(IMAGES)
print("커널 인자  :", mtdparts)
print("부트 체인  :", " -> ".join(chain))

offsets = {name: offset for name, offset, _, _ in table}
sizes = {name: part for name, _, part, _ in table}
assert offsets == {"spl": 0, "u-boot": 0x10000, "env": 0xB0000, "kernel": 0xC0000, "dtb": 0x5E0000, "rootfs": 0x5F0000}
assert sizes["rootfs"] == 26688 * KIB and sizes["rootfs"] - 20 * MIB == 6208 * KIB
assert chain == ["ROM", "spl", "u-boot", "kernel+dtb", "rootfs"]
try:
    layout(IMAGES[:-1] + [("rootfs", 28 * MIB, "kernel")])
    raise AssertionError("넘치는 이미지를 막지 못했다")
except ValueError as error:
    print("거부       :", error)
print("PASS rootfs 는 0x5f0000 에서 시작해 26688K 를 쓰고, 부트 체인은 ROM -> spl -> u-boot -> kernel+dtb -> rootfs")
