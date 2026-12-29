# 7주차 · 밀집 인덱스와 희소 인덱스
from bisect import bisect_right
from math import ceil

KEYS = [10, 14, 20, 26, 30, 33, 35, 41, 50, 57, 62, 70]   # 키 순서로 정렬된 데이터 파일
PER_PAGE = 4
LOOKUPS = [35, 10, 70, 36, 5]
N_RECORDS, DATA_PER_PAGE = 10_000, 40    # 규모 계산용
ENTRY_B, PAGE_B = 16, 4096               # 가정: 인덱스 항목 16 B (키 8 B + 위치 8 B)

data = [KEYS[i:i + PER_PAGE] for i in range(0, len(KEYS), PER_PAGE)]
dense = {key: (p, s) for p, page in enumerate(data) for s, key in enumerate(page)}
sparse = [(page[0], p) for p, page in enumerate(data)]      # 페이지마다 첫 키 하나
print("데이터 페이지:", data)
print("희소 인덱스  :", sparse)
print(f"항목 수: 밀집 {len(dense)}, 희소 {len(sparse)}")


def dense_lookup(key):              # (결과, 읽은 데이터 페이지 수)
    if key not in dense:
        return None, 0              # 항목이 없으면 데이터 페이지를 읽지 않고 끝난다
    return dense[key], 1


def sparse_lookup(key):
    i = bisect_right([k for k, _ in sparse], key) - 1      # key 이하인 가장 큰 첫 키
    if i < 0:
        return None, 0              # 파일의 가장 작은 키보다 작다
    page = sparse[i][1]
    if key in data[page]:           # 그 페이지 안을 탐색한다
        return (page, data[page].index(key)), 1
    return None, 1


print()
print(" 키   밀집(위치, 읽기)    희소(위치, 읽기)")
for key in LOOKUPS:
    print(f"{key:3d}   {str(dense_lookup(key)):18s}  {sparse_lookup(key)}")

assert sparse_lookup(35) == ((1, 2), 1) == dense_lookup(35)
assert dense_lookup(36) == (None, 0) and sparse_lookup(36) == (None, 1)
assert all(dense_lookup(k)[0] == sparse_lookup(k)[0] for k in range(0, 80))

data_pages = ceil(N_RECORDS / DATA_PER_PAGE)
per_index_page = PAGE_B // ENTRY_B
print()
print(f"{N_RECORDS}건, 데이터 {data_pages}페이지, 인덱스 페이지당 항목 {per_index_page}개")
print(f"  밀집 인덱스: 항목 {N_RECORDS}개 -> {ceil(N_RECORDS / per_index_page)}페이지")
print(f"  희소 인덱스: 항목 {data_pages}개 -> {ceil(data_pages / per_index_page)}페이지")
assert (ceil(N_RECORDS / per_index_page), ceil(data_pages / per_index_page)) == (40, 1)
print("PASS 밀집·희소 인덱스의 검색 결과 일치와 항목 수 비교")
