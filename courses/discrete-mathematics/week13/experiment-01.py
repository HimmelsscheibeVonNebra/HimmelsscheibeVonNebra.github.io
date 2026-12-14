edges = {("A","B"),("B","C"),("A","C")}
for removed in (set(), {("A","C")}, {("A","C"),("B","C")}):
    current = edges-removed
    print(sorted(current), "간선 수", len(current))
