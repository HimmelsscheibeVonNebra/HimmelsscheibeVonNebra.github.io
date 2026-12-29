# 11주차 실습: 2단계 페이지 테이블 탐색과 TLB 적중률
from collections import OrderedDict

PAGE = 4096                                   # 32비트 가상 주소 = 디렉터리 10 + 테이블 10 + 오프셋 12
ENTRY = 4                                     # 페이지 테이블 항목 4바이트
TLB_ENTRIES = 4                               # 완전 연관, LRU 교체
MAPPED = {0x00400 + i: 0x100 + i for i in range(8)}     # 코드·데이터 8쪽 (VPN → PFN)
MAPPED.update({0xBFFFE: 0x200, 0xBFFFF: 0x201})         # 스택 2쪽

directory = {}                                # 디렉터리 번호 → 2단계 테이블(dict)
for vpn, pfn in MAPPED.items():
    directory.setdefault(vpn >> 10, {})[vpn & 0x3FF] = pfn


def walk(va):
    d, t, offset = va >> 22, (va >> 12) & 0x3FF, va & 0xFFF
    table = directory.get(d)
    if table is None or t not in table:
        return None                           # 페이지 폴트
    return table[t] * PAGE + offset


def run(addresses):
    tlb, hits, misses = OrderedDict(), 0, 0
    for va in addresses:
        vpn = va >> 12
        if vpn in tlb:
            hits += 1
            tlb.move_to_end(vpn)
        else:
            misses += 1                       # 미스마다 테이블을 2번 읽는다
            tlb[vpn] = walk(va) // PAGE
            if len(tlb) > TLB_ENTRIES:
                tlb.popitem(last=False)
    return hits, misses


for va in (0x00403F00, 0xBFFFF010, 0x00800000):
    pa = walk(va)
    print(f"가상 {va:#010x}: 디렉터리 {va >> 22:4}, 테이블 {(va >> 12) & 0x3FF:4}, 오프셋 {va & 0xFFF:#05x} →",
          "페이지 폴트" if pa is None else f"물리 {pa:#010x}")
flat = (1 << 20) * ENTRY
two_level = (1 + len(directory)) * PAGE
print(f"한 단계 테이블 {flat} 바이트, 2단계 테이블 {two_level} 바이트 (2단계 표 {len(directory)}개)")
sequential = [0x00403F00 + 4 * i for i in range(3000)]              # int 배열을 차례로
jumping = [0x00400000 + PAGE * (i % 5) for i in range(3000)]        # 5쪽을 돌아가며
seq, jmp = run(sequential), run(jumping)
print("순차 접근 (적중, 미스):", seq, "| 5쪽 순환 접근 (적중, 미스):", jmp)
print("순차 접근에서 미스 때문에 추가된 메모리 접근:", 2 * seq[1], "회")
assert walk(0x00403F00) == 0x00103F00 and walk(0xBFFFF010) == 0x00201010 and walk(0x00800000) is None
assert (flat, two_level) == (4194304, 12288)
assert seq == (2996, 4) and jmp == (0, 3000)
print("PASS 2단계 테이블 12288바이트, 순차 접근 미스 4회, 5쪽 순환은 3000회 모두 미스")
