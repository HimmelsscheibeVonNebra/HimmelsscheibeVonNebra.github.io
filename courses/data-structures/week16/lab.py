# 16주차 · 기말 복습: 같은 키 집합을 다섯 가지로 담고 탐색 비용을 비교한다
from bisect import bisect_left, bisect_right

N = 255                             # 키는 1 ~ N
BUCKETS = 64                        # 해시 표의 크기
RANGE = (100, 110)                  # 범위 조회 구간

def cost_binary(a, key):            # 정렬된 배열: 이진 탐색의 비교 횟수
    lo, hi, count = 0, len(a), 0
    while lo < hi:
        mid = (lo + hi) // 2
        count += 1
        if a[mid] == key:
            return count
        lo, hi = (mid + 1, hi) if a[mid] < key else (lo, mid)

def bst_build(order):               # 노드 = [키, 왼쪽, 오른쪽]
    root = None
    for key in order:
        if root is None:
            root = [key, None, None]
            continue
        cur = root
        while True:
            side = 1 if key < cur[0] else 2
            if cur[side] is None:
                cur[side] = [key, None, None]
                break
            cur = cur[side]
    return root

def cost_bst(root, key):            # 루트에서 그 키까지 지나는 노드 수
    cur, count = root, 1
    while cur[0] != key:
        cur, count = cur[1 if key < cur[0] else 2], count + 1
    return count

def middle_first(lo, hi):           # 가운데 키부터 넣는 순서 -> 균형 잡힌 트리
    if lo > hi:
        return []
    mid = (lo + hi) // 2
    return [mid] + middle_first(lo, mid - 1) + middle_first(mid + 1, hi)

keys = list(range(1, N + 1))
mixed = [(k * 97) % (N + 1) for k in keys]          # 97 은 홀수이므로 1 ~ 255 를 뒤섞은 순열이 된다
skewed, balanced = bst_build(keys), bst_build(middle_first(1, N))
table = [[] for _ in range(BUCKETS)]
for k in mixed:
    table[k % BUCKETS].append(k)                    # 체이닝: 같은 칸의 키를 차례로 잇는다
costs = {
    "정렬 안 된 배열": [mixed.index(k) + 1 for k in keys],
    "정렬된 배열": [cost_binary(keys, k) for k in keys],
    "BST (정렬 순서 삽입)": [cost_bst(skewed, k) for k in keys],
    "BST (가운데부터 삽입)": [cost_bst(balanced, k) for k in keys],
    "해시 체이닝": [table[k % BUCKETS].index(k) + 1 for k in keys],
}
print(f"키 {N}개를 모두 한 번씩 찾을 때의 비교 횟수 (평균, 최악)")
for name, c in costs.items():
    print(f"  {name:<16}{sum(c) / N:>8.2f}{max(c):>6}")
avg = {name: round(sum(c) / N, 2) for name, c in costs.items()}
assert sorted(mixed) == keys and avg["정렬 안 된 배열"] == avg["BST (정렬 순서 삽입)"] == (N + 1) / 2
assert costs["정렬된 배열"] == costs["BST (가운데부터 삽입)"] and max(costs["정렬된 배열"]) == N.bit_length()
assert max(costs["해시 체이닝"]) == max(len(b) for b in table) == 4
lo, hi = RANGE
in_array = keys[bisect_left(keys, lo):bisect_right(keys, hi)]      # 정렬된 배열: 양 끝만 찾으면 된다
in_hash = sorted(k for b in table for k in b if lo <= k <= hi)      # 해시 표: 모든 칸을 다 본다
print(f"범위 {lo}~{hi}: 정렬된 배열은 이어진 {len(in_array)}개만 읽고, 해시 표는 {N}개를 모두 살핀다")
assert in_array == in_hash == list(range(lo, hi + 1))
print(f"PASS 평균 비교 {avg['정렬 안 된 배열']:.0f} / {avg['정렬된 배열']} / {avg['해시 체이닝']}, 범위 조회는 정렬된 구조가 유리")
