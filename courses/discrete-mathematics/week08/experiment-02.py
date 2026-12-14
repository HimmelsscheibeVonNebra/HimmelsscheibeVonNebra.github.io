def cost(n, branches, linear):
    if n == 1:
        return 1
    return branches * cost(n // 2, branches, linear) + (n if linear else 1)

for n in (4, 8, 16):
    print(n, cost(n, 2, True), cost(n, 2, False), cost(n, 1, True))
