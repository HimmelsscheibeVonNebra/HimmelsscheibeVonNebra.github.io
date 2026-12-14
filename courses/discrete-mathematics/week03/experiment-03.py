items = [1, 2, 3, 6]
edges = [(a,b) for a in items for b in items if a < b and b % a == 0
         and not any(a < middle < b and middle % a == 0 and b % middle == 0 for middle in items)]
assert (1, 6) not in edges
print("하세 간선:", edges)
