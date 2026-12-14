from itertools import combinations
edges = [(1,"A","B"),(2,"B","C"),(4,"A","C")]
for selected in combinations(edges,2):
    assert len({v for _,u,w in selected for v in (u,w)}) == 3
    print(selected, "비용", sum(weight for weight,_,_ in selected))
