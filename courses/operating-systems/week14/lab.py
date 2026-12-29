# 14주차 실습: 아이노드와 블록 할당 모형 (아주 작은 파일 시스템)
BLOCK, NBLOCKS, FIRST_DATA = 1024, 64, 8          # 블록 0~7 은 슈퍼블록·비트맵·아이노드 표
DIRECT, POINTERS = 4, BLOCK // 4                  # 직접 포인터 4개, 간접 블록 하나에 포인터 256개
ROOT, FILE_BYTES = 2, 6000                        # 루트 디렉터리의 아이노드 번호, 쓸 바이트 수

block_used = [i < FIRST_DATA for i in range(NBLOCKS)]         # 블록 비트맵
inodes = {}                                                   # 번호 → 아이노드

def alloc_block():
    block_used[number := block_used.index(False)] = True       # 가장 앞의 빈 블록
    return number

def new_inode(number=None):
    number = number or next(n for n in range(ROOT, NBLOCKS) if n not in inodes)
    inodes[number] = {"links": 0, "size": 0, "direct": [], "indirect": None, "ptrs": [],
                      "entries": {}}              # 모형: 디렉터리 항목을 아이노드 안에 둔다
    return number

def namei(path):                                  # 경로 → (아이노드 번호, 읽은 아이노드 수)
    number, reads = ROOT, 1
    for name in filter(None, path.split("/")):
        number, reads = inodes[number]["entries"][name], reads + 1
    return number, reads

def link(number, path):                           # 디렉터리에 (이름 → 번호) 항목을 더한다
    parent, _, name = path.rpartition("/")
    inodes[namei(parent)[0]]["entries"][name] = number
    inodes[number]["links"] += 1
    return number

def write(path, nbytes):                          # 파일 끝에 nbytes 를 덧붙인다
    node = inodes[namei(path)[0]]
    node["size"] += nbytes
    while (len(node["direct"]) + len(node["ptrs"])) * BLOCK < node["size"]:
        if len(node["direct"]) < DIRECT:
            node["direct"].append(alloc_block())
            continue
        if node["indirect"] is None:
            node["indirect"] = alloc_block()      # 포인터만 담는 블록
        assert len(node["ptrs"]) < POINTERS, "파일 최대 크기 초과"
        node["ptrs"].append(alloc_block())

def unlink(path):
    parent, _, name = path.rpartition("/")
    number = inodes[namei(parent)[0]]["entries"].pop(name)
    node = inodes[number]
    node["links"] -= 1
    if node["links"] == 0:                        # 마지막 이름이 사라질 때에만 블록을 돌려준다
        for b in node["direct"] + node["ptrs"] + [node["indirect"]] * (node["indirect"] is not None):
            block_used[b] = False
        del inodes[number]


new_inode(ROOT)
free0 = block_used.count(False)
home = link(new_inode(), "/home")
ino = link(new_inode(), "/home/a.txt")
write("/home/a.txt", FILE_BYTES)
node = inodes[ino]
print(f"a.txt 아이노드 {ino}: 직접 {node['direct']}, 간접 블록 {node['indirect']} → {node['ptrs']}")
print("경로 탐색 (아이노드 번호, 읽은 아이노드 수):", namei("/home/a.txt"), "| 빈 블록:", block_used.count(False))
link(ino, "/home/b.txt"), unlink("/home/a.txt")
after_first = block_used.count(False)
print("a.txt 삭제 뒤 링크 수:", node["links"], "| 빈 블록:", after_first)
unlink("/home/b.txt")
print("b.txt 삭제 뒤 빈 블록:", block_used.count(False), "| 파일 최대 크기:", (DIRECT + POINTERS) * BLOCK, "바이트")
assert node["direct"] == [8, 9, 10, 11] and node["indirect"] == 12 and node["ptrs"] == [13, 14]
assert (home, ino) == (3, 4) and namei("/home") == (3, 2)
assert after_first == free0 - 7 and block_used.count(False) == free0 == 56
print("PASS 6000바이트 파일이 블록 7개(데이터 6 + 간접 1)를 쓰고, 링크 수 0에서 모두 반납")
