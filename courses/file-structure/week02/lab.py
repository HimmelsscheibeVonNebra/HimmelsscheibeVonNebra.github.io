# 2주차 · 페이지 수, I/O 횟수, LRU 버퍼 풀
from collections import OrderedDict
from math import ceil

RECORD_B = 100                     # 고정 길이 레코드 크기
N_RECORDS = 10_000
PAGE_SIZES_KIB = [4, 8, 16]
POOL_FRAMES = 3                    # 버퍼 풀의 프레임 수
REFS_LOCAL = [1, 2, 1, 2, 3, 1, 2, 3, 1, 2]      # 지역성이 높은 참조열
REFS_SPREAD = [1, 2, 3, 4, 5, 6, 1, 2, 3, 4]     # 흩어진 참조열

print("페이지(KiB) 페이지당 레코드  남는 B  필요한 페이지")
for kib in PAGE_SIZES_KIB:
    size = kib * 1024
    per_page = size // RECORD_B
    print(f"{kib:9d} {per_page:14d} {size % RECORD_B:8d} {ceil(N_RECORDS / per_page):13d}")
assert 4096 // 100 == 40 and 4096 % 100 == 96 and ceil(10_000 / 40) == 250


def run_pool(refs, frames=POOL_FRAMES, show=False):
    pool = OrderedDict()           # 왼쪽이 가장 오래전에 쓴 페이지
    hits = reads = 0
    for page in refs:
        if page in pool:
            hits += 1
            pool.move_to_end(page)
            event = "적중"
        else:
            reads += 1             # 디스크에서 페이지 하나를 읽는다
            event = "읽기"
            if len(pool) == frames:
                victim, _ = pool.popitem(last=False)
                event += f" (페이지 {victim} 내보냄)"
            pool[page] = True
        if show:
            print(f"  페이지 {page}: {event:18s} 풀 = {list(pool)}")
    return hits, reads


print()
print(f"참조열 {REFS_LOCAL}, 프레임 {POOL_FRAMES}개")
local = run_pool(REFS_LOCAL, show=True)
spread = run_pool(REFS_SPREAD)
print(f"지역성 높음: 적중 {local[0]}, 디스크 읽기 {local[1]}")
print(f"흩어짐    : 적중 {spread[0]}, 디스크 읽기 {spread[1]}")

assert run_pool([1, 2, 1, 2, 3, 1, 2, 3, 1, 2], 3) == (7, 3)
assert run_pool([1, 2, 3, 4, 5, 6, 1, 2, 3, 4], 3) == (0, 10)
assert run_pool([1, 2, 3, 4, 5, 6, 1, 2, 3, 4], 6) == (4, 6)
print("PASS 페이지 수 계산과 LRU 버퍼 풀의 적중·읽기 횟수")
