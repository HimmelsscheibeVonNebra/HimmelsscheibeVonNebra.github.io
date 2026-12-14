from random import Random
rng = Random(42)
n = 20
for trials in (20, 200, 2000):
    total = 0
    for _ in range(trials):
        sequence = rng.sample(range(n), n)
        maximum = -1
        for value in sequence:
            if value > maximum:
                total += 1
                maximum = value
    print(trials, round(total / trials, 3), "이론", round(sum(1 / i for i in range(1, n+1)), 3))
