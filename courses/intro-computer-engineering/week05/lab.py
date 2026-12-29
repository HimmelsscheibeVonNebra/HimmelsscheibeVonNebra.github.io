# 5주차 실습: 호출 스택 추적과 직접 사상 캐시 모형 (시간 측정이 아니라 적중 횟수를 센다)
N = 3                                   # 재귀 합계의 입력
ROWS, COLS, ELEM = 8, 8, 4              # 8×8 배열, 원소 4바이트
BLOCK, LINES = 16, 4                    # 캐시 블록 16바이트, 줄 4개
HIT_COST, MISS_EXTRA = 1, 50            # 평균 접근 비용 모형의 단위

def sum_to(n):
    """재귀 sum_to(n) = n + sum_to(n-1) 을 명시적 스택으로 흉내 낸다."""
    stack, max_depth = [], 0
    while True:                         # 호출: 프레임을 쌓는다
        stack.append({"n": n})
        max_depth = max(max_depth, len(stack))
        print(f"  호출 sum_to({n})  스택 = {[f['n'] for f in stack]}")
        if n == 0:
            break
        n -= 1
    result = 0
    while stack:                        # 복귀: 프레임을 꺼내며 값을 돌려준다
        frame = stack.pop()
        result += frame["n"]
        print(f"  복귀 sum_to({frame['n']}) → {result}  스택 = {[f['n'] for f in stack]}")
    return result, max_depth

def simulate(addresses, block=BLOCK, lines=LINES):
    """직접 사상 캐시. 접근마다 적중(True)/실패(False)를 돌려준다."""
    cache, hits = [None] * lines, []
    for address in addresses:
        number = address // block       # 메모리 블록 번호
        slot = number % lines           # 캐시 위치
        hits.append(cache[slot] == number)
        cache[slot] = number
    return hits

def average_cost(hits):
    misses = hits.count(False)
    return (len(hits) * HIT_COST + misses * MISS_EXTRA) / len(hits)

print("[1] 호출 스택")
total, depth = sum_to(N)
assert total == N * (N + 1) // 2 and depth == N + 1

print("[2] 줄 2개 캐시에서 주소 0, 4, 32, 0")
small = simulate([0, 4, 32, 0], block=16, lines=2)
for address, hit in zip([0, 4, 32, 0], small):
    print(f"  주소 {address:>2} → 블록 {address // 16}, 위치 {address // 16 % 2}: {'적중' if hit else '실패'}")
assert small == [False, True, False, False]

print(f"[3] {ROWS}×{COLS} 배열 순회 (행 우선 배치, 원소 {ELEM}바이트)")
address = lambda r, c: (r * COLS + c) * ELEM
row_order = [address(r, c) for r in range(ROWS) for c in range(COLS)]
col_order = [address(r, c) for c in range(COLS) for r in range(ROWS)]
print("  순서      접근  적중  실패  평균 비용")
for name, order in (("행 먼저", row_order), ("열 먼저", col_order)):
    hits = simulate(order)
    print(f"  {name}   {len(hits):>4}  {hits.count(True):>4}  {hits.count(False):>4}  {average_cost(hits):>6.2f}")

assert sorted(row_order) == sorted(col_order)            # 같은 원소, 순서만 다르다
assert simulate(row_order).count(True) >= simulate(col_order).count(True)
assert abs(average_cost([True] * 95 + [False] * 5) - (HIT_COST + 0.05 * MISS_EXTRA)) < 1e-12
print("PASS 스택 깊이, 캐시 충돌 4회 추적, 순회 순서별 적중 횟수 비교 완료")
