# 14주차 · 외부 정렬의 I/O 비용, 중복 키, 버퍼 크기, 병합 우선순위, 활용
import heapq
from math import ceil

N_PAGES = 100                       # 파일 크기 (페이지)
BUFFERS = [3, 5, 11, 101]           # 비교할 버퍼 페이지 수
RUNS = [[(1, "a"), (4, "b"), (7, "c")],         # (키, 원래 순서를 알려 주는 표시)
        [(1, "d"), (4, "e"), (8, "f")],
        [(2, "g"), (4, "h"), (9, "i")]]


def sort_cost(n, b):                # 단순 모델: 패스마다 n페이지를 읽고 n페이지를 쓴다
    runs, merges = ceil(n / b), 0
    while runs > 1:
        runs, merges = ceil(runs / (b - 1)), merges + 1
    return ceil(n / b), merges, 2 * n * (1 + merges)


print("버퍼  초기 런  병합 패스  총 I/O")
for b in BUFFERS:
    print(f"{b:4d} {sort_cost(N_PAGES, b)[0]:7d} {sort_cost(N_PAGES, b)[1]:9d} {sort_cost(N_PAGES, b)[2]:8d}")
assert sort_cost(100, 11) == (10, 1, 400) and sort_cost(100, 3) == (34, 6, 1400)


class Counted:                      # 키 비교 횟수를 세는 래퍼
    count = 0

    def __init__(self, key, run):
        self.key, self.run = key, run

    def __lt__(self, other):        # 키가 같으면 앞선 런이 먼저 -> 원래 순서를 지킨다
        Counted.count += 1
        return (self.key, self.run) < (other.key, other.run)


def merge_heap(runs):               # 우선순위 큐에 런마다 현재 후보 하나씩만 둔다
    heap = [(Counted(run[0][0], r), r, 0) for r, run in enumerate(runs)]
    heapq.heapify(heap)
    out = []
    while heap:
        _, r, i = heapq.heappop(heap)
        out.append(runs[r][i])
        if i + 1 < len(runs[r]):
            heapq.heappush(heap, (Counted(runs[r][i + 1][0], r), r, i + 1))
    return out


merged = merge_heap(RUNS)
print()
print("병합 결과:", " ".join(f"{k}{tag}" for k, tag in merged))
assert [tag for k, tag in merged if k == 4] == ["b", "e", "h"]      # 같은 키의 원래 순서 유지
assert [k for k, _ in merged] == sorted(k for run in RUNS for k, _ in run)

print("런 수  항목 수  선형 탐색 비교(최대)  우선순위 큐 비교")
for k in (2, 8, 32):
    runs = [[(v, "") for v in range(r, 256, k)] for r in range(k)]   # 256개 키를 k개 런으로
    Counted.count = 0
    assert [key for key, _ in merge_heap(runs)] == list(range(256))
    print(f"{k:4d} {256:8d} {256 * (k - 1):14d} {Counted.count:18d}")

# 활용: 정렬된 결과에서는 같은 키가 이웃하므로 한 번 훑어 중복을 없앤다
keys = [k for k, _ in merged]
distinct = [k for i, k in enumerate(keys) if i == 0 or keys[i - 1] != k]
print("중복 제거:", keys, "->", distinct)
assert distinct == [1, 2, 4, 7, 8, 9]
print("PASS 버퍼 크기별 정렬 비용과 안정적인 우선순위 큐 병합")
