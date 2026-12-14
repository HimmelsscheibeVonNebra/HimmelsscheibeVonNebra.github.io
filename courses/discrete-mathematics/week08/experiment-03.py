def comparisons(n):
    return 0 if n == 0 else 1 + comparisons(n // 2)

for n in (0, 1, 7, 8, 15, 16):
    assert comparisons(n) == n.bit_length()
    print(n, comparisons(n))
