# 8주차: 촘스키 정규형 문법과 CYK 표. 칸마다 "그 부분 문자열을 만드는 비단말과 파스 트리 수"를 채운다.
from itertools import product

# 규칙 = (좌변, 우변).  우변은 단말 하나이거나 비단말 두 개(튜플).
ANBN = [("S", ("A", "B")), ("S", ("A", "T")), ("T", ("S", "B")), ("A", "a"), ("B", "b")]
#   원래 문법 S → aSb | ab 를 CNF 로 바꾼 것
EXPR = [("E", ("E", "P")), ("E", ("E", "M")), ("P", ("Q", "E")), ("M", ("R", "E")),
        ("E", "a"), ("Q", "+"), ("R", "*")]
#   7주차의 모호한 문법 E → E+E | E*E | a 를 CNF 로 바꾼 것
WORD = "aabb"


def cyk(rules, w):
    """table[i][l] = {비단말: w[i:i+l] 을 만드는 파스 트리 수}.  길이 l 이 작은 칸부터 채운다."""
    n = len(w)
    table = [[{} for _ in range(n + 1)] for _ in range(n)]
    for i, c in enumerate(w):
        for head, body in rules:
            if body == c:
                table[i][1][head] = 1
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            cell = table[i][length]
            for split in range(1, length):               # w[i:i+split] 과 나머지로 나눈다
                left, right = table[i][split], table[i + split][length - split]
                for head, body in rules:
                    if isinstance(body, tuple) and body[0] in left and body[1] in right:
                        cell[head] = cell.get(head, 0) + left[body[0]] * right[body[1]]
    return table


def trees(rules, w, start):
    return cyk(rules, w)[0][len(w)].get(start, 0) if w else 0


def show(table, w):
    n = len(w)
    for length in range(n, 0, -1):
        cells = ["{" + ",".join(sorted(table[i][length])) + "}" for i in range(n - length + 1)]
        print(f"  길이 {length}: " + "  ".join(f"{c:<6}" for c in cells))
    print("          " + "  ".join(f"{c:<6}" for c in w))


table = cyk(ANBN, WORD)
print(f"'{WORD}' 의 CYK 표 (왼쪽부터 시작 위치 0, 1, …)")
show(table, WORD)
member = "S" in table[0][len(WORD)]
if WORD == "aabb":                                         # 기본 입력일 때의 기대값
    assert set(table[0][4]) == {"S"} and set(table[1][2]) == {"S"} and set(table[1][3]) == {"T"}

for k in range(1, 7):                                     # 길이 6 이하의 모든 문자열로 검산
    for w in map("".join, product("ab", repeat=k)):
        assert (trees(ANBN, w, "S") > 0) == (w == "a" * (k // 2) + "b" * (k // 2) and k % 2 == 0)

print("문자열       파스 트리 수 (모호한 식 문법)")
counts = {}
for w in ["a", "a+a", "a+a*a", "a+a*a+a", "a+a*a+a*a", "a+*a"]:
    counts[w] = trees(EXPR, w, "E")
    print(f"  {w:<11} {counts[w]}")
assert [counts[w] for w in counts] == [1, 1, 2, 5, 14, 0]      # 카탈랑 수 1, 1, 2, 5, 14
cells = sum(len(WORD) - l + 1 for l in range(1, len(WORD) + 1))
print(f"PASS '{WORD}' 표 {cells}칸을 채워 {'수락' if member else '거부'}, a+a*a 의 파스 트리 {counts['a+a*a']}개")
