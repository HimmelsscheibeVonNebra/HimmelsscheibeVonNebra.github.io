# 9주차 · 이진 탐색 트리의 탐색·삽입·삭제와 높이 실험
from functools import reduce
KEYS = [8, 3, 10, 1, 6]             # 넣는 순서
COUNT = 1023                        # 높이 실험에 쓰는 키 수 (1 ~ COUNT)

class Node:
    def __init__(self, key):
        self.key, self.left, self.right = key, None, None

def bst_insert(root, key):          # 탐색이 실패한 자리에 단다 (반복문 버전)
    if root is None:
        return Node(key)
    cur = root
    while True:
        side = "left" if key < cur.key else "right"
        if getattr(cur, side) is None:
            setattr(cur, side, Node(key))
            return root
        cur = getattr(cur, side)

def bst_find(root, key):            # (찾았는가, 비교한 노드 수)
    cur, count = root, 0
    while cur is not None:
        count += 1
        if key == cur.key:
            return True, count
        cur = cur.left if key < cur.key else cur.right
    return False, count

def bst_min(root):                  # 왼쪽 끝까지 내려간다
    while root.left is not None:
        root = root.left
    return root.key
def bst_inorder(root):              # 중위 순회하면 정렬 순서로 나온다
    return [] if root is None else bst_inorder(root.left) + [root.key] + bst_inorder(root.right)

def bst_erase(root, key):           # 새 루트를 돌려주고, 호출한 쪽이 다시 연결한다
    if root is None:
        return None
    if key < root.key:
        root.left = bst_erase(root.left, key)
    elif key > root.key:
        root.right = bst_erase(root.right, key)
    elif root.left is None or root.right is None:       # 자식이 없거나 하나
        return root.left or root.right
    else:                                               # 자식이 둘: 오른쪽의 최솟값으로 대체
        root.key = bst_min(root.right)
        root.right = bst_erase(root.right, root.key)
    return root

def bst_height(root):               # 간선 수. 한 층씩 내려가며 센다
    level, h = [root] if root else [], -1
    while level:
        level, h = [c for n in level for c in (n.left, n.right) if c], h + 1
    return h

root = reduce(bst_insert, KEYS, None)                   # 빈 트리에 차례로 넣는다
print(f"{KEYS} 삽입 -> 중위 순회 {bst_inorder(root)}, 최솟값 {bst_min(root)}, 높이 {bst_height(root)}")
print(f"6 탐색 {bst_find(root, 6)}, 7 탐색 {bst_find(root, 7)}")
assert bst_inorder(root) == sorted(KEYS) and bst_find(root, 6) == (True, 3) and bst_find(root, 7) == (False, 3)
for step, key in (("잎 1 삭제", 1), ("자식 하나인 3 삭제", 3), ("11 삽입", 11), ("자식 둘인 루트 8 삭제", 8)):
    root = bst_insert(root, key) if "삽입" in step else bst_erase(root, key)
    print(f"  {step} -> 루트 {root.key}, 중위 {bst_inorder(root)}")
assert (root.key, root.left.key, root.right.key) == (10, 6, 11)
ordered = list(range(1, COUNT + 1))
mixed = [(k * 389) % (COUNT + 1) for k in ordered]      # 389 는 홀수이므로 1 ~ 1023 을 뒤섞은 순열이 된다
h_sorted, h_mixed = bst_height(reduce(bst_insert, ordered, None)), bst_height(reduce(bst_insert, mixed, None))
print(f"키 {COUNT}개: 정렬된 순서로 넣으면 높이 {h_sorted}, 섞어서 넣으면 높이 {h_mixed}, 가능한 최소 {COUNT.bit_length() - 1}")
assert sorted(mixed) == ordered and h_sorted == COUNT - 1 and COUNT.bit_length() - 1 <= h_mixed < h_sorted
print(f"PASS 탐색 비교 3번, 삭제 후 루트 10, 높이 {h_sorted} 대 {h_mixed}")
