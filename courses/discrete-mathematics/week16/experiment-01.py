from itertools import combinations
options = {"A":{"x"},"B":{"x"},"C":{"y","z"}}
for size in range(1,len(options)+1):
    for vertices in combinations(options,size):
        neighbors = set.union(*(options[v] for v in vertices))
        if len(neighbors)<size:
            print("위반", vertices, neighbors)
