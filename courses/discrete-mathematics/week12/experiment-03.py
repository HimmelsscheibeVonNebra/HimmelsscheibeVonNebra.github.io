edges = {("A","B"),("A","C"),("B","D"),("C","D"),("D","A")}
for route in ("ABDA","ABCA","ABD"):
    closed = route[0] == route[-1]
    valid = closed and all(e in edges for e in zip(route,route[1:]))
    print(route, valid)
