# 6주차 · 삽입 위치, 크기가 바뀌는 갱신, 삭제, 선택도
PAGE_BYTES = 100                    # 한 페이지에 레코드를 담을 수 있는 공간
N_PAGES = 3
SCAN_PAGES, N_RECORDS = 100, 1000   # 선택도 실험: 100페이지에 1000건

pages = [dict() for _ in range(N_PAGES)]      # 페이지 = {슬롯: 길이 또는 ("이동", 새 위치)}
length = lambda v: v if isinstance(v, int) else 0
free = lambda p: PAGE_BYTES - sum(length(v) for v in pages[p].values())

def insert(size):                   # 여유 공간 표를 앞에서부터 보고 처음 맞는 페이지에 넣는다
    for p in range(N_PAGES):
        if free(p) >= size:
            slot = len(pages[p])
            pages[p][slot] = size
            return (p, slot)
    raise ValueError("빈 공간이 없다")

def update(rid, size):              # 제자리에 안 들어가면 옮기고 포워딩 주소를 남긴다
    p, slot = rid
    if size - pages[p][slot] <= free(p):
        pages[p][slot] = size
        return "제자리"
    pages[p][slot] = 0
    pages[p][slot] = ("이동", insert(size))
    return "이동"

def fetch(rid):                     # (실제 길이, 읽은 페이지 수)
    p, slot = rid
    value = pages[p][slot]
    if isinstance(value, tuple):
        q, s = value[1]
        return pages[q][s], 2
    return value, 1

def show(label):
    print(f"{label:14s} 여유 공간 {[free(p) for p in range(N_PAGES)]}")

rids = [insert(size) for size in (40, 40, 30, 50, 20)]
show("삽입 5건")
print("  레코드 식별자:", rids)
print("  30 -> 35 갱신:", update(rids[2], 35), " / 40 -> 70 갱신:", update(rids[0], 70))
show("갱신 2건")
print("  옛 식별자", rids[0], "로 읽기 (길이, 페이지 수) =", fetch(rids[0]))
pages[rids[1][0]][rids[1][1]] = 0   # 삭제: 길이를 0으로 두어 공간을 돌려준다
show("삭제 1건")
print("  새 레코드 60 B 의 위치:", insert(60))
assert rids == [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2)] and pages[0][0] == ("이동", (2, 0))
assert fetch(rids[0]) == (70, 2) and fetch(rids[2]) == (35, 1)

# 선택도: 조건에 맞는 레코드 비율. 보조 인덱스는 맞는 레코드마다 데이터 페이지 1번(최악)으로 센다.
print()
print("일치 건수  선택도   인덱스 사용  전체 스캔  유리한 쪽")
for matches in (1, 20, 100, 300):
    by_index = min(matches, N_RECORDS)
    better = "인덱스" if by_index < SCAN_PAGES else "스캔(같거나 유리)"
    print(f"{matches:8d} {matches / N_RECORDS:7.1%} {by_index:10d} {SCAN_PAGES:10d}  {better}")
assert 20 / N_RECORDS == 0.02

# 작업 부하: 연산 하나의 평균 페이지 I/O (5주차의 100페이지 파일에서 얻은 값과 가정)
COST = {"힙 파일": {"조회": 50.5, "삽입": 2},       # 삽입 = 마지막 페이지 읽기 + 쓰기
        "정렬 파일": {"조회": 8, "삽입": 108}}      # 삽입 = 위치 찾기 8 + 뒤쪽 평균 50페이지 읽고 쓰기
print()
for lookups in (0.9, 0.1):
    mix = {name: lookups * c["조회"] + (1 - lookups) * c["삽입"] for name, c in COST.items()}
    print(f"조회 {lookups:.0%}, 삽입 {1 - lookups:.0%}: " + ", ".join(f"{n} {v:.2f}" for n, v in mix.items()))
print("PASS 포워딩으로 식별자를 유지한 갱신, 선택도와 작업 부하별 접근 비용")
