# 6주차: 펌핑 보조정리를 "게임"으로 본다. 길이가 제한된 범위에서만 확인하므로 증명은 아니다.
from itertools import product

SIGMA = "01"
MAX_P = 6                 # 상대가 고를 수 있는 펌핑 길이 p 의 범위
PUMPS = (0, 2, 3)         # 우리가 시도할 i (i = 1 은 원래 문자열)


def zeros_ones(w):        # L1 = { 0^n 1^n | n ≥ 0 }
    n = len(w) // 2
    return w == "0" * n + "1" * n


def palindrome(w):        # L2 = { w | w = w^R }
    return w == w[::-1]


def balanced(w):          # L3 = { w | 0 과 1 의 개수가 같다 }
    return w.count("0") == w.count("1")


def even_zeros(w):        # L4 = { w | 0 이 짝수 개 } — 정규 언어
    return w.count("0") % 2 == 0


def splits(s, p):
    """|xy| ≤ p, |y| ≥ 1 을 만족하는 모든 분해 s = xyz."""
    for i in range(p + 1):
        for j in range(i + 1, min(p, len(s)) + 1):
            yield s[:i], s[i:j], s[j:]


def surviving_split(member, s, p, pumps):
    """모든 i 에서 xy^i z 가 언어에 남는 분해를 하나 찾는다. 없으면 None (우리의 승리)."""
    for x, y, z in splits(s, p):
        if all(member(x + y * i + z) for i in pumps):
            return x, y, z
    return None


print(" p  s = 0^p 1^p     분해 수  펌핑으로 깨진 분해")
for p in range(1, MAX_P + 1):
    s = "0" * p + "1" * p
    count = len(list(splits(s, p)))
    broken = sum(1 for x, y, z in splits(s, p) if any(not zeros_ones(x + y * i + z) for i in PUMPS))
    print(f"{p:>2}  {s:<14} {count:>6} {broken:>10}")
    assert count == broken == p * (p + 1) // 2 and surviving_split(zeros_ones, s, p, PUMPS) is None
    assert surviving_split(palindrome, "0" * p + "1" + "0" * p, p, PUMPS) is None
    assert surviving_split(balanced, "0" * p + "1" * p, p, PUMPS) is None

# 문자열을 잘못 고르면 상대가 살아남는다: (01)^p 는 L3 에 있지만 y = 01 로 펌핑된다.
bad = surviving_split(balanced, "01" * 3, 3, PUMPS)
print("L3 에서 s = 010101, p = 3 일 때 살아남는 분해:", bad)
assert bad == ("", "01", "0101")

# 정규 언어 L4 는 p = 2 (DFA 상태 수) 로 보조정리의 결론을 만족한다 (길이 8 이하, i ≤ 4 에서 확인).
words = [w for k in range(2, 9) for w in map("".join, product(SIGMA, repeat=k)) if even_zeros(w)]
found = {w: surviving_split(even_zeros, w, 2, range(5)) for w in words}
assert all(found.values())
for w in ["00", "0110", "1001"]:
    print(f"L4 의 {w}: x, y, z = {found[w]}")
print(f"PASS p = 1..{MAX_P} 에서 세 비정규 언어의 모든 분해가 깨지고, L4 의 문자열 {len(words)}개는 펌핑된다")
