from itertools import combinations
edges = [("A","x"),("B","x"),("B","y"),("C","y")]
candidates = [m for n in range(len(edges)+1) for m in combinations(edges,n)
              if len({a for a,b in m}) == len({b for a,b in m}) == n]
print("최대 매칭", max(candidates,key=len))
