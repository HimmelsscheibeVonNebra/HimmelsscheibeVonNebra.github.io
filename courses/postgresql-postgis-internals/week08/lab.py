# 8주차: 8KB 힙 페이지 — 헤더 24바이트, 앞에서 자라는 라인 포인터, 뒤에서 자라는 튜플
import struct

BLCKSZ, PAGE_HEADER, ITEM_ID, TUPLE_HEADER, MAXALIGN = 8192, 24, 4, 24, 8
LP_UNUSED, LP_NORMAL = 0, 1
ROWS = [(100, b"alpha"), (100, b"a much longer payload for row two"), (101, b"gamma-3")]   # (xmin, 데이터)

def align(n):
    return (n + MAXALIGN - 1) // MAXALIGN * MAXALIGN

class HeapPage:
    def __init__(self):
        self.buf = bytearray(BLCKSZ)
        self.set_bounds(PAGE_HEADER, BLCKSZ)
    def set_bounds(self, lower, upper):          # pd_lower, pd_upper 는 헤더의 12, 14번째 바이트
        struct.pack_into("<HH", self.buf, 12, lower, upper)
    def bounds(self):
        return struct.unpack_from("<HH", self.buf, 12)
    def free_space(self):                        # 새 라인 포인터 하나 몫을 빼고 남는 공간
        lower, upper = self.bounds()
        return max(0, upper - lower - ITEM_ID)
    def item_id(self, offnum):                   # 모형의 배치: lp_off 15비트 | lp_flags 2비트 | lp_len 15비트
        word, = struct.unpack_from("<I", self.buf, PAGE_HEADER + (offnum - 1) * ITEM_ID)
        return word & 0x7FFF, (word >> 15) & 3, word >> 17
    def add_item(self, xmin, data):              # PageAddItem 의 핵심: 포인터는 앞에, 튜플은 뒤에
        lower, upper = self.bounds()
        size = TUPLE_HEADER + len(data)
        if align(size) + ITEM_ID > upper - lower:
            return None
        upper -= align(size)
        struct.pack_into("<II", self.buf, upper, xmin, 0)              # t_xmin, t_xmax(0 = 없음)
        self.buf[upper + TUPLE_HEADER:upper + size] = data
        offnum = (lower - PAGE_HEADER) // ITEM_ID + 1
        struct.pack_into("<I", self.buf, lower, upper | LP_NORMAL << 15 | size << 17)
        self.set_bounds(lower + ITEM_ID, upper)
        return offnum
    def fetch(self, offnum):                     # TID(블록, offnum) → 라인 포인터 → 튜플
        off, flags, length = self.item_id(offnum)
        assert flags == LP_NORMAL
        xmin, xmax = struct.unpack_from("<II", self.buf, off)
        return xmin, xmax, bytes(self.buf[off + TUPLE_HEADER:off + length])

page = HeapPage()
print("offnum  lp_off  lp_len  pd_lower  pd_upper  free")
print(f"   -       -       -  {page.bounds()[0]:8d}  {page.bounds()[1]:8d}  {page.free_space():4d}")
for xmin, data in ROWS:
    n = page.add_item(xmin, data)
    off, _, length = page.item_id(n)
    print(f"{n:4d}  {off:6d}  {length:6d}  {page.bounds()[0]:8d}  {page.bounds()[1]:8d}  {page.free_space():4d}")
assert page.bounds() == (36, 8064)
assert [page.item_id(n)[0] for n in (1, 2, 3)] == [8160, 8096, 8064]
assert page.fetch(2) == (100, 0, ROWS[1][1])

full, count = HeapPage(), 0
while full.add_item(200, b"x" * 40) is not None:   # 64바이트 튜플로 가득 채운다
    count += 1
max_tuples = (BLCKSZ - PAGE_HEADER) // (align(TUPLE_HEADER) + ITEM_ID)
print(f"데이터 40바이트 튜플(헤더 포함 64)은 한 페이지에 {count}개, 남는 공간 {full.free_space()}바이트")
print(f"데이터가 0바이트라면 최대 {max_tuples}개 (MaxHeapTuplesPerPage 와 같은 식)")
assert (count, full.free_space(), max_tuples) == (120, 4, 291)
print("PASS 3개 삽입 뒤 pd_lower 36·pd_upper 8064, 64바이트 튜플 120개, 상한 291개")
