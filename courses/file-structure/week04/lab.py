# 4주차 · 슬롯 페이지: 헤더, 슬롯 디렉터리, 삭제 표시, 압축
import struct

PAGE_SIZE = 64                      # 추적하기 쉽게 작은 페이지를 쓴다
HEADER = "<HHHH"                    # 페이지 유형, 슬롯 수, 빈 공간 끝, 예약 (8 B)
SLOT = "<HH"                        # 레코드 오프셋, 길이 (4 B). 오프셋 0 = 삭제 표시
HDR, SLT = struct.calcsize(HEADER), struct.calcsize(SLOT)

def new_page():
    page = bytearray(PAGE_SIZE)
    struct.pack_into(HEADER, page, 0, 1, 0, PAGE_SIZE, 0)
    return page

def slots(page):
    n = struct.unpack_from(HEADER, page)[1]
    return [struct.unpack_from(SLOT, page, HDR + i * SLT) for i in range(n)]

def free_bytes(page):               # 슬롯 디렉터리 끝과 레코드 영역 사이의 연속 공간
    _, n, free_end, _ = struct.unpack_from(HEADER, page)
    return free_end - (HDR + n * SLT)

def insert(page, data):
    _, n, free_end, _ = struct.unpack_from(HEADER, page)
    dead = [i for i, (off, _) in enumerate(slots(page)) if off == 0]
    slot = dead[0] if dead else n   # 삭제 표시된 슬롯 번호를 먼저 재사용한다
    if len(data) + (0 if dead else SLT) > free_bytes(page):
        return None
    free_end -= len(data)
    page[free_end:free_end + len(data)] = data
    struct.pack_into(SLOT, page, HDR + slot * SLT, free_end, len(data))
    struct.pack_into(HEADER, page, 0, 1, max(n, slot + 1), free_end, 0)
    return slot

def read(page, slot):
    off, length = slots(page)[slot]
    return bytes(page[off:off + length]) if off else None

def delete(page, slot):             # 공간은 그대로 두고 슬롯에 표시만 남긴다
    struct.pack_into(SLOT, page, HDR + slot * SLT, 0, 0)

def compact(page):                  # 살아 있는 레코드를 끝으로 모은다. 슬롯 번호는 그대로다
    live = [(i, read(page, i)) for i, (off, _) in enumerate(slots(page)) if off]
    end = PAGE_SIZE
    for i, data in live:
        end -= len(data)
        page[end:end + len(data)] = data
        struct.pack_into(SLOT, page, HDR + i * SLT, end, len(data))
    struct.pack_into("<H", page, 4, end)   # 헤더의 빈 공간 끝만 고친다

def show(page, label):
    print(f"{label:16s} 슬롯 {slots(page)}  연속 빈 공간 {free_bytes(page)} B")

page = new_page()
show(page, "빈 페이지")
a, b, c = (insert(page, x) for x in (b"A" * 10, b"B" * 12, b"C" * 8))
show(page, "A,B,C 삽입")
delete(page, b)
show(page, "B 삭제")
total_free = PAGE_SIZE - HDR - len(slots(page)) * SLT - sum(n for _, n in slots(page))
print(f"전체 빈 공간 {total_free} B 이지만 20 B 레코드 삽입: {insert(page, b'D' * 20)}")
compact(page)
show(page, "압축")
d = insert(page, b"D" * 20)
show(page, "D 삽입")

assert (a, b, c, d) == (0, 1, 2, 1) and total_free == 26
assert read(page, c) == b"C" * 8 and read(page, d) == b"D" * 20 and free_bytes(page) == 6
print(f"4096 B 페이지, 헤더 96 B, 레코드 100 B: {4000 // 100}개 (슬롯 4 B 포함 시 {4000 // 104}개)")
print("PASS 슬롯 번호를 유지한 삭제·압축·재삽입")
