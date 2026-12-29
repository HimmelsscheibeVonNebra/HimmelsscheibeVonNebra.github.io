# 10주차 · B+ 트리의 탐색, 삽입(분할), 삭제(빌림·병합), 범위 검색
from bisect import bisect_right, insort
MAX_KEYS, MIN_KEYS = 3, 2           # 노드당 최대 키 수(넘치면 분할), 리프의 최소 항목 수
INSERTS = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 45]
DELETES = [10, 60, 45]

class Node:
    def __init__(self, keys, children=None):
        self.keys, self.children, self.next = keys, children, None   # children 이 None 이면 리프

def insert(node, key):              # 분할되면 (위로 올릴 키, 새 오른쪽 노드)를 돌려준다
    if node.children is None:
        insort(node.keys, key)
        if len(node.keys) <= MAX_KEYS:
            return None
        right = Node(node.keys[2:])
        node.keys, right.next, node.next = node.keys[:2], node.next, right
        return right.keys[0], right                 # 리프 분할: 첫 키를 복사해 올린다
    i = bisect_right(node.keys, key)
    if split := insert(node.children[i], key):
        node.keys.insert(i, split[0])
        node.children.insert(i + 1, split[1])
        if len(node.keys) > MAX_KEYS:               # 내부 분할: 가운데 키를 위로 옮긴다
            up, right = node.keys[2], Node(node.keys[3:], node.children[3:])
            node.keys, node.children = node.keys[:2], node.children[:3]
            return up, right
def dump(node):
    return node.keys if node.children is None else {"분기": node.keys, "자식": [dump(c) for c in node.children]}
def path(node, key):                # 루트에서 리프까지 지나는 노드들
    nodes = [node]
    while nodes[-1].children is not None:
        nodes.append(nodes[-1].children[bisect_right(nodes[-1].keys, key)])
    return nodes
def range_scan(root, low, high):    # 시작 리프를 찾은 뒤 리프 연결을 따라간다
    leaf, found, leaves = path(root, low)[-1], [], 0
    while leaf and leaf.keys[0] <= high:
        found += [k for k in leaf.keys if low <= k <= high]
        leaf, leaves = leaf.next, leaves + 1
    return found, leaves

def delete(root, key):              # 리프와 바로 위 부모만 고친다 (부모의 미달은 다루지 않는다)
    *_, parent, leaf = path(root, key)
    i = parent.children.index(leaf)
    leaf.keys.remove(key)
    if len(leaf.keys) >= MIN_KEYS:
        return "그대로"
    if i + 1 < len(parent.children) and len(parent.children[i + 1].keys) > MIN_KEYS:
        leaf.keys.append(parent.children[i + 1].keys.pop(0))
        parent.keys[i] = parent.children[i + 1].keys[0]
        return "오른쪽 형제에게서 빌림"
    j = max(i, 1)                   # 병합: j-1번 리프에 j번 리프의 항목을 모은다
    left, right = parent.children[j - 1], parent.children[j]
    left.keys, left.next = left.keys + right.keys, right.next
    del parent.children[j], parent.keys[j - 1]
    return "병합"

root, height = Node([]), 1
for key in INSERTS:
    if split := insert(root, key):  # 루트가 분할되면 새 루트를 만들고 높이가 1 늘어난다
        root, height = Node([split[0]], [root, split[1]]), height + 1
    print(f"삽입 {key:3d}: 높이 {height}, 루트 분기 키 {root.keys if root.children else '-'}")
print("트리:", dump(root))
print("탐색 70: 방문 노드", len(path(root, 70)), "개, 루트가 버퍼에 있으면 디스크 읽기", len(path(root, 70)) - 1)
print("범위 [25, 65]:", range_scan(root, 25, 65))
assert height == 3 and root.keys == [70] and range_scan(root, 25, 65) == ([30, 40, 45, 50, 60], 3)
for key in DELETES:
    print(f"삭제 {key:3d}: {delete(root, key)} -> 왼쪽 부분 트리 {dump(root.children[0])}")
assert dump(root.children[0]) == {"분기": [40], "자식": [[20, 30], [40, 50]]}
assert range_scan(root, 0, 999) == ([20, 30, 40, 50, 70, 80, 90, 100], 4)
print("PASS B+ 트리 삽입의 분할과 높이, 범위 검색, 리프 삭제의 빌림·병합")
