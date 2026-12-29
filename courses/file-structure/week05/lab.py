# 5주차 · 힙 파일과 정렬 파일의 페이지 읽기 횟수
N_RECORDS = 1000
PER_PAGE = 10                       # 페이지당 레코드 수 -> 100페이지
STEP = 37                           # 힙 파일에 들어온 순서를 만드는 값 (1000과 서로소)
TARGETS = [0, 500, 963, 1234]       # 정확 일치 검색에 쓸 키 (1234는 없는 키)
RANGE = (200, 259)                  # 범위 검색 [하한, 상한]

arrival = [(i * STEP) % N_RECORDS for i in range(N_RECORDS)]   # 키 0..999가 한 번씩
assert sorted(arrival) == list(range(N_RECORDS))

def paginate(keys):
    return [keys[i:i + PER_PAGE] for i in range(0, len(keys), PER_PAGE)]

heap = paginate(arrival)            # 들어온 순서대로 채운 파일
ordered = paginate(sorted(arrival)) # 키 순서대로 배치한 파일

def heap_equal(key):                # 키가 유일하므로 찾으면 멈춘다
    for reads, page in enumerate(heap, 1):
        if key in page:
            return reads
    return len(heap)

def sorted_first_page(key):         # 페이지 단위 이진 탐색: key가 들어갈 페이지와 읽은 횟수
    lo, hi, reads = 0, len(ordered) - 1, 0
    while lo < hi:
        mid = (lo + hi) // 2
        reads += 1
        if ordered[mid][-1] < key:
            lo = mid + 1
        else:
            hi = mid
    return lo, reads + 1            # 마지막에 lo 페이지를 읽는다

def sorted_range(low, high):
    page, reads = sorted_first_page(low)
    found = [k for k in ordered[page] if low <= k <= high]
    while ordered[page][-1] < high and page + 1 < len(ordered):
        page += 1                   # 이웃 페이지를 이어서 읽는다
        reads += 1
        found += [k for k in ordered[page] if low <= k <= high]
    return found, reads

print(f"파일 {len(heap)}페이지, 페이지당 {PER_PAGE}건")
print("  키    힙 파일 읽기  정렬 파일 읽기")
for key in TARGETS:
    print(f"{key:5d} {heap_equal(key):10d} {sorted_first_page(key)[1]:13d}")

heap_hits = [k for page in heap for k in page if RANGE[0] <= k <= RANGE[1]]
found, reads = sorted_range(*RANGE)
print(f"범위 {RANGE}: 결과 {len(found)}건")
print(f"  힙 파일   : {len(heap)}페이지 전부 읽음")
print(f"  정렬 파일 : {reads}페이지 (첫 페이지 찾기 {sorted_first_page(RANGE[0])[1]} + 이웃 {reads - sorted_first_page(RANGE[0])[1]})")
average = sum(heap_equal(k) for k in range(N_RECORDS)) / N_RECORDS
print(f"힙 파일 정확 일치 평균 {average:.1f}페이지 (있는 키 전체 평균)")

assert sorted(heap_hits) == found and len(found) == RANGE[1] - RANGE[0] + 1
assert heap_equal(1234) == len(heap) and average == (len(heap) + 1) / 2
assert max(sorted_first_page(k)[1] for k in range(N_RECORDS)) <= len(heap).bit_length() + 1
print("PASS 힙·정렬 파일의 정확 일치와 범위 검색 비용")
