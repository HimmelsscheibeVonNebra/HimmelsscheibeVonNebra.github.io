# 10주차 실습: 테이블 B-트리의 리프 페이지와 분할 모형
# 리프 페이지 = 머리 8바이트 + 셀 포인터 배열(셀당 2바이트, 앞에서 뒤로) + 셀 내용(끝에서 앞으로).
# 셀 = varint(페이로드 길이) + varint(rowid) + 페이로드.  페이지 크기는 관찰하기 쉽게 128로 줄였다.
PAGE_SIZE, LEAF_HDR, PAYLOAD = 128, 8, 20
INSERTS = [10, 20, 30, 40, 50, 60, 70, 25]


def varint_len(v):
    n = 1
    while v >> 7:
        v, n = v >> 7, n + 1
    return n


def cell_size(rowid):
    return varint_len(PAYLOAD) + varint_len(rowid) + PAYLOAD


class Tree:
    def __init__(self):
        self.leaves = {2: []}             # 페이지 번호 -> 정렬된 rowid 목록 (2번 = 루트)
        self.children, self.keys = [], [] # 루트가 내부 페이지가 된 뒤: 자식 번호들과 구분 키
        self.next_pgno = 3

    def free(self, pgno):
        cells = self.leaves[pgno]
        return PAGE_SIZE - LEAF_HDR - 2 * len(cells) - sum(map(cell_size, cells))

    def content_start(self, pgno):
        return PAGE_SIZE - sum(map(cell_size, self.leaves[pgno]))

    def find_leaf(self, rowid):
        """루트에서 내려가 rowid 가 들어갈 리프의 (자식 위치, 페이지 번호)를 찾는다."""
        if not self.children:
            return None, 2
        for i, key in enumerate(self.keys):
            if rowid <= key:              # 구분 키 이하의 rowid 는 그 왼쪽 자식에 있다
                return i, self.children[i]
        return len(self.keys), self.children[-1]

    def new_page(self, cells):
        pgno, self.next_pgno = self.next_pgno, self.next_pgno + 1
        self.leaves[pgno] = cells
        return pgno

    def insert(self, rowid):
        i, pgno = self.find_leaf(rowid)
        cells = self.leaves[pgno]
        if cell_size(rowid) + 2 <= self.free(pgno):
            cells.append(rowid)
            cells.sort()
            return "삽입"
        if i is None:                     # 루트가 넘친다: 내용을 새 자식으로 옮기고 루트는 내부 페이지가 된다
            self.children, i = [self.new_page(cells)], 0
            del self.leaves[2]
            pgno, how = self.children[0], "루트를 내리고 "
        else:
            how = ""
        if i == len(self.keys) and rowid > cells[-1]:
            right = [rowid]               # 맨 오른쪽 리프의 끝에 붙는 경우: 새 리프에 새 셀만 넣는다
            how += "오른쪽에 새 리프"
        else:
            merged = sorted(cells + [rowid])
            half = (len(merged) + 1) // 2
            self.leaves[pgno], right = merged[:half], merged[half:]
            how += "반으로 분할"
        self.children.insert(i + 1, self.new_page(right))
        self.keys.insert(i, self.leaves[pgno][-1])        # 구분 키 = 왼쪽 리프의 가장 큰 rowid
        return how

    def scan(self):
        order = self.children or [2]
        return [r for pgno in order for r in self.leaves[pgno]]


tree = Tree()
print(f"셀 크기 {cell_size(10)}바이트, 포인터 2바이트 -> 리프 하나에 최대 {(PAGE_SIZE - LEAF_HDR) // (cell_size(10) + 2)}셀")
print(f"{'rowid':>5}  {'동작':<18} 리프 상태 (페이지: rowid 목록 / 빈 공간)")
for rowid in INSERTS:
    how = tree.insert(rowid)
    state = "  ".join(f"{p}:{tree.leaves[p]}/{tree.free(p)}" for p in (tree.children or [2]))
    print(f"{rowid:>5}  {how:<18} {state}")
print("루트(2번) 자식:", tree.children, "구분 키:", tree.keys)

assert cell_size(10) == 22 and cell_size(128) == 23
assert tree.scan() == sorted(INSERTS)
assert tree.children == [3, 5, 4] and tree.keys == [25, 50]
assert tree.leaves == {3: [10, 20, 25], 5: [30, 40, 50], 4: [60, 70]}
assert tree.free(4) == 128 - 8 - 2 * 2 - 2 * 22 == 72 and tree.content_start(4) == 84
assert tree.find_leaf(30) == (1, 5) and tree.find_leaf(25) == (0, 3) and tree.find_leaf(99) == (2, 4)
print(f"PASS 삽입 {len(INSERTS)}건 뒤 리프 {len(tree.leaves)}장, 구분 키 {tree.keys}, 순회 결과는 정렬 순서")
