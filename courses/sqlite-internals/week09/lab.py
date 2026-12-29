# 9주차 실습: 플래너 비용 비교 — 전체 스캔 대 인덱스 등치 탐색
# LogEst = 10*log2(x) 를 정수로 어림한 값(src/util.c). 곱셈이 덧셈이 된다.
# 비용 식은 src/where.c 의 whereLoopAddBtree / whereLoopAddBtreeIndex 에서 핵심만 옮긴 것이다.
N_ROWS = 1048576                       # 통계가 없을 때 테이블 행 수의 기본 가정 (LogEst 200)
SZ_TAB_ROW, SZ_IDX_ROW = 66, 43        # 가정: 행 100바이트, 인덱스 항목 20바이트의 LogEst
ROWS_PER_KEY = [1, 10, 1000, 100000, N_ROWS // 2, N_ROWS]   # 같은 키 값을 가진 행의 수


def log_est(x):
    a = [0, 2, 3, 5, 6, 7, 8, 9]
    y = 40
    if x < 8:
        if x < 2:
            return 0
        while x < 8:
            y -= 10
            x <<= 1
    else:
        while x > 255:
            y += 40
            x >>= 4
        while x > 15:
            y += 10
            x >>= 1
    return a[x & 7] + y - 10


def log_est_add(a, b):
    """두 LogEst 가 나타내는 값의 합을 LogEst 로 어림한다."""
    x = [10, 10, 9, 9, 8, 8, 7, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2]
    if a < b:
        a, b = b, a
    if a > b + 49:
        return a
    if a > b + 31:
        return a + 1
    return a + x[a - b]


def log_est_to_int(x):
    n, x = x % 10, x // 10
    n -= 2 if n >= 5 else 1 if n >= 1 else 0
    return (n + 8) << (x - 3) if x >= 3 else (n + 8) >> (3 - x)


def est_log(n):
    return 0 if n <= 10 else log_est(n) - 33


def cost_full_scan(r_size):
    return r_size + 16                 # 모든 행을 읽는다. +16 은 전체 스캔에 얹는 벌점(약 3배)


def cost_index_eq(r_size, n_out, covering):
    cost_idx = n_out + 1 + (15 * SZ_IDX_ROW) // SZ_TAB_ROW       # 인덱스에서 n_out 개를 차례로 읽기
    run = log_est_add(est_log(r_size), cost_idx)                 # + 처음 한 번의 키 탐색
    if not covering:
        run = log_est_add(run, n_out + 16)                       # + 행마다 테이블로 다시 탐색
    return run


assert [log_est(v) for v in (1, 2, 10, 15, 20, 1000, 1048576)] == [0, 10, 33, 39, 43, 99, 200]
r_size = log_est(N_ROWS)
scan = cost_full_scan(r_size)
print(f"전체 스캔 비용 LogEst {scan} (약 {log_est_to_int(scan)})")
print(f"{'키당 행 수':>10} {'nOut':>5} {'인덱스':>7} {'커버링':>7}  선택")
choice = {}
for k in ROWS_PER_KEY:
    n_out = log_est(k)
    idx, cov = cost_index_eq(r_size, n_out, False), cost_index_eq(r_size, n_out, True)
    choice[k] = "인덱스" if idx < scan else "전체 스캔"
    print(f"{k:>12} {n_out:>5} {idx:>8} {cov:>8}  {choice[k]}")

assert scan == 216 and cost_index_eq(r_size, 33, False) == 61 and cost_index_eq(r_size, 33, True) == 53
assert choice[10] == choice[N_ROWS // 2] == "인덱스" and choice[N_ROWS] == "전체 스캔"
assert log_est_add(33, 33) == 43 and log_est_to_int(200) == 1048576 and log_est_to_int(33) == 10
assert all(cost_index_eq(r_size, log_est(k), True) < cost_index_eq(r_size, log_est(k), False) for k in ROWS_PER_KEY)
print(f"PASS 키당 10행이면 인덱스 {cost_index_eq(r_size, 33, False)} < 전체 스캔 {scan}, 모든 행이 같은 키이면 전체 스캔을 고른다")
