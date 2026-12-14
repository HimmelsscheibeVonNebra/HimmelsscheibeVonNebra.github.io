# %% 1단계 · 순서가 유일한가
from itertools import permutations
edges = [("A","B"),("A","C"),("B","D"),("C","D")]
orders = [order for order in permutations("ABCD")
          if all(order.index(u)<order.index(v) for u,v in edges)]
print(orders)

# %% 2단계 · 진입차수 제거
from graphlib import TopologicalSorter
predecessors = {"A":set(),"B":{"A"},"C":{"A"},"D":{"B","C"}}
order = list(TopologicalSorter(predecessors).static_order())
assert all(order.index(u)<order.index(v) for v, parents in predecessors.items() for u in parents)
print(order)

# %% 3단계 · 순환을 증명서로 검증
edges = {("A","B"),("A","C"),("B","D"),("C","D"),("D","A")}
for route in ("ABDA","ABCA","ABD"):
    closed = route[0] == route[-1]
    valid = closed and all(e in edges for e in zip(route,route[1:]))
    print(route, valid)
