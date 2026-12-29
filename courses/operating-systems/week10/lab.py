# 10주차 실습: 베이스·한계, 세그먼테이션, 한 단계 페이징의 주소 변환
BASE, LIMIT = 0x4000, 0x1000                          # 베이스·한계 레지스터
SEGMENTS = {0: ("코드", 0x8000, 0x0800, False),       # 번호: (이름, 베이스, 크기, 아래로 자람)
            1: ("힙", 0x8800, 0x0C00, False),
            3: ("스택", 0x7000, 0x0800, True)}
SEG_SHIFT, SEG_SIZE = 12, 0x1000                      # 14비트 가상 주소: 세그먼트 2비트 + 오프셋 12비트
PAGE_SHIFT = 12                                       # 16비트 가상 주소: VPN 4비트 + 오프셋 12비트
PAGE_TABLE = {0: 3, 1: 7, 2: 5, 15: 2}                # VPN → PFN (없는 항목은 유효 비트 0)


def base_limit(va):
    if va >= LIMIT:
        return "한계 초과"
    return BASE + va


def segmentation(va):
    seg, offset = va >> SEG_SHIFT, va & (SEG_SIZE - 1)
    if seg not in SEGMENTS:
        return "세그먼트 없음"
    _, base, size, down = SEGMENTS[seg]
    if down:                                          # 스택: 베이스에서 음의 방향으로
        back = SEG_SIZE - offset
        return base - back if back <= size else "세그먼테이션 폴트"
    return base + offset if offset < size else "세그먼테이션 폴트"


def paging(va):
    vpn, offset = va >> PAGE_SHIFT, va & ((1 << PAGE_SHIFT) - 1)
    if vpn not in PAGE_TABLE:
        return "페이지 폴트"
    return (PAGE_TABLE[vpn] << PAGE_SHIFT) | offset


def show(value):
    return f"{value:#06x}" if isinstance(value, int) else value


CASES = [("베이스·한계", base_limit, [0x0123, 0x0FFF, 0x1000]),
         ("세그먼테이션", segmentation, [0x0064, 0x1068, 0x1C00, 0x3C00, 0x3400, 0x2010]),
         ("페이징", paging, [0x1234, 0xF008, 0x3000])]
answers = {}
for name, translate, addresses in CASES:
    for va in addresses:
        answers[name, va] = translate(va)
        print(f"{name:7} 가상 {va:#06x} → 물리 {show(answers[name, va])}")

assert answers["베이스·한계", 0x0123] == 0x4123 and answers["베이스·한계", 0x1000] == "한계 초과"
assert answers["세그먼테이션", 0x1068] == 0x8868 and answers["세그먼테이션", 0x3C00] == 0x6C00
assert answers["세그먼테이션", 0x1C00] == answers["세그먼테이션", 0x3400] == "세그먼테이션 폴트"
assert answers["페이징", 0x1234] == 0x7234 and answers["페이징", 0xF008] == 0x2008
assert answers["페이징", 0x3000] == "페이지 폴트"
print("PASS 세 방식의 변환 12건: 0x1068→0x8868, 0x3c00→0x6c00, 0x1234→0x7234")
