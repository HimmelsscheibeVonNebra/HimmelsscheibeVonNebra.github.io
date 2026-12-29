# 14주차: GiST 위의 R-트리 — penalty 로 내려갈 가지를 고르고, picksplit 으로 나누고, 상자 겹침으로 가지를 친다
MAX_ENTRIES = 4
BOXES = {  # 이름: (xmin, ymin, xmax, ymax)
    "a": (1, 1, 2, 2), "b": (8, 8, 9, 9), "c": (2, 3, 3, 4), "d": (7, 6, 8, 7), "e": (1, 4, 2, 5),
    "f": (9, 6, 10, 7), "g": (3, 1, 4, 2), "h": (6, 8, 7, 9), "i": (4, 4, 5, 5), "j": (8, 1, 9, 2),
    "k": (9, 3, 10, 4), "l": (2, 7, 3, 8), "m": (5, 1, 6, 2), "n": (6, 3, 7, 4)}
QUERY = (6.5, 5.5, 9.5, 8.5)

union = lambda a, b: (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
overlaps = lambda a, b: a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]
penalty = lambda orig, new: area(union(orig, new)) - area(orig)   # 새 항목을 넣으면 상자가 얼마나 넓어지는가

class Node:
    def __init__(self, leaf, entries):
        self.leaf, self.entries = leaf, entries            # 항목: (상자, 이름 또는 자식 노드)
    def box(self):
        b = self.entries[0][0]
        for e in self.entries[1:]:
            b = union(b, e[0])
        return b                                           # 자식 상자를 모두 덮는 가장 작은 상자

def picksplit(node):                   # 단순화: 더 길게 퍼진 축의 중심 좌표로 정렬해 반으로 나눈다
    b = node.box()
    axis = 0 if b[2] - b[0] >= b[3] - b[1] else 1
    ordered = sorted(node.entries, key=lambda e: e[0][axis] + e[0][axis + 2])
    half = len(ordered) // 2
    node.entries = ordered[:half]
    return Node(node.leaf, ordered[half:])

def insert(node, box, name):           # 분할되면 새 형제 노드를 돌려준다
    if node.leaf:
        node.entries.append((box, name))
    else:                              # choose: penalty 가 가장 작은 자식, 같으면 더 작은 상자
        i = min(range(len(node.entries)), key=lambda k: (penalty(node.entries[k][0], box), area(node.entries[k][0])))
        child = node.entries[i][1]
        sibling = insert(child, box, name)
        node.entries[i] = (child.box(), child)             # 내려갔던 길의 상자를 넓힌다(union)
        if sibling:
            node.entries.append((sibling.box(), sibling))
    return picksplit(node) if len(node.entries) > MAX_ENTRIES else None

def search(node, q, stats):            # consistent: 상자가 질의와 겹치는 가지만 내려간다
    stats["nodes"] += 1
    for box, item in node.entries:
        if overlaps(box, q):
            if node.leaf:
                stats["hits"].append(item)
            else:
                search(item, q, stats)
    return stats

root = Node(True, [])
for name, box in BOXES.items():
    sibling = insert(root, box, name)
    if sibling:                        # 루트가 나뉘면 높이가 1 늘어난다
        root = Node(False, [(root.box(), root), (sibling.box(), sibling)])

def walk(node, depth=0, out=None):
    out = [] if out is None else out
    out.append((depth, node))
    for _, item in ([] if node.leaf else node.entries):
        walk(item, depth + 1, out)
    return out
nodes = walk(root)
for depth, n in nodes:
    names = "".join(e[1] for e in n.entries) if n.leaf else f"자식 {len(n.entries)}개"
    print(f"{'  ' * depth}{'리프' if n.leaf else '내부'} {n.box()}  {names}")
stats = search(root, QUERY, {"nodes": 0, "hits": []})
brute = sorted(k for k, b in BOXES.items() if overlaps(b, QUERY))
print(f"질의 {QUERY}: 방문 노드 {stats['nodes']}/{len(nodes)} · 후보 {sorted(stats['hits'])}")
assert sorted(stats["hits"]) == brute == ["b", "d", "f", "h"]
assert stats["nodes"] < len(nodes)
assert all(len(n.entries) <= MAX_ENTRIES for _, n in nodes)
assert penalty((1, 1, 2, 2), (2, 3, 3, 4)) == 5 and penalty((0, 0, 4, 4), (1, 1, 2, 2)) == 0
print(f"PASS 상자 14개 · 노드 {len(nodes)}개 중 {stats['nodes']}개만 방문해 전수 검사와 같은 후보 4개")
