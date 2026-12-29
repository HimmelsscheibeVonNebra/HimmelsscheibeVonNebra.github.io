# 9주차 · 이진 탐색, 트리의 높이, B+ 트리의 내부 노드와 리프 노드
from bisect import bisect_right

SORTED = [10, 20, 30, 40, 50]
N_ENTRIES = 1_000_000               # 높이 계산에 쓰는 항목 수
LEAF_CAP, FANOUT = 4, 3             # 작은 트리: 리프당 항목 4개, 내부 노드당 자식 3개
KEYS = list(range(5, 125, 5))       # 정렬된 키 24개 (5, 10, ..., 120)


def binary_search(items, target):   # 비교한 중간 값의 목록을 돌려준다
    lo, hi, probes = 0, len(items) - 1, []
    while lo <= hi:
        mid = (lo + hi) // 2
        probes.append(items[mid])
        if items[mid] == target:
            break
        lo, hi = (mid + 1, hi) if items[mid] < target else (lo, mid - 1)
    return probes


print("이진 탐색 40:", binary_search(SORTED, 40), " / 45:", binary_search(SORTED, 45))
assert binary_search(SORTED, 40) == [30, 40]


def levels(n, leaf_cap, fanout):    # n개 항목을 담는 데 필요한 최소 수준 수 (리프 포함)
    count, capacity = 1, leaf_cap
    while capacity < n:
        capacity *= fanout
        count += 1
    return count


print("자식 수(분기)  필요한 수준 수 (항목 100만 개, 리프당 항목 수 = 분기 수)")
for f in (2, 10, 100, 200):
    print(f"{f:10d} {levels(N_ENTRIES, f, f):10d}")
assert levels(N_ENTRIES, 2, 2) == 20 and levels(N_ENTRIES, 100, 100) == 3

# 내부 노드: 분기 키 [20, 40] 은 자식 셋의 범위를 나눈다 (키 >= 분기 키이면 오른쪽)
for key in (5, 20, 35, 40):
    print(f"  분기 키 [20, 40] 에서 키 {key:2d} -> 자식 {bisect_right([20, 40], key)}번")
assert bisect_right([20, 40], 35) == 1

# 정렬된 키로 아래에서 위로 트리를 쌓는다. 노드 = (분기 키 목록, 자식 목록), 리프 = 키 목록
level = [KEYS[i:i + LEAF_CAP] for i in range(0, len(KEYS), LEAF_CAP)]
low = [leaf[0] for leaf in level]   # 각 노드 아래에 있는 가장 작은 키
height = 1
print(f"수준 {height} (리프) : {level}")
while len(level) > 1:
    groups = range(0, len(level), FANOUT)
    level = [(low[i + 1:i + FANOUT], level[i:i + FANOUT]) for i in groups]
    low = [low[i] for i in groups]
    height += 1
    print(f"수준 {height} 분기 키: {[keys for keys, _ in level]}")
root = level[0]


def search(node, key, depth=1):     # (찾았는가, 리프의 깊이)
    if isinstance(node, list):
        return key in node, depth
    keys, children = node
    return search(children[bisect_right(keys, key)], key, depth + 1)


assert all(search(root, k) == (True, height) for k in KEYS)       # 모든 리프가 같은 깊이
assert search(root, 62) == (False, height) and height == 3
print(f"키 24개 모두 깊이 {height} 인 리프에서 찾음, 62는 없음")
print("PASS 이진 탐색 추적, 분기 수와 높이, 균형 잡힌 B+ 트리 쌓기")
