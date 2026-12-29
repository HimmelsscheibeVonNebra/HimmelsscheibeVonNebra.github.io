# 13주차: heap_4 방식 할당기 — 주소 순 가용 리스트, 최초 적합(first fit), 분할, 인접 블록 병합
HEAP_SIZE = 1024        # configTOTAL_HEAP_SIZE (바이트)
HEADER, ALIGN = 8, 8    # 블록 머리 크기와 정렬(모형 값)


class Heap:
    def __init__(self, coalesce=True):
        self.free = [(0, HEAP_SIZE)]            # (주소, 크기), 주소 순
        self.used, self.coalesce, self.min_ever = {}, coalesce, HEAP_SIZE

    def free_bytes(self):
        return sum(size for _, size in self.free)

    def largest(self):
        return max((size for _, size in self.free), default=0)

    def malloc(self, wanted):
        size = (wanted + HEADER + ALIGN - 1) // ALIGN * ALIGN
        for i, (addr, block) in enumerate(self.free):
            if block >= size:                               # 처음 만난 충분히 큰 블록
                if block - size >= 2 * HEADER:              # 남는 부분이 쓸 만하면 쪼갠다
                    self.free[i] = (addr + size, block - size)
                else:
                    size = block
                    del self.free[i]
                self.used[addr] = size
                self.min_ever = min(self.min_ever, self.free_bytes())
                return addr + HEADER
        return None                                         # pvPortMalloc 이 NULL 을 돌려준다

    def release(self, pointer):
        addr = pointer - HEADER
        self.free = sorted(self.free + [(addr, self.used.pop(addr))])
        if self.coalesce:                                   # 주소가 맞닿은 가용 블록을 하나로 합친다
            merged = [self.free[0]]
            for start, size in self.free[1:]:
                last_start, last_size = merged[-1]
                if last_start + last_size == start:
                    merged[-1] = (last_start, last_size + size)
                else:
                    merged.append((start, size))
            self.free = merged


def scenario(coalesce, release_order):
    heap = Heap(coalesce)
    blocks = {name: heap.malloc(240) for name in "abcd"}
    print(f"  240바이트 4개 할당 뒤   가용 {heap.free_bytes():>4}  최대 블록 {heap.largest():>4}")
    for name in release_order:
        heap.release(blocks[name])
    print(f"  {'·'.join(release_order)} 해제 뒤            가용 {heap.free_bytes():>4}  최대 블록 {heap.largest():>4}  리스트 {heap.free}")
    big = heap.malloc(400)
    print(f"  400바이트 요청 → {'성공, 주소 ' + str(big) if big is not None else '실패(NULL)'}")
    return heap.free_bytes(), heap.largest(), big, heap.min_ever


print("병합 있음(heap_4), 이웃한 a·b 해제")
merged = scenario(True, "ab")
print("병합 없음, 이웃한 a·b 해제")
unmerged = scenario(False, "ab")
print("병합 있음(heap_4), 떨어진 a·c 해제")
apart = scenario(True, "ac")

assert merged == (120, 88, 8, 32)                # 408바이트를 쓰고 88 + 32 가 남는다
assert unmerged[:3] == (528, 248, None)          # 가용 합계는 충분하지만 가장 큰 블록이 248
assert apart[:3] == (528, 248, None)             # 병합이 있어도 떨어진 블록은 합칠 수 없다(단편화)
print("PASS 가용 528바이트 중 최대 블록: 병합하면 496(400 요청 성공), 아니면 248(실패)")
