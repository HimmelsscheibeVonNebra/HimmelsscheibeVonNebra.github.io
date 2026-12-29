# 13주차 · 외부 정렬: 초기 런 만들기와 다중 경로 병합의 패스
from math import ceil

PAGE_RECS = 2                       # 페이지당 레코드 수
N_PAGES = 24                        # 파일 크기 (페이지)
B = 3                               # 버퍼 페이지 수: 병합 때 입력 B-1개 + 출력 1개
N = N_PAGES * PAGE_RECS
DATA = [(i * 29 + 7) % N for i in range(N)]     # 0..47 이 한 번씩 섞여 나오는 키 (29와 48은 서로소)


def merge(runs):                    # 각 런의 현재 값 가운데 가장 작은 것을 내보낸다
    heads, out = [0] * len(runs), []
    while True:
        live = [i for i in range(len(runs)) if heads[i] < len(runs[i])]
        if not live:
            return out
        i = min(live, key=lambda r: runs[r][heads[r]])
        out.append(runs[i][heads[i]])
        heads[i] += 1               # 내보낸 런에서 다음 값을 가져온다


def pages(run):
    return ceil(len(run) / PAGE_RECS)


assert merge([[1, 4, 7], [2, 3, 8]]) == [1, 2, 3, 4, 7, 8]

# 패스 0: 버퍼 B페이지만큼 읽어 정렬한 뒤 런으로 쓴다
chunk = B * PAGE_RECS
runs = [sorted(DATA[i:i + chunk]) for i in range(0, N, chunk)]
io = 2 * N_PAGES
print(f"파일 {N_PAGES}페이지, 버퍼 {B}페이지 -> 한 번에 {B - 1}개 런 병합")
print(f"패스 0: 런 {len(runs):2d}개, 런 길이(페이지) {pages(runs[0])}, 누적 I/O {io}")
print("  첫 런:", runs[0], " 둘째 런:", runs[1])
assert len(runs) == ceil(N_PAGES / B) == 8

passes = 0
while len(runs) > 1:                # 패스마다 B-1개씩 묶어 병합한다
    runs = [merge(runs[i:i + B - 1]) for i in range(0, len(runs), B - 1)]
    passes += 1
    io += 2 * N_PAGES               # 파일 전체를 한 번 읽고 한 번 쓴다
    print(f"패스 {passes}: 런 {len(runs):2d}개, 런 길이(페이지) {pages(runs[0])}, 누적 I/O {io}")

assert runs[0] == sorted(DATA) and passes == 3 and io == 192


def run_counts(n_runs, fan_in):     # 병합 패스마다 남는 런의 수
    counts = [n_runs]
    while counts[-1] > 1:
        counts.append(ceil(counts[-1] / fan_in))
    return counts


print()
print("런 수의 변화만 계산한 예")
print("  100페이지, 버퍼 10페이지:", run_counts(ceil(100 / 10), 9))
print("  100페이지, 버퍼 11페이지:", run_counts(ceil(100 / 11), 10))
print("  초기 런 25개, 5방향 병합:", run_counts(25, 5))
assert run_counts(25, 5) == [25, 5, 1] and run_counts(10, 10) == [10, 1]
print("PASS 초기 런 8개를 3번의 병합 패스로 정렬")
