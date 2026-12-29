# 1주차 · 전화번호부 탐색 두 가지와 malloc/free 모형
N = 8192            # 전화번호부 건수
KEY = N - 1         # 찾을 ID (맨 끝 사람)

def linear(a, key):                 # 앞에서부터 하나씩
    for count, x in enumerate(a, 1):
        if x == key:
            break
    return count

def binary(a, key):                 # 정렬해 두고 반씩 나눠 찾기 (범위는 [lo, hi))
    lo, hi, count = 0, len(a), 0
    while lo < hi:
        mid = (lo + hi) // 2
        count += 1
        if a[mid] == key:
            break
        lo, hi = (mid + 1, hi) if a[mid] < key else (lo, mid)
    return count

class Heap:
    """malloc/free 를 흉내 낸 모형: 주소 -> 칸 목록. 잘못된 접근은 오류로 알린다."""
    def __init__(self):
        self.live, self.freed, self.next = {}, set(), 0x1000
    def malloc(self, cells):
        addr, self.next = self.next, self.next + 0x10
        self.live[addr] = [0] * cells
        return addr
    def free(self, addr):
        if addr not in self.live:
            raise RuntimeError("이중 해제")
        del self.live[addr]
        self.freed.add(addr)
    def cell(self, addr, i):        # 접근 전에 검사한다 (AddressSanitizer 가 하는 일)
        if addr in self.freed:
            raise RuntimeError("해제 후 사용")
        if not 0 <= i < len(self.live[addr]):
            raise RuntimeError("범위 밖 접근")
        return self.live[addr]

def contact_create(heap, owner, ident):   # owner 는 호출한 쪽의 포인터 변수 (Contact **)
    owner[0] = heap.malloc(1)
    heap.cell(owner[0], 0)[0] = ident

def contact_destroy(heap, owner):
    heap.free(owner[0])
    owner[0] = None                       # free 뒤에 NULL 을 넣는다

book = list(range(N))
worst = max(binary(book, k) for k in book)
print(f"조회 {N}건: 순차 {linear(book, KEY)}번, 이진 {binary(book, KEY)}번 (이진 최악 {worst}번)")
assert linear(book, KEY) == N and worst == 14
heap, p, log = Heap(), [None], []
contact_create(heap, p, 7)
heap.cell(p[0], 0)[0] = 9                 # 주소를 통해 원본을 고친다
print(f"주소 {p[0]:#x} 의 id = {heap.cell(p[0], 0)[0]}, 살아 있는 블록 {len(heap.live)}개")
old = p[0]
contact_destroy(heap, p)
rows = heap.malloc(3)                     # 연락처 3건짜리 배열
for name, action in [("해제한 주소 읽기", lambda: heap.cell(old, 0)),
                     ("rows[3] 읽기", lambda: heap.cell(rows, 3)),
                     ("같은 주소 두 번 free", lambda: heap.free(old))]:
    try:
        action()
    except RuntimeError as e:
        log.append(str(e))
        print(f"{name:<12} -> 오류: {e}")
print(f"프로그램 끝: 해제하지 않은 블록 {len(heap.live)}개 (누수)")
assert log == ["해제 후 사용", "범위 밖 접근", "이중 해제"] and len(heap.live) == 1 and p[0] is None
print(f"PASS 순차 {N}번 대 이진 최악 {worst}번, 메모리 오류 세 가지와 누수 {len(heap.live)}건 검출")
