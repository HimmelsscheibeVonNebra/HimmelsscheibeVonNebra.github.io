# 16주차 종합 실습 · Hall 조건 검사, 증가 경로, 매칭의 전수 검사
from itertools import combinations, permutations, product

OPTIONS = {"A": "x", "B": "x", "C": "yz"}                       # 실험 1 · 왼쪽 정점의 이웃
MATCHING, PATH = {("B", "x")}, [("A", "x"), ("B", "x"), ("B", "y")]  # 실험 2 · 판서 예제
EDGES = [("A", "x"), ("B", "x"), ("B", "y"), ("C", "y")]        # 실험 3
JOBS = {"A": "xy", "B": "xz", "C": "yw", "D": "z"}              # 증가 경로를 추적할 그래프


def subsets(items):
    return ["".join(g) for k in range(1, len(items) + 1) for g in combinations(items, k)]


def neighbors(options, group):                                  # N(S): 부분집합의 이웃을 모은다
    return "".join(sorted(set().union(*(options[v] for v in group))))


def augment(options, owner, start):                             # 증가 경로를 찾으면 뒤집고, 못 찾으면 살펴본 왼쪽 집합을 준다
    seen, explored = set(), []

    def visit(u):
        explored.append(u)
        for r in options[u]:
            if r not in seen:
                seen.add(r)
                tail = visit(owner[r]) if r in owner else []    # 이미 배정되었으면 그 짝을 옮겨 본다
                if tail is not None:
                    owner[r] = u                                # 경로 위의 간선 소속을 뒤집는다
                    return [u, r] + tail
        return None

    return visit(start), explored


def matching(options, trace=False):
    owner, stuck = {}, []
    for u in options:
        path, explored = augment(options, owner, u)
        stuck += [] if path else ["".join(sorted(explored))]
        if trace:
            result = "-".join(path) if path else f"경로 없음, S={stuck[-1]} N(S)={neighbors(options, stuck[-1])}"
            print(f"  {u}에서 출발: {result}  → 매칭 {' '.join(sorted(f'{l}-{r}' for r, l in owner.items()))}")
    return owner, stuck


def brute(options, right):                                      # 독립 검산: 오른쪽을 나열하는 모든 방법 중 최대 쌍의 수
    return max(sum(r in options[u] for u, r in zip(options, p)) for p in permutations(right, len(options)))


print("[1] 부분집합마다 이웃의 수를 센다")
for g in subsets(OPTIONS):
    near = neighbors(OPTIONS, g)
    print(f"  S={g:4} N(S)={near:4} {len(near)} ≥ {len(g)}  {'통과' if len(near) >= len(g) else '위반'}")
improved = MATCHING ^ set(PATH)
print("[2] 간선 뒤집기\n  전", sorted(MATCHING), "후", sorted(improved))
assert len(improved) == len(MATCHING) + 1, "크기가 늘지 않았다"
sizes = {n: [m for m in combinations(EDGES, n) if len(set(sum(m, ()))) == 2 * n] for n in range(len(EDGES) + 1)}
best = max(n for n in sizes if sizes[n])
print("[3] 매칭의 수", {n: len(ms) for n, ms in sizes.items()}, "→ 최대 매칭", sizes[best][0])

print("[4] 증가 경로로 배정하기")
assert len(matching(JOBS, trace=True)[0]) == brute(JOBS, neighbors(JOBS, JOBS) + "-" * len(JOBS)), "최대 매칭이 아니다"
print("  실험 1의 그래프")
matching(OPTIONS, trace=True)
full = 0
for options in (dict(zip("ABC", choice)) for choice in product([""] + subsets("xyz"), repeat=3)):
    owner, stuck = matching(options)
    assert len(owner) == brute(options, "xyz"), f"최대가 아니다: {options}"
    assert (len(owner) == 3) == all(len(neighbors(options, s)) >= len(s) for s in subsets("ABC"))
    assert all(len(neighbors(options, s)) < len(s) for s in stuck)
    full += len(owner) == 3
print(f"  3×3 그래프 512개: 왼쪽을 모두 덮는 것 {full}개 = Hall 위반이 없는 것, 크기는 모두 전수 검사와 일치")

print("[5] 거짓 주장 '더 붙일 간선이 없으면 최대 매칭이다'의 반례 찾기 (2×2 그래프)")
graphs = [g for k in range(5) for g in combinations(("Ax", "Ay", "Bx", "By"), k)]
bigger = [g for g in graphs if any(not set(a) & set(b) for a, b in combinations(g, 2))]     # 크기 2인 매칭이 있다
bad = [(g, e) for g in bigger for e in g if all(set(e) & set(f) for f in g)]                # e에 더 붙일 간선이 없다
print(f"  반례 {len(bad)}개. 첫 반례: 간선 {' '.join(bad[0][0])}에서 {bad[0][1]} 하나만 고르면 더 붙일 수 없지만 최대는 2다")
assert (("Ax", "Bx", "By"), "Bx") in bad                    # 판서 예제
print("PASS 증가 경로는 512개 그래프에서 최대 매칭을 찾고, 실패할 때마다 Hall 위반 집합을 준다")
