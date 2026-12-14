matching = {("B","x")}
path_edges = {("A","x"),("B","x"),("B","y")}
improved = matching ^ path_edges
assert len(improved) == len(matching)+1
print("전", sorted(matching), "후", sorted(improved))
