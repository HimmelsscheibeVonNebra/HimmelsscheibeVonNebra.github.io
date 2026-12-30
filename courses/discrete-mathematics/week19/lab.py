# 19주차 종합 실습 · 증명서 검사, 독립 집합과 정점 커버의 환원, 결정에서 탐색으로
from itertools import combinations
from math import comb

N, EDGES = 4, [(0, 1), (1, 2), (2, 3)]                          # 실험 1, 2 · 경로 0-1-2-3
CANDIDATES = ({0, 2}, {1, 2})                                   # 실험 1 · 검사할 증명서
K = 2                                                           # 찾을 독립 집합의 크기 (적어도)
SIZES = (8, 16, 32)                                             # 실험 3


def conflicts(edges, s):                                        # 독립 집합 검사: 두 끝이 모두 s에 든 간선
    return [e for e in edges if e[0] in s and e[1] in s]


def uncovered(edges, c):                                        # 정점 커버 검사: 두 끝이 모두 c 밖인 간선
    return [e for e in edges if e[0] not in c and e[1] not in c]


def has_independent(vertices, edges, k):                        # 결정 문제: (예/아니요, 살펴본 후보 수)
    looked = 0
    for s in (s for size in range(k, len(vertices) + 1) for s in combinations(vertices, size)):
        looked += 1
        if not conflicts(edges, s):
            return True, looked
    return False, looked


def has_cover(vertices, edges, k):
    return any(not uncovered(edges, c) for size in range(k + 1) for c in combinations(vertices, size))


def has_clique(vertices, edges, k):
    return any(all(p in edges for p in combinations(s, 2)) for size in range(k, len(vertices) + 1)
               for s in combinations(vertices, size))


print("[1] 후보 하나를 검사하는 데는 간선을 한 번 훑으면 된다")
for s in CANDIDATES:
    print(f"  {sorted(s)} 간선 {len(EDGES)}개 확인 → 두 끝이 모두 든 간선 {conflicts(EDGES, s) or '없음, 독립'}")

print("[2] S가 독립 ⇔ 여집합이 커버")
for size in range(N + 1):
    for s in combinations(range(N), size):
        rest = sorted(set(range(N)) - set(s))
        independent, cover = not conflicts(EDGES, s), not uncovered(EDGES, rest)
        assert independent == cover
        if size == 2:
            print(f"  S={list(s)} 독립 {independent!s:5}  여집합 {rest} 커버 {cover}")
print(f"  부분집합 {2 ** N}개 모두 일치")

print("[3] 후보의 수와 후보 하나의 검사 비용")
for n in SIZES:
    print(f"  n={n:2d}  k=4 후보 {comb(n, 4):5d}  k=n/2 후보 {comb(n, n // 2):9d}  간선은 많아야 {comb(n, 2)}")

print(f"[4] 예·아니요 답만으로 크기 {K} 이상인 독립 집합 찾기")
yes, looked = has_independent(range(N), EDGES, K)
print(f"  정점 전체: {'예' if yes else '아니요'} (후보 {looked}개)")
assert yes, "'아니요'이므로 찾을 해가 없다"
kept = list(range(N))
for v in range(N):
    yes, looked = has_independent(trial := [u for u in kept if u != v], EDGES, K)
    kept = trial if yes else kept
    print(f"  정점 {v} 없이: {'예 → 지운다' if yes else '아니요 → 남긴다'} (후보 {looked}개)  남은 정점 {kept}")
assert len(kept) == K and not conflicts(EDGES, kept)

print("[5] 정점 4개 이하 그래프 전부에서 환원을 검사하고, 목표값을 바꾸지 않은 거짓 환원의 반례를 찾기")
checked, wrong = 0, []
for n, pairs in ((n, list(combinations(range(n), 2))) for n in range(1, 5)):
    for g in (g for size in range(len(pairs) + 1) for g in combinations(pairs, size)):
        flipped = [p for p in pairs if p not in g]
        for k in range(1, n + 1):
            answer = has_independent(range(n), g, k)[0]
            assert answer == has_cover(range(n), g, n - k) == has_clique(range(n), flipped, k)
            checked += 1
            wrong += [(n, g, k, answer)] if answer != has_cover(range(n), g, k) else []
print(f"  질문 {checked}개에서 독립 집합 k = 커버 n-k = 뒤집은 그래프의 클릭 k")
n, g, k, answer = wrong[0]
print(f"  거짓 주장 '커버의 목표도 k 그대로 둔다'의 반례 {len(wrong)}개. 첫 반례: n={n}, 간선 {list(g)}, k={k}")
print(f"    크기 {k} 이상 독립 집합 {answer}, 크기 {k} 이하 커버 {not answer}, 크기 {n - k} 이하 커버 {has_cover(range(n), g, n - k)}")
print("PASS 환원은 목표값을 n-k로 바꿀 때 예와 아니요를 모두 보존한다")
