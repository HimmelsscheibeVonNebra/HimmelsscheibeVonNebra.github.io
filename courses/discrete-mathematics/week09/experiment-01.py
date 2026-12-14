for n in range(8):
    total = sum(range(1, n+1))
    assert total + n + 1 == (n+1)*(n+2)//2
    print(n, total)
