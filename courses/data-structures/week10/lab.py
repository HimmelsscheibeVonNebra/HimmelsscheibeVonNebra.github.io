# 10주차 · AVL 트리의 회전과 B+ 트리의 잎 나누기·범위 조회
from bisect import bisect_right, insort
AVL_KEYS = [30, 20, 40, 10, 25, 5]
LEAF_MAX, BPT_KEYS, RANGE = 3, [10, 20, 30, 40, 50, 60], (20, 50)   # 한 잎에 키 3개까지

class Node:
    def __init__(self, key):
        self.key, self.left, self.right, self.h = key, None, None, 0

def height(t):
    return t.h if t else -1
def fix(t):                         # 저장해 둔 자식 높이로 자기 높이를 고친다
    t.h = 1 + max(height(t.left), height(t.right))
    return t

def rotate(t, a, b):                # a="left", b="right" 이면 오른쪽 회전 (왼쪽 자식이 올라온다)
    up = getattr(t, a)
    setattr(t, a, getattr(up, b))   # 가운데 부분 트리를 옮겨 단다
    setattr(up, b, fix(t))          # 내려간 노드의 높이부터 고친다
    return fix(up)

def avl_insert(t, key, log):        # 9주차 삽입 뒤에 "높이 고치기 -> 균형 인수 확인 -> 회전"
    if t is None:
        return Node(key)
    side = "left" if key < t.key else "right"
    setattr(t, side, avl_insert(getattr(t, side), key, log))
    bf = height(fix(t).left) - height(t.right)          # 균형 인수 = 왼쪽 높이 - 오른쪽 높이
    if abs(bf) < 2:
        return t
    a, b = ("left", "right") if bf > 0 else ("right", "left")
    child = getattr(t, a)
    double = height(getattr(child, b)) > height(getattr(child, a))      # 꺾여서 치우쳤는가
    if double:
        setattr(t, a, rotate(child, b, a))
    log.append(f"{key} 삽입: {t.key}의 균형 인수 {bf:+d}, {'두 번' if double else '한 번'} 회전")
    return rotate(t, a, b)

def bpt_insert(root, leaves, key):  # root = 길 안내 키 목록, leaves = 옆으로 이어진 잎들
    i = bisect_right(root, key)     # 몇 번째 잎으로 내려갈지 정한다
    insort(leaves[i], key)
    if len(leaves[i]) > LEAF_MAX:
        m = len(leaves[i]) // 2
        leaves[i:i + 1] = [leaves[i][:m], leaves[i][m:]]
        root.insert(i, leaves[i + 1][0])                # 오른쪽 잎의 첫 키를 부모로 "복사한다"
def bpt_range(root, leaves, lo, hi):                    # 한 번 내려가기 + 옆으로 걷기
    i, out = bisect_right(root, lo), []
    while i < len(leaves) and leaves[i][0] <= hi:
        out += [k for k in leaves[i] if lo <= k <= hi]
        i += 1
    return out

t, log = None, []
for k in AVL_KEYS:
    t = avl_insert(t, k, log)
pre = lambda n: [] if n is None else [n.key] + pre(n.left) + pre(n.right)      # 전위 순회로 모양을 본다
print("\n".join(log) + f"\nAVL 루트 {t.key}, 전위 순회 {pre(t)}, 높이 {t.h}")
assert pre(t) == [20, 10, 5, 30, 25, 40]
big, rotations = None, []
for k in range(1, 1024):
    big = avl_insert(big, k, rotations)
print(f"1~1023 을 차례로 삽입: AVL 높이 {big.h}, 회전 {len(rotations)}번 (9주차 트리는 높이 1022)")
root, leaves = [], [[]]
for k in BPT_KEYS:
    bpt_insert(root, leaves, k)
    print(f"B+ 트리 {k} 삽입: 루트 {root}, 잎 {' -> '.join(map(str, leaves))}")
found = bpt_range(root, leaves, *RANGE)
print(f"{RANGE[0]} 이상 {RANGE[1]} 이하: {found}")
assert big.h == 9 and all("한 번" in line for line in rotations)
assert root == [30, 50] and leaves == [[10, 20], [30, 40], [50, 60]] and found == [20, 30, 40, 50]
print(f"PASS AVL 루트 {t.key}·1~1023 삽입 높이 9·회전 {len(rotations)}번, B+ 트리 루트 [30, 50]·범위 조회 4건")
