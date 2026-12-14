from graphlib import TopologicalSorter
predecessors = {"A":set(),"B":{"A"},"C":{"A"},"D":{"B","C"}}
order = list(TopologicalSorter(predecessors).static_order())
assert all(order.index(u)<order.index(v) for v, parents in predecessors.items() for u in parents)
print(order)
