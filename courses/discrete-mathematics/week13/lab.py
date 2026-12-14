# %% 1단계 · 간선 제거의 효과
edges = {("A","B"),("B","C"),("A","C")}
for removed in (set(), {("A","C")}, {("A","C"),("B","C")}):
    current = edges-removed
    print(sorted(current), "간선 수", len(current))

# %% 2단계 · 절단을 건너는 간선
edges = [(1,"A","B"),(2,"B","C"),(4,"A","C")]
left = {"A"}
crossing = sorted(e for e in edges if (e[1] in left) != (e[2] in left))
print("후보", crossing, "최소", crossing[0])

# %% 3단계 · 작은 그래프에서 최적성 확인
from itertools import combinations
edges = [(1,"A","B"),(2,"B","C"),(4,"A","C")]
for selected in combinations(edges,2):
    assert len({v for _,u,w in selected for v in (u,w)}) == 3
    print(selected, "비용", sum(weight for weight,_,_ in selected))
