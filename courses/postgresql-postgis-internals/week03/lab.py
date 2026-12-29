# 3주차: AllocSet 의 청크 크기 올림·자유 목록·블록 배증, 그리고 일반 락의 충돌표
ALLOC_MINBITS, INIT_BLOCK, MAX_BLOCK, CHUNK_LIMIT, CHUNK_HDR = 3, 8192, 8 * 1024 * 1024, 8192, 8
REQUESTS = (20, 100, 3000, 3000, 3000, 3000, 9000)


class AllocSet:
    def __init__(self, name):
        self.name, self.freelist = name, {}          # 크기 등급 → 반납된 청크 수
        self.blocks, self.room, self.next_block = [INIT_BLOCK], INIT_BLOCK, INIT_BLOCK

    def alloc(self, size):
        if size > CHUNK_LIMIT:                       # 큰 요청은 전용 블록 한 개
            self.blocks.append(size + CHUNK_HDR)
            return "전용 블록", size
        chunk = max(1 << ALLOC_MINBITS, 1 << (size - 1).bit_length())   # 2의 거듭제곱으로 올림
        if self.freelist.get(chunk):
            self.freelist[chunk] -= 1
            return "자유 목록", chunk
        if self.room < chunk + CHUNK_HDR:            # 새 블록, 다음 블록 크기는 두 배
            self.blocks.append(self.next_block)
            self.room = self.next_block
            self.next_block = min(self.next_block * 2, MAX_BLOCK)
        self.room -= chunk + CHUNK_HDR
        return "블록에서", chunk

    def pfree(self, chunk):
        self.freelist[chunk] = self.freelist.get(chunk, 0) + 1

    def reset(self):                                 # 청크를 하나씩 풀지 않고 블록째 반납
        self.blocks, self.room, self.next_block, self.freelist = [INIT_BLOCK], INIT_BLOCK, INIT_BLOCK, {}


ctx = AllocSet("ExecutorState")
print("요청  방식        청크  블록 목록")
for size in REQUESTS:
    how, chunk = ctx.alloc(size)
    print(f"{size:5d} {how:9s} {chunk:5d}  {ctx.blocks}")
assert ctx.blocks == [8192, 8192, 16384, 9008]
ctx.pfree(32)
assert ctx.alloc(30) == ("자유 목록", 32)
ctx.reset()
assert ctx.blocks == [8192]
print("pfree(32) 뒤 30바이트 요청 → 자유 목록 재사용 · reset 뒤 블록", ctx.blocks)

MODES = ["AccessShare", "RowShare", "RowExclusive", "ShareUpdateExclusive",
         "Share", "ShareRowExclusive", "Exclusive", "AccessExclusive"]
CONFLICT = {                                         # lock.c 의 LockConflicts 표와 같은 내용
    "AccessShare": {7}, "RowShare": {6, 7}, "RowExclusive": {4, 5, 6, 7},
    "ShareUpdateExclusive": {3, 4, 5, 6, 7}, "Share": {2, 3, 5, 6, 7},
    "ShareRowExclusive": {2, 3, 4, 5, 6, 7}, "Exclusive": {1, 2, 3, 4, 5, 6, 7},
    "AccessExclusive": {0, 1, 2, 3, 4, 5, 6, 7}}
print("보유 \\ 요청          " + " ".join(str(i) for i in range(8)) + "  충돌 수")
for i, m in enumerate(MODES):
    marks = " ".join("X" if j in CONFLICT[m] else "." for j in range(8))
    print(f"{i} {m:21s}{marks}  {len(CONFLICT[m])}")
assert all((j in CONFLICT[a]) == (i in CONFLICT[MODES[j]]) for i, a in enumerate(MODES) for j in range(8))
assert 0 not in CONFLICT["RowExclusive"]          # SELECT 와 INSERT 는 함께 간다
assert 3 in CONFLICT["ShareUpdateExclusive"]      # 자기 자신과 충돌 (VACUUM 둘은 못 겹친다)
assert 4 not in CONFLICT["Share"]                 # Share 끼리는 함께 잡을 수 있다
print("PASS 블록 8K·8K·16K 와 전용 블록 9008, 락 충돌표 대칭, 충돌 수 1·2·4·5·5·6·7·8")
