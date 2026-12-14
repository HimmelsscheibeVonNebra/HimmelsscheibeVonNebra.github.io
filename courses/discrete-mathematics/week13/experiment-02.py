edges = [(1,"A","B"),(2,"B","C"),(4,"A","C")]
left = {"A"}
crossing = sorted(e for e in edges if (e[1] in left) != (e[2] in left))
print("후보", crossing, "최소", crossing[0])
