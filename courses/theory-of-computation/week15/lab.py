# 15주차: 3SAT ≤p 독립 집합 환원을 작은 식에서 양방향으로 확인한다.
from itertools import combinations, product

# 3CNF: 절마다 리터럴 3개. k 는 x_k, -k 는 ¬x_k.
PHI_SAT = [(1, 2, 3), (-1, -2, 3), (1, -2, -3), (-1, 2, -3)]
PHI_UNSAT = [tuple(s * v for s, v in zip(signs, (1, 2, 3))) for signs in product((1, -1), repeat=3)]


def reduce_to_graph(phi):
    """f(φ) = (G, k): 절마다 삼각형, 서로 모순인 리터럴(x 와 ¬x) 사이에 간선, k = 절의 수."""
    nodes = [(c, i) for c in range(len(phi)) for i in range(3)]
    lit = lambda v: phi[v[0]][v[1]]
    edges = {frozenset((u, v)) for u, v in combinations(nodes, 2)
             if u[0] == v[0] or lit(u) == -lit(v)}
    return nodes, edges, len(phi)


def independent_set(nodes, edges, k):
    """크기 k 인 독립 집합을 되추적으로 찾는다 (없으면 None)."""
    def search(chosen, rest):
        if len(chosen) == k:
            return chosen
        for idx, v in enumerate(rest):
            if len(chosen) + len(rest) - idx < k:
                return None
            if all(frozenset((u, v)) not in edges for u in chosen):
                found = search(chosen + [v], rest[idx + 1:])
                if found:
                    return found
        return None
    return search([], nodes)


def satisfiable(phi):
    n = max(abs(l) for c in phi for l in c)
    for bits in product([False, True], repeat=n):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in phi):
            return bits
    return None


print("식        변수  절  정점  간선  k  만족 가능  크기 k 독립 집합")
for name, phi in [("PHI_SAT", PHI_SAT), ("PHI_UNSAT", PHI_UNSAT), ("절 2개", PHI_SAT[:2])]:
    nodes, edges, k = reduce_to_graph(phi)
    chosen, model = independent_set(nodes, edges, k), satisfiable(phi)
    print(f"{name:<9} {3:>4} {len(phi):>3} {len(nodes):>5} {len(edges):>5} {k:>2}  "
          f"{'예' if model else '아니오':<8} {'있다' if chosen else '없다'}")
    assert (model is not None) == (chosen is not None)          # φ ∈ 3SAT ⇔ f(φ) ∈ INDEPENDENT-SET
    assert len(nodes) == 3 * len(phi)                           # 출력 크기는 입력에 대해 다항식
    if chosen:                                                  # 독립 집합 → 만족하는 배정 복원
        lits = {phi[c][i] for c, i in chosen}
        assert not any(-l in lits for l in lits)
        back = [v in lits for v in (1, 2, 3)]                   # 선택되지 않은 변수는 거짓으로 둔다
        assert all(any(back[abs(l) - 1] == (l > 0) for l in c) for c in phi)
        print(f"   독립 집합 {chosen} → 리터럴 {sorted(lits, key=abs)} → x1..x3 = {back}")

nodes, edges, k = reduce_to_graph(PHI_SAT)
cover = [v for v in nodes if v not in independent_set(nodes, edges, k)]
assert all(e & set(cover) for e in edges) and len(cover) == len(nodes) - k
print(f"여집합은 크기 {len(cover)} 인 정점 덮개다 (|V| − k = {len(nodes)} − {k})")
print(f"PASS 식 3개에서 '만족 가능 ⇔ 크기 k 독립 집합 존재' 확인, PHI_UNSAT 그래프는 정점 {3 * len(PHI_UNSAT)}개")
