# 2주차 · 연산 횟수를 세어 예측과 맞춰 보기
N = 128                 # 배열 크기
MISSING = -1            # 배열에 없는 작은 키
DISKS = 5               # 하노이 탑 원판 수

def probe_linear(a, key):               # 순차 탐색의 비교 횟수
    count = 0
    for x in a:
        count += 1                      # 비교 바로 앞에서 센다
        if x == key:
            break
    return count

def probe_pairs(n):                     # 서로 다른 두 원소의 쌍
    count = 0
    for i in range(n):
        for j in range(i):              # j < i 이므로 같은 쌍을 두 번 세지 않는다
            count += 1
    return count

def probe_binary(a, key):               # 반복 이진 탐색, 범위는 [lo, hi)
    lo, hi, count = 0, len(a), 0
    while lo < hi:
        mid = (lo + hi) // 2
        count += 1
        if a[mid] == key:
            break
        if a[mid] < key:
            lo = mid + 1
        else:
            hi = mid
    return count

def depth_binary(a, key, lo, hi):       # 순환 이진 탐색의 호출 깊이 = T(n)
    if lo >= hi:
        return 0
    mid = (lo + hi) // 2
    if a[mid] == key:
        return 1
    if a[mid] < key:
        return 1 + depth_binary(a, key, mid + 1, hi)
    return 1 + depth_binary(a, key, lo, mid)

def hanoi(n, src, dst, tmp, moves):     # T(n) = 2T(n-1) + 1
    if n == 0:
        return
    hanoi(n - 1, src, tmp, dst, moves)
    moves.append((n, src, dst))
    hanoi(n - 1, tmp, dst, src, moves)

print("     n   순차   이진        쌍")
for n in (8, 16, 32, 64, 128, 256, 1024):
    a = list(range(n))
    row = (probe_linear(a, MISSING), probe_binary(a, MISSING), probe_pairs(n))
    assert row == (n, n.bit_length(), n * (n - 1) // 2)
    assert depth_binary(a, MISSING, 0, n) == row[1]
    print(f"{n:>6} {row[0]:>6} {row[1]:>6} {row[2]:>9}")

a = list(range(N))
found_first, linear, pairs = probe_linear(a, 0), probe_linear(a, MISSING), probe_pairs(N)
small, large = probe_binary(a, MISSING), probe_binary(a, N)      # 없는 작은 키, 없는 큰 키
assert (found_first, linear, pairs, small, large) == (1, N, N * (N - 1) // 2, N.bit_length(), (N + 1).bit_length() - 1)
moves = []
hanoi(DISKS, "A", "C", "B", moves)
print(f"하노이 원판 {DISKS}개: 이동 {len(moves)}번, 처음 세 번 {moves[:3]}")
assert len(moves) == 2 ** DISKS - 1
print(f"PASS n={N} 에서 순차 {linear}번, 이진 {small}번(큰 키는 {large}번), 쌍 {pairs}개, 하노이 {DISKS}개 {len(moves)}번")
