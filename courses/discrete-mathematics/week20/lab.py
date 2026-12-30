# 20주차 종합 실습 · 정점 커버의 정확해, 두 끝을 넣는 근사, 탐욕 규칙의 반례
from collections import Counter
from itertools import combinations

STAR = [(0, 1), (0, 2), (0, 3), (0, 4)]                         # 실험 1, 2 · 판서 예제
CASES = {"별": [(0, 1), (0, 2), (0, 3)], "경로": [(0, 1), (1, 2), (2, 3)], "삼각형": [(0, 1), (1, 2), (2, 0)]}  # 실험 3
CLAIM_N = 5                                                     # 전수 검사와 반례 찾기의 정점 수


def is_cover(edges, c):
    return all(u in c or v in c for u, v in edges)


def exact(edges, vertices, trace=False):                        # 크기 0부터 모든 부분집합을 검사
    for k in range(len(vertices) + 1):
        tried = 0
        for c in combinations(vertices, k):
            tried += 1
            if is_cover(edges, c):
                if trace:
                    print(f"  크기 {k}: {tried}번째 후보 {c}가 커버")
                return c
        if trace:
            print(f"  크기 {k}: 후보 {tried}개 모두 실패")


def both_ends(edges, trace=False):                              # 덮이지 않은 간선의 양 끝을 넣는다
    cover, selected = [], []
    for u, v in edges:
        free = u not in cover and v not in cover
        if free:
            selected.append((u, v))
            cover += [u, v]
        if trace:
            print(f"  간선 {u}-{v}: {'선택' if free else '이미 덮임'}  커버 {cover}  하한 {len(selected)}")
    return cover, selected


def max_degree(edges):                                          # 남은 간선에 가장 많이 닿는 정점을 하나씩 넣는다
    cover, left = [], list(edges)
    while left:
        degree = Counter(sorted(v for e in left for v in e))
        cover.append(max(degree, key=degree.get))               # 동률이면 번호가 작은 정점
        left = [e for e in left if cover[-1] not in e]
    return cover


print("[1] 별 그래프의 정확해")
assert exact(STAR, range(5), trace=True) == (0,)
print("[2] 별 그래프의 근사해와 하한")
cover, selected = both_ends(STAR, trace=True)
assert is_cover(STAR, cover) and len(cover) == 2 * len(selected)

print("[3] 비교\n  그래프  하한  정확해  근사해  비율")
for name, edges in CASES.items():
    vertices = sorted({v for e in edges for v in e})
    best, (cover, selected) = len(exact(edges, vertices)), both_ends(edges)
    print(f"  {name:4}  {len(selected):3d} {best:6d} {len(cover):7d} {len(cover) / best:7.2f}")
    assert len(selected) <= best <= len(cover) <= 2 * best, f"{name}: 두 배 보장이 깨졌다"

print(f"[4] 정점 {CLAIM_N}개인 그래프 전부에서 하한 ≤ 정확해 ≤ 근사해 ≤ 2×정확해")
pairs, ratios, wrong = list(combinations(range(CLAIM_N), 2)), Counter(), []
for g in (g for k in range(len(pairs) + 1) for g in combinations(pairs, k)):
    best, (cover, selected) = len(exact(g, range(CLAIM_N))), both_ends(g)
    assert is_cover(g, cover) and len(selected) <= best <= len(cover) <= 2 * best
    ratios[f"{len(cover)}/{best}"] += 1
    greedy = max_degree(g)
    assert is_cover(g, greedy)
    if len(greedy) > best:
        wrong.append((g, greedy))
for ratio, count in sorted(ratios.items()):
    print(f"  근사해/정확해 = {ratio}: {count:3d}개{'  (비율을 정의하지 않는다)' if ratio == '0/0' else ''}")
assert sum(ratios.values()) == 2 ** len(pairs)

print(f"[5] 거짓 주장 '차수가 가장 큰 정점을 계속 고르면 최적이다'의 반례 {len(wrong)}개")
assert wrong, "이 크기에는 반례가 없다. 주장이 참이라는 증명은 아니다"
g, greedy = wrong[0]
print(f"  첫 반례: 간선 {list(g)}")
print(f"  탐욕 {greedy} 크기 {len(greedy)}, 정확해 {list(exact(g, range(CLAIM_N)))}")
print(f"PASS 그래프 {2 ** len(pairs)}개에서 두 배 보장을 확인하고, 최대 차수 규칙의 반례를 찾았다")
