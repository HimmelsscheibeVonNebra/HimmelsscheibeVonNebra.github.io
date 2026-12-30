# 14주차 · 주소 변환: 페이지 표, TLB(LRU), 페이지 폴트, 주소 공간 번호
TABLE = {1: 5, 2: 3}                     # 페이지 → 프레임 (페이지 크기 256B)
ADDRESSES = [0x123, 0x1FF, 0x200, 0x2FE, 0x300]
PAGES, TLB_SIZE = [1, 2, 1, 3, 2, 1], 2  # TLB 추적에 쓸 페이지 순서와 TLB 항목 수
TLB_NS, MEMORY_NS, LEVELS = 1, 50, 2     # TLB 조회, 메모리 접근, 페이지 표의 단계 수
SPACES = {"A": {1: 5}, "B": {1: 9}}      # 프로세스마다 다른 페이지 표
USE_ASID = True                          # TLB 항목에 주소 공간 번호를 붙이는가


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def translate(address, table):
    page, offset = divmod(address, 256)
    return table[page] * 256 + offset if page in table else None


def access(address, space, table, tlb, size):        # tlb: 오래된 것부터 놓인 사전. (물리 주소, 결과) 를 돌려준다
    page, offset = address >> 8, address & 0xff
    key = (space, page) if USE_ASID else page
    if key in tlb:
        frame, result = tlb.pop(key), "TLB 적중"
    elif page in table:
        frame, result = table[page], "TLB 미스, 표에서 찾음"
        if len(tlb) == size:
            tlb.pop(next(iter(tlb)))                 # 가장 오래 쓰지 않은 항목을 내보낸다
    else:
        return None, "페이지 폴트"
    tlb[key] = frame                                 # 맨 뒤가 가장 최근에 쓴 항목이다
    return frame << 8 | offset, result


def average(hit_rate):                               # 데이터 캐시가 없는 모형의 평균 접근 시간
    return hit_rate * (TLB_NS + MEMORY_NS) + (1 - hit_rate) * (TLB_NS + (LEVELS + 1) * MEMORY_NS)


check(translate(0x123, {1: 5}), 0x523)               # 판서 예제
check(translate(0x223, {1: 5}), None)
print("가상 주소   페이지  오프셋   물리 주소")
for address in ADDRESSES:
    physical = translate(address, TABLE)
    print(f"{address:#7x} {address >> 8:8d}    {address & 0xff:#04x}    {'페이지 폴트' if physical is None else hex(physical)}")
    assert physical == access(address, "A", TABLE, {}, TLB_SIZE)[0]
print(f"항목 {TLB_SIZE}개인 빈 TLB 로 페이지 {PAGES} 접근")
tlb, full, reads, hits = {}, {page: page + 10 for page in PAGES}, 0, 0
for now, page in enumerate(PAGES):
    physical, result = access(page << 8, "A", full, tlb, TLB_SIZE)
    hits, reads = hits + (result == "TLB 적중"), reads + (result != "TLB 적중")
    print(f"  페이지 {page}: {result:14s}  TLB {[key[1] if USE_ASID else key for key in tlb]}")
    recent = list(dict.fromkeys(reversed(PAGES[:now])))[:TLB_SIZE]    # 검산: 최근에 쓴 서로 다른 페이지
    assert (result == "TLB 적중") == (page in recent) and physical == translate(page << 8, full)
print(f"  적중 {hits}회, 메모리 접근 = 표 {reads}번 + 데이터 {len(PAGES)}번 = {reads + len(PAGES)}번")
print("TLB 적중률   평균 접근 시간(ns)")
for percent in (0, 50, 90, 98, 100):
    print(f"{percent:7d}% {average(percent / 100):14.1f}")
print("프로세스를 A → B → A 로 바꾸며 0x123 을 읽는다")
tlb = {}
for space in "ABA":
    physical, result = access(0x123, space, SPACES[space], tlb, TLB_SIZE)
    print(f"  {space}: {physical:#x}  {result}")
    assert physical == translate(0x123, SPACES[space]), f"{space} 가 다른 프로세스의 프레임을 읽었다"
print(f"PASS 0x123 은 A 에서 0x523, B 에서 0x923 이고, 페이지 순서의 TLB 적중은 {hits}회다")
