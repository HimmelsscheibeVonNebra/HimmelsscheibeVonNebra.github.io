# 5주차: 인덱스 경로가 읽는 것 — B-트리 삽입·탐색과 오른쪽 링크, 순차 경로와 페이지 수 비교
import bisect

CAP = 3                      # 한 페이지에 들어가는 키 수(모형). 넘치면 분할한다
KEYS = [50, 20, 70, 10, 30, 60, 80, 40, 90, 25, 35, 65, 15, 45, 85, 95, 5, 55]
HEAP_PAGES = 9               # 같은 테이블을 순차 스캔하면 읽는 힙 페이지 수(가정)

class Page:
    def __init__(self, leaf):
        self.leaf, self.keys, self.kids, self.right = leaf, [], [], None

def insert(page, key):       # 분할이 일어나면 (분리 키, 새 오른쪽 페이지)를 부모에게 올린다
    if page.leaf:
        bisect.insort(page.keys, key)
    else:
        i = bisect.bisect_right(page.keys, key)
        up = insert(page.kids[i], key)
        if up:
            page.keys.insert(i, up[0])
            page.kids.insert(i + 1, up[1])
    if len(page.keys) <= CAP:
        return None
    mid, new = len(page.keys) // 2, Page(page.leaf)
    if page.leaf:            # 리프: 분리 키는 오른쪽 페이지의 첫 키(복사해 올린다)
        new.keys, page.keys, sep = page.keys[mid:], page.keys[:mid], page.keys[mid]
    else:                    # 내부: 가운데 키는 위로 올라가고 아래에는 남지 않는다
        sep, new.keys, new.kids = page.keys[mid], page.keys[mid + 1:], page.kids[mid + 1:]
        page.keys, page.kids = page.keys[:mid], page.kids[:mid + 1]
    new.right, page.right = page.right, new      # 오른쪽 링크를 먼저 잇는다(Lehman–Yao)
    return sep, new

def search(root, key):       # 루트에서 리프까지 내려가며 읽은 페이지를 센다
    page, path = root, []
    while True:
        path.append(page.keys)
        if page.leaf:
            return key in page.keys, path
        page = page.kids[bisect.bisect_right(page.keys, key)]

def move_right(page, key):   # 낡은 포인터로 왼쪽 페이지에 도착했을 때: 오른쪽 형제의 첫 키와 비교해 이동
    hops = 0
    while page.right and key >= page.right.keys[0]:
        page, hops = page.right, hops + 1
    return page, hops

root = Page(True)
for k in KEYS:
    up = insert(root, k)
    if up:                   # 루트 분할: 새 루트를 만들어 높이가 1 늘어난다
        old, root = root, Page(False)
        root.keys, root.kids = [up[0]], [old, up[1]]

leftmost = root
while not leftmost.leaf:
    leftmost = leftmost.kids[0]
leaves, p = [], leftmost
while p:                     # 리프 수준은 오른쪽 링크만 따라가도 정렬 순서로 읽힌다
    leaves.append(p.keys)
    p = p.right
found, path = search(root, 65)
target, hops = move_right(leftmost, 65)
print("루트:", root.keys, "· 높이", len(path))
print("리프(왼쪽→오른쪽):", leaves)
print("65 탐색 경로:", " → ".join(str(k) for k in path))
print(f"가장 왼쪽 리프에서 65 를 찾아 오른쪽으로 {hops}번 이동 → {target.keys}")
index_pages = len(path) + 1  # 인덱스 페이지 + 힙 페이지 1개
print(f"키 하나를 찾는 데 읽는 페이지: 인덱스 경로 {index_pages} · 순차 경로 {HEAP_PAGES}")
assert [k for leaf in leaves for k in leaf] == sorted(KEYS)
assert found and not search(root, 66)[0]
assert target.keys == path[-1] and len(path) == 3 and hops == 5 and len(leaves) == 8
assert index_pages == 4 < HEAP_PAGES
print("PASS 키 18개, 높이 3, 리프 8장을 링크로 정렬 순회, 오른쪽 이동 5번으로 같은 리프 도착")
