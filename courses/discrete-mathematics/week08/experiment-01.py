n = 8
depth = n.bit_length() - 1
levels = [(2**i, n // 2**i, n) for i in range(depth)]
print("문제 수, 문제 크기, 레벨 비용:", levels)
print("잎 포함", sum(row[2] for row in levels) + n)
