# 12주차 · 순회 순서가 만드는 미스 수와 평균 접근 시간(AMAT)
HIT, PENALTY, MISS_RATE = 2, 40, 0.05    # 적중 시간(ns), 미스 추가 비용(ns), 미스율
ROWS, COLS, SMALL = 2, 3, 1              # 판서 예제의 배열과 추적할 캐시의 블록 수
N, BLOCK = 8, 4                          # N×N 배열, 블록 하나에 들어가는 원소 수
CAPACITIES = (4, 7, 8)                   # 캐시가 담는 블록 수
T_SIZE, T_CAPACITY, TILE = 16, 8, 4      # 전치: 배열 크기, 캐시 블록 수, 타일 크기


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def amat(hit, miss_rate, penalty):
    return hit + miss_rate * penalty


def row_order(rows, cols):
    return [r * cols + c for r in range(rows) for c in range(cols)]


def column_order(rows, cols):
    return [r * cols + c for c in range(cols) for r in range(rows)]


def misses(indexes, block, capacity, show=False):    # 완전 연관 LRU. 맨 뒤가 가장 최근에 쓴 블록이다
    cache, count = [], 0
    for index in indexes:
        b = index // block
        hit = b in cache
        if hit:
            cache.remove(b)
        elif len(cache) == capacity:
            cache.pop(0)
        cache.append(b)
        count += not hit
        if show:
            print(f"  원소 {index} → 블록 {b}  {'적중' if hit else '미스'}  캐시 {cache}")
    return count


def misses_by_distance(indexes, block, capacity):    # 검산: 직전 사용 뒤에 쓴 서로 다른 블록 수가 용량 이상이면 미스
    blocks, last, count = [i // block for i in indexes], {}, 0
    for now, b in enumerate(blocks):
        count += b not in last or len(set(blocks[last[b] + 1:now])) >= capacity
        last[b] = now
    return count


def transpose(n, tile):                              # B[j][i] = A[i][j]. B 는 A 바로 뒤에 놓인다
    return [index for top in range(0, n, tile) for left in range(0, n, tile)
            for i in range(top, min(top + tile, n)) for j in range(left, min(left + tile, n))
            for index in (i * n + j, n * n + j * n + i)]


check(amat(HIT, MISS_RATE, PENALTY), 4)
check(column_order(2, 3), [0, 3, 1, 4, 2, 5])
for name, order in (("행", row_order(ROWS, COLS)), ("열", column_order(ROWS, COLS))):
    print(f"{ROWS}×{COLS} {name} 순회, 블록당 2원소, 캐시 {SMALL}블록")
    print(f"  미스 {misses(order, 2, SMALL, show=True)}번")
print(f"{N}×{N} 배열, 블록당 {BLOCK}원소, 접근 {N * N}번")
print("캐시 블록   행 미스   열 미스   행 AMAT   열 AMAT")
for capacity in CAPACITIES:
    row, column = (misses(f(N, N), BLOCK, capacity) for f in (row_order, column_order))
    print(f"{capacity:6d} {row:10d} {column:9d} {amat(HIT, row / N**2, PENALTY):9.1f} {amat(HIT, column / N**2, PENALTY):9.1f}")
    assert row == misses_by_distance(row_order(N, N), BLOCK, capacity)
    assert column == misses_by_distance(column_order(N, N), BLOCK, capacity)
    if N % BLOCK == 0:                               # 이론 교안의 식
        assert row == N * N // BLOCK and column == (N * N // BLOCK if capacity >= N else N * N)
plain, tiled = (misses(transpose(T_SIZE, t), BLOCK, T_CAPACITY) for t in (T_SIZE, TILE))
print(f"{T_SIZE}×{T_SIZE} 전치, 접근 {2 * T_SIZE**2}번: 단순 {plain}번 미스, {TILE}×{TILE} 타일 {tiled}번 미스")
assert sorted(transpose(T_SIZE, TILE)) == list(range(2 * T_SIZE**2)), "빠뜨리거나 두 번 접근한 원소가 있다"
assert tiled < plain, "타일로 나누어도 미스가 줄지 않았다"
print(f"PASS 같은 원소를 읽어도 순서에 따라 미스가 {plain}번에서 {tiled}번으로 달라진다")
