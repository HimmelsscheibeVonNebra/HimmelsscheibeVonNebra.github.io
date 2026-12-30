# 13주차 · 캐시 구성: 직접 매핑과 2-way, 미스의 세 종류, 교체 정책
from collections import deque

SLOTS = 2                                    # 비교할 두 캐시의 총 슬롯 수
BLOCKS = [0, 2, 0, 2]                        # 판서 예제의 블록 접근 순서
ADDRESS, BLOCK_BYTES, INDEX_SLOTS = 0x1A34, 16, 64   # 주소 나누기 (둘 다 2의 거듭제곱)
CASES = [("0,1,2 를 세 번", [0, 1, 2] * 3, 2), ("0,1,4,0,5,1,4", [0, 1, 4, 0, 5, 1, 4], 4),
         ("X, Y 번갈아 읽기", [b + i // 4 for i in range(8) for b in (0, 8)], 8)]
BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def hits(blocks, sets, ways, lru=True, show=False):
    ways_by_set = [deque(maxlen=ways) for _ in range(sets)]    # 가득 차면 맨 앞이 나간다
    total = 0
    for block in blocks:
        entries = ways_by_set[block % sets]
        hit = block in entries
        if hit:
            total += 1
            if lru:                          # 방금 쓴 블록을 맨 뒤로 옮긴다. FIFO 는 옮기지 않는다
                entries.remove(block)
        if lru or not hit:
            entries.append(block)
        if show:
            print(f"  블록 {block} → 세트 {block % sets}  {'적중' if hit else '미스'}  세트의 내용 {list(entries)}")
    return total


def hits_by_distance(blocks, sets, ways):    # 검산: 같은 세트에서 직전 사용 뒤에 쓴 서로 다른 블록이 ways 보다 적으면 적중
    count = 0
    for now, block in enumerate(blocks):
        before = [i for i in range(now) if blocks[i] == block]
        if before:
            count += len({b for b in blocks[before[-1] + 1:now] if b % sets == block % sets}) < ways
    return count


def classify(blocks, sets, ways):            # 처음 만남, 용량, 충돌 미스
    first = len(set(blocks))
    full = len(blocks) - hits(blocks, 1, sets * ways)         # 같은 용량의 완전 연관 LRU
    return first, full - first, len(blocks) - hits(blocks, sets, ways) - full


for name, sets, ways in (("직접 매핑", SLOTS, 1), ("2-way", SLOTS // 2, 2)):
    print(f"{name} ({sets}세트 {ways}-way)")
    print(f"  적중 {hits(BLOCKS, sets, ways, show=True)}회, 처음·용량·충돌 미스 {classify(BLOCKS, sets, ways)}")
check(hits([0, 2, 0, 2], 2, 1), 0)
check(hits([0, 2, 0, 2], 1, 2), 2)
number, offset = divmod(ADDRESS, BLOCK_BYTES)
tag, index = divmod(number, INDEX_SLOTS)
print(f"주소 {ADDRESS:#x}: 태그 {tag}, 인덱스 {index}, 오프셋 {offset}")
assert offset == ADDRESS & (BLOCK_BYTES - 1) and (tag * INDEX_SLOTS + index) * BLOCK_BYTES + offset == ADDRESS
print("슬롯   직접 매핑: 적중 (처음,용량,충돌)   2-way: 적중 (처음,용량,충돌)   접근 순서")
for name, blocks, slots in CASES:
    row = []
    for sets, ways in ((slots, 1), (slots // 2, 2)):
        row += [hits(blocks, sets, ways), classify(blocks, sets, ways)]
        assert row[-2] == hits_by_distance(blocks, sets, ways) and row[-2] + sum(row[-1]) == len(blocks)
    print(f"{slots:3d} {row[0]:12d}   {row[1]!s:16s} {row[2]:14d}   {row[3]!s:16s}  {name}")
print("완전 연관 슬롯   LRU 미스   FIFO 미스")
lru, fifo = ([len(BELADY) - hits(BELADY, 1, k, lru=policy) for k in range(1, 6)] for policy in (True, False))
for k in range(5):
    print(f"{k + 1:8d} {lru[k]:12d} {fifo[k]:10d}")
assert lru == [len(BELADY) - hits_by_distance(BELADY, 1, k) for k in range(1, 6)], "LRU 의 교체 순서가 틀렸다"
assert all(a >= b for a, b in zip(lru, lru[1:])), "LRU 는 슬롯을 늘려 미스가 늘 수 없다"
grows = [k + 2 for k in range(4) if fifo[k + 1] > fifo[k]]
print(f"PASS LRU 는 슬롯을 늘려도 미스가 늘지 않는다. FIFO 에서 미스가 늘어난 슬롯 수: {grows or '없음'}")
