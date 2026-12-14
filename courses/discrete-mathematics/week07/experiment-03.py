def cost(n):
    return 2*n*n + 9*n

for n in (8, 9, 10):
    print(n, cost(n), 3*n*n, cost(n) <= 3*n*n)
