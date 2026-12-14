from itertools import product
functions = list(product(range(3), repeat=2))
print("전체", len(functions), "단사", sum(len(set(f)) == len(f) for f in functions),
      "전사", sum(len(set(f)) == 3 for f in functions))
