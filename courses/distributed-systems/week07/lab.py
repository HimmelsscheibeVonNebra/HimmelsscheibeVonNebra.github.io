# 7주차 · 정족수(quorum): N 개의 복제본에 W 개 쓰고 R 개 읽을 때 최신 값을 읽는 경우를 전수 조사한다
from itertools import combinations

N = 5
CONFIGS = [(3, 3), (1, 5), (5, 1), (4, 2), (2, 2), (1, 1), (3, 2)]     # (W, R)

def write(replicas, targets, value):
    """조정자가 지금까지의 최고 버전보다 1 큰 버전을 붙여 targets 에만 쓴다 (단순화: 쓰는 쪽은 하나)."""
    version = max(v for v, _ in replicas) + 1
    for i in targets:
        replicas[i] = (version, value)
    return version

def read(replicas, targets):
    return max(replicas[i] for i in targets)             # 응답 가운데 버전이 가장 높은 것

def stale_reads(n, w, r):
    """쓰기 집합과 읽기 집합의 모든 조합에서, 방금 쓴 값을 못 읽는 경우를 센다."""
    stale = total = 0
    for wset in combinations(range(n), w):
        replicas = [(1, "old")] * n
        latest = write(replicas, wset, "new")
        for rset in combinations(range(n), r):
            total += 1
            stale += read(replicas, rset)[0] < latest
    return stale, total

print(f"N = {N}")
print(" W  R  R+W>N  W+W>N  낡은 읽기/전체   쓰기가 견디는 고장  읽기가 견디는 고장")
table = {}
for w, r in CONFIGS:
    stale, total = stale_reads(N, w, r)
    table[(w, r)] = (stale, total)
    print(f" {w}  {r}   {'예' if r + w > N else '아니오':<4}  {'예' if 2 * w > N else '아니오':<4}   {stale:>4}/{total:<6}       {N - w:>3}             {N - r:>3}")

# 한 번 따라가 보기: W=2, R=2 에서 쓰기는 복제본 0,1 로, 읽기는 3,4 로 간 경우와 1,2 로 간 경우
replicas = [(1, "old")] * N
write(replicas, (0, 1), "new")
miss, hit = read(replicas, (3, 4)), read(replicas, (1, 2))
print("\n복제본:", replicas)
print("복제본 3,4 를 읽음:", miss, "  복제본 1,2 를 읽음:", hit)
for i in (1, 2):                                         # 읽기 복구(read repair): 낡은 복제본에 최신 값을 써 준다
    replicas[i] = max(replicas[i], hit)
print("읽기 복구 뒤:", replicas)

for (w, r), (stale, total) in table.items():
    assert (stale == 0) == (r + w > N)                   # R+W>N 이면 두 집합이 반드시 겹친다
assert table[(2, 2)] == (30, 100) and table[(1, 1)] == (20, 25) and table[(3, 2)] == (10, 100)
assert miss == (1, "old") and hit == (2, "new") and replicas[2] == (2, "new")
print("PASS R+W>N 인 설정에서는 낡은 읽기가 0건, W=2·R=2 에서는 100가지 중 30가지가 낡은 값을 읽는다")
