# 10주차: CFL 펌핑 게임, 교집합에 닫혀 있지 않음, 문법의 공집합 판정.
from itertools import product

MAX_P = 5


def abc(w):               # L = { a^n b^n c^n | n ≥ 0 } — 문맥 자유 언어가 아니다
    n = len(w) // 3
    return w == "a" * n + "b" * n + "c" * n


def ab_any_c(w):          # A = { a^n b^n c^m } — CFL
    body = w.rstrip("c")
    n = len(body) // 2
    return body == "a" * n + "b" * n


def a_any_bc(w):          # B = { a^m b^n c^n } — CFL
    body = w.lstrip("a")
    n = len(body) // 2
    return body == "b" * n + "c" * n


def splits(s, p):
    """|vxy| ≤ p, |vy| ≥ 1 을 만족하는 모든 분해 s = uvxyz."""
    n = len(s)
    for i in range(n + 1):
        for l in range(i, min(i + p, n) + 1):            # vxy = s[i:l]
            for j in range(i, l + 1):
                for k in range(j, l + 1):
                    if (j - i) + (l - k) >= 1:
                        yield s[:i], s[i:j], s[j:k], s[k:l], s[l:]


def generating(grammar):
    """단말 문자열을 만들 수 있는 비단말을 고정점까지 표시한다."""
    marked = set()
    while True:
        new = {head for head, bodies in grammar.items() if head not in marked
               and any(all(c in marked or c not in grammar for c in body) for body in bodies)}
        if not new:
            return marked
        marked |= new


print(" p  s = a^p b^p c^p     분해 수  i=0 또는 2 로 깨진 분해")
for p in range(1, MAX_P + 1):
    s = "a" * p + "b" * p + "c" * p
    total = broken = 0
    for u, v, x, y, z in splits(s, p):
        total += 1
        broken += not (abc(u + x + z) and abc(u + v * 2 + x + y * 2 + z))
    print(f"{p:>2}  {s:<18} {total:>6} {broken:>10}")
    assert total == broken                               # 상대가 고를 수 있는 분해가 모두 깨진다

words = ["".join(t) for k in range(8) for t in product("abc", repeat=k)]
inter = [w for w in words if ab_any_c(w) and a_any_bc(w)]
print("A ∩ B (길이 7 이하):", [w or "ε" for w in inter])
assert inter == [w for w in words if abc(w)] and len(inter) == 3

G_OK = {"S": ["AB", "C"], "A": ["aA"], "B": ["b"], "C": ["cC", "c"]}
G_EMPTY = {"S": ["AB"], "A": ["aA"], "B": ["b"]}
for name, g in [("G_OK", G_OK), ("G_EMPTY", G_EMPTY)]:
    gen = generating(g)
    print(f"{name}: 생성 가능한 비단말 {sorted(gen)} → L(G) 는", "공집합이 아니다" if "S" in gen else "공집합이다")
assert generating(G_OK) == {"B", "C", "S"} and "S" not in generating(G_EMPTY)
print(f"PASS p = 1..{MAX_P} 에서 a^p b^p c^p 의 모든 분해가 깨지고, A ∩ B = {{a^n b^n c^n}} (문자열 {len(words)}개)")
