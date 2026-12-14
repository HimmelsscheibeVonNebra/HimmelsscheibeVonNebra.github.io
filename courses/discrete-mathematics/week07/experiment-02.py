from math import log2
for n in (8, 64, 1024):
    print(n, "n log n 배율", round(2 * log2(2*n) / log2(n), 3), "n² 배율", 4)
