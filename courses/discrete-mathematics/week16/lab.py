def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from graphlib import TopologicalSorter, CycleError
dependencies = {'A': set(), 'B': {'A'}, 'C': {'A'}, 'D': {'B', 'C'}}
order = list(TopologicalSorter(dependencies).static_order())
check(all(order.index(parent) < order.index(node) for node, parents in dependencies.items() for parent in parents), True)
dependencies['A'] = {'D'}
try:
    list(TopologicalSorter(dependencies).static_order())
except CycleError:
    check(True, True)
else:
    check(False, True)
