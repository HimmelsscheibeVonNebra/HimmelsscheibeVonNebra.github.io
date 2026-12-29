# 11주차 · 접근 경로의 비용: 전체 스캔, B+ 트리, 해시 인덱스 (페이지 읽기 횟수 모형)
from math import ceil

N_RECORDS = 1_000_000              # 레코드 수
PAGE_BYTES = 4096                  # 페이지 크기
RECORD_BYTES = 100                 # 레코드 크기 (고정 길이로 가정)
ENTRY_BYTES = 16                   # 인덱스 항목 = 키 8 B + 포인터 8 B (페이지 헤더는 무시)
SELECTIVITIES = [0.00001, 0.0001, 0.001, 0.01, 0.025, 0.05, 0.2]


def btree_levels(n_entries, fanout):
    """리프부터 위로 올라가며 수준별 노드 수를 센다. 모든 노드가 가득 찼다고 가정한다."""
    levels = [ceil(n_entries / fanout)]
    while levels[-1] > 1:
        levels.append(ceil(levels[-1] / fanout))
    return levels


per_page = PAGE_BYTES // RECORD_BYTES
data_pages = ceil(N_RECORDS / per_page)
fanout = PAGE_BYTES // ENTRY_BYTES
levels = btree_levels(N_RECORDS, fanout)
height = len(levels)
print(f"데이터: 페이지당 {per_page}건, {data_pages}페이지")
print(f"B+ 트리: 노드당 {fanout}항목, 수준별 노드 수(리프부터) {levels}, 높이 {height}")

# 기본키 한 건 찾기
scan_avg, scan_worst = data_pages // 2, data_pages
btree_point = height + 1                                  # 루트→리프, 그리고 데이터 페이지 한 번
hash_point = 1 + 1                                        # 버킷 페이지 + 데이터 페이지 (오버플로 없음 가정)
print(f"한 건 찾기: 스캔 평균 {scan_avg} / 최악 {scan_worst}, B+ 트리 {btree_point}, 해시 {hash_point}")

# 범위 검색: 선택도 s 인 조건. 클러스터드면 결과가 이웃한 페이지에 모여 있고, 아니면 건마다 다른 페이지로 본다
print("선택도      결과 건수  전체 스캔  클러스터드  비클러스터드  선택")
choice = {}
for s in SELECTIVITIES:
    matches = round(N_RECORDS * s)
    leaf_pages = ceil(matches / fanout)                   # 리프 연결을 따라 읽는 리프 수
    clustered = (height - 1) + leaf_pages + ceil(matches / per_page)
    unclustered = (height - 1) + leaf_pages + matches
    best = min((data_pages, "전체 스캔"), (unclustered, "비클러스터드 인덱스"))
    choice[s] = best[1]
    print(f"{s:8.5f} {matches:10d} {data_pages:10d} {clustered:10d} {unclustered:12d}  {best[1]}")

# 작은 모형으로 가정을 확인한다: 1000건, 페이지당 10건, 키 100..149 의 범위 검색이 건드리는 데이터 페이지
keys = range(100, 150)
clustered_pages = {k // 10 for k in keys}                 # 키 순서대로 저장
scattered_pages = {(k * 617 % 1000) // 10 for k in keys}   # 키와 무관한 순서로 저장
print(f"작은 모형: 50건이 놓인 페이지 수 — 클러스터드 {len(clustered_pages)}, 흩어진 배치 {len(scattered_pages)}")

assert (per_page, data_pages, fanout) == (40, 25000, 256)
assert levels == [3907, 16, 1] and height == 3 and btree_point == 4
assert choice[0.01] == "비클러스터드 인덱스" and choice[0.025] == "전체 스캔"
assert len(clustered_pages) == 5 and len(scattered_pages) == 48
crossover = next(m for m in range(1, N_RECORDS) if (height - 1) + ceil(m / fanout) + m > data_pages)
print(f"비클러스터드 인덱스가 전체 스캔보다 비싸지는 결과 건수: {crossover}건 (선택도 {crossover / N_RECORDS:.2%})")
assert crossover == 24901
print("PASS 높이 3, 한 건 찾기 4회, 선택도 약 2.5% 에서 전체 스캔이 더 싸진다")
