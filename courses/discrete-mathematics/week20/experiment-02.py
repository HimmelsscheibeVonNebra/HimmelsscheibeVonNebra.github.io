edges=[{0,1},{0,2},{0,3},{0,4}]
cover=set()
selected=[]
for edge in edges:
    if not edge & cover:
        selected.append(edge)
        cover.update(edge)
assert all(edge & cover for edge in edges)
print("근사해",sorted(cover),"선택 간선 하한",len(selected))
