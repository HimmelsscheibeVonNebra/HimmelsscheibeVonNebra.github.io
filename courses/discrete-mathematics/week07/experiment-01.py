for n in (4, 8, 16, 32):
    count = sum(1 for i in range(n) for j in range(i))
    assert count == n * (n-1) // 2
    print(n, count, round(count / n**2, 3))
