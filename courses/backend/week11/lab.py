# 11주차 · 전체 탐색 대 인덱스, 오프셋 대 커서 페이지네이션, 만료 시간이 있는 캐시
N = 100_000
rows = [{"id": i, "title": f"공연{i:06d}"} for i in range(1, N + 1)]       # 공연 10만 건
TARGET = "공연087654"
PAGE_SIZE, DEEP_OFFSET, TTL = 10, 90_000, 60

# 1) 인덱스: title 로 한 건 찾기
def full_scan(title):                                # 인덱스 없음: 앞에서부터 한 행씩 비교
    for compared, row in enumerate(rows, 1):
        if row["title"] == title:
            return row["id"], compared

title_index = sorted((r["title"], r["id"]) for r in rows)   # 정렬된 (키, 행 위치) 목록. 실제는 B-트리

def index_lookup(title):                             # 이분 탐색: 한 번 비교할 때마다 범위가 절반
    low, high, compared = 0, len(title_index) - 1, 0
    while low <= high:
        mid = (low + high) // 2
        compared += 1
        if title_index[mid][0] == title:
            return title_index[mid][1], compared
        low, high = (mid + 1, high) if title_index[mid][0] < title else (low, mid - 1)

scan, lookup = full_scan(TARGET), index_lookup(TARGET)
print(f"전체 탐색: id={scan[0]}, 비교 {scan[1]:,}회")
print(f"인덱스   : id={lookup[0]}, 비교 {lookup[1]}회")

# 2) 페이지네이션: 같은 10건을 가져오는 두 방법이 읽는 행 수
def offset_page(offset):                             # ORDER BY id LIMIT 10 OFFSET n : 앞의 n 행도 읽고 버린다
    return rows[offset:offset + PAGE_SIZE], offset + PAGE_SIZE

def cursor_page(after_id):                           # WHERE id > ? ORDER BY id LIMIT 10 : 인덱스로 바로 건너뛴다
    start = after_id                                 # id 가 1부터 연속이라 위치를 바로 안다 (실제는 인덱스 탐색)
    return rows[start:start + PAGE_SIZE], PAGE_SIZE

page_a, read_a = offset_page(DEEP_OFFSET)
page_b, read_b = cursor_page(after_id=DEEP_OFFSET)
print(f"\n오프셋 {DEEP_OFFSET:,}: 읽은 행 {read_a:,}  /  커서 id>{DEEP_OFFSET:,}: 읽은 행 {read_b}")
print(f"첫 페이지는 오프셋 방식도 {offset_page(0)[1]}행만 읽는다. 다음 커서는 {page_b[-1]['id']}")

# 3) 캐시: 조회 시 채우기(cache-aside) + 만료 시간 + 수정 시 삭제
cache, stats = {}, {"hit": 0, "miss": 0, "db": 0}

def top_shows(now):
    entry = cache.get("shows:top")
    if entry and now < entry[1]:
        stats["hit"] += 1
        return "hit"
    stats["miss"] += 1
    stats["db"] += 1                                 # 느린 집계 쿼리를 실행했다고 본다
    cache["shows:top"] = (["레미제라블", "캣츠"], now + TTL)
    return "miss"

EVENTS = [(0, "get"), (10, "get"), (59, "get"), (60, "get"), (70, "update"), (71, "get"), (80, "get")]
print("\n시각  동작    결과")
trace = []
for now, action in EVENTS:
    if action == "get":
        outcome = top_shows(now)
    else:
        cache.pop("shows:top", None)                 # 공연이 수정되면 캐시를 지운다
        outcome = "캐시 삭제"
    trace.append(outcome)
    print(f"{now:>3}   {action:<7} {outcome}")
print("통계", stats, f"적중률 {stats['hit'] / (stats['hit'] + stats['miss']):.0%}")

assert scan == (87654, 87654) and lookup[0] == 87654 and lookup[1] <= 17
assert page_a == page_b and (read_a, read_b) == (90_010, 10)
assert trace == ["miss", "hit", "hit", "miss", "캐시 삭제", "miss", "hit"] and stats["db"] == 3
print(f"PASS 비교 87,654회 대 {lookup[1]}회, 읽은 행 90,010 대 10, 조회 6번에 DB 3번")
