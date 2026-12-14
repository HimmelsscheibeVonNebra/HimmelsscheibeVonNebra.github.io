# %% 1단계 · Hall 위반 탐색
from itertools import combinations
options = {"A":{"x"},"B":{"x"},"C":{"y","z"}}
for size in range(1,len(options)+1):
    for vertices in combinations(options,size):
        neighbors = set.union(*(options[v] for v in vertices))
        if len(neighbors)<size:
            print("위반", vertices, neighbors)

# %% 2단계 · 매칭 간선 뒤집기
matching = {("B","x")}
path_edges = {("A","x"),("B","x"),("B","y")}
improved = matching ^ path_edges
assert len(improved) == len(matching)+1
print("전", sorted(matching), "후", sorted(improved))

# %% 3단계 · 완전탐색으로 결과 검산
from itertools import combinations
edges = [("A","x"),("B","x"),("B","y"),("C","y")]
candidates = [m for n in range(len(edges)+1) for m in combinations(edges,n)
              if len({a for a,b in m}) == len({b for a,b in m}) == n]
print("최대 매칭", max(candidates,key=len))
