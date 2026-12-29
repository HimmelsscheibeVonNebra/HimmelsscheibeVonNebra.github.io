# 1주차: 알파벳·문자열·언어를 길이 제한 안에서 직접 만들어 세어 본다.
from itertools import product

SIGMA = "01"          # 알파벳
N = 4                 # 살펴볼 최대 길이
A = {"01", "1"}       # 스타를 씌울 언어
B = {"0", "01"}       # 접합 예제용
C = {"", "1"}


def strings(n):
    """길이 n 이하의 모든 문자열을 길이 우선 사전순(shortlex)으로 만든다."""
    return ["".join(p) for k in range(n + 1) for p in product(SIGMA, repeat=k)]


def concat(X, Y):
    return {x + y for x in X for y in Y}


def star(X, n):
    """X* 가운데 길이 n 이하인 문자열. X^0 = {ε} 에서 시작해 X 를 계속 붙인다."""
    result, frontier = {""}, {""}
    while frontier:
        frontier = {w for w in concat(frontier, X) if len(w) <= n} - result
        result |= frontier
    return result


def show(w):
    return w if w else "ε"


words = strings(N)
print("길이  개수  누적")
total = 0
for k in range(N + 1):
    count = sum(1 for w in words if len(w) == k)
    total += count
    print(f"{k:>4} {count:>5} {total:>5}")
    assert count == len(SIGMA) ** k and total == 2 ** (k + 1) - 1   # 귀납법으로 증명할 식

BC = concat(B, C)
print("B·C =", sorted(map(show, BC), key=lambda w: (len(w), w)), "크기", len(BC))
assert len(BC) == 3 < len(B) * len(C)        # 01 이 두 가지 방법으로 만들어진다

a_star = star(A, N)
print(f"A* (길이 {N} 이하) =", [show(w) for w in words if w in a_star])
# 주장: w ∈ A*  ⇔  w 안의 모든 0 바로 뒤에 1 이 온다
assert all((w in a_star) == (set(w) <= set("01") and "00" not in w and not w.endswith("0")) for w in words)
assert star(set(), N) == {""}                # ∅* = {ε}
assert all((x + y)[::-1] == y[::-1] + x[::-1] for x in words for y in words)   # (xy)^R = y^R x^R
by_length = [sum(1 for w in a_star if len(w) == k) for k in range(N + 1)]
print("A* 의 길이별 개수:", by_length)
assert by_length[:5] == [1, 1, 2, 3, 5]
print(f"PASS 길이 {N} 이하 문자열 {len(words)}개, |B·C|={len(BC)}, A* 원소 {len(a_star)}개")
