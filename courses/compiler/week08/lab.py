# 8주차 · 중간 실기 연습: 트리를 직접 실행하며 가설을 검산한다 (누산 루프, 가림, 경계값, 종료 상태)
N, V = (lambda v: ("num", v)), (lambda name: ("var", name))
B = lambda op, a, b: ("binary", op, a, b)
OPS = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b,
       ">": lambda a, b: int(a > b), "<": lambda a, b: int(a < b), "<=": lambda a, b: int(a <= b)}

# calc(int n) { int s = 1; while (n > 1) { s = s * n; n = n - 1; } return s; }
CALC = ("block", ("decl", "s", N(1)),
        ("while", B(">", V("n"), N(1)),
         ("block", ("assign", "s", B("*", V("s"), V("n"))), ("assign", "n", B("-", V("n"), N(1))))),
        ("return", V("s")))
# main { int a = 2; { int a = 5; a = a + 1; } a = a * 3; return a; }
SHADOW = ("block", ("decl", "a", N(2)),
          ("block", ("decl", "a", N(5)), ("assign", "a", B("+", V("a"), N(1)))),
          ("assign", "a", B("*", V("a"), N(3))), ("return", V("a")))

def ev(e, scopes):
    if e[0] == "num":
        return e[1]
    if e[0] == "var":
        return next(s[e[1]] for s in reversed(scopes) if e[1] in s)    # 가장 가까운 선언
    return OPS[e[1]](ev(e[2], scopes), ev(e[3], scopes))

def run(n, scopes, trace):
    tag, result = n[0], None
    if tag == "block":
        scopes.append({})
        result = next((r for r in (run(k, scopes, trace) for k in n[1:]) if r is not None), None)
        scopes.pop()
    elif tag == "decl":
        scopes[-1][n[1]] = ev(n[2], scopes)
    elif tag == "assign":
        next(s for s in reversed(scopes) if n[1] in s)[n[1]] = ev(n[2], scopes)
    elif tag == "while":
        while result is None:
            trace.append(tuple(ev(V(name), scopes) for name in ("n", "s")))   # 조건을 검사하는 순간의 (n, s)
            if not ev(n[1], scopes):
                break
            result = run(n[2], scopes, trace)
    elif tag == "return":
        result = ev(n[1], scopes)
    return result

trace = []
fact = run(CALC, [{"n": 4}], trace)             # 매개변수 n 은 바깥 사전에 들어 있다
print("calc(4): 조건 검사 때의 (n, s)", " -> ".join(map(str, trace)), "=> 반환", fact)
assert trace == [(4, 1), (3, 4), (2, 12), (1, 24)] and fact == 24

shadow = run(SHADOW, [], [])
print("가림: 안쪽 a 는 6 이 되고 사라진다. 바깥 a = 2 * 3 => 반환", shadow)
assert shadow == 6

print("age   age<13   age<=13   두 구현이 갈리는가")
split = []
for age in (12, 13, 14):
    lt, le = OPS["<"](age, 13), OPS["<="](age, 13)
    split += [age] * (lt != le)
    print(f"{age:>3} {lt:>8} {le:>9}   {'갈린다' if lt != le else '같다'}")
assert split == [13]                            # 경계에 정확히 놓인 값만 둘을 구별한다

print("반환값   종료 상태(아래 8비트)")
status = {value: value % 256 for value in (24, 0 - 1, 255, 256, 0)}
for value, seen in status.items():
    print(f"{value:>6} {seen:>8}")
assert status[-1] == status[255] == 255 and status[256] == status[0] == 0
assert OPS["<"](0 - 1, 0) == 1                  # 프로그램 안에서 비교하면 부호를 0/1 로 관측할 수 있다
print("PASS calc(4)=24, 가림 예 6, 경계값은 13 하나, -1 과 255 는 같은 종료 상태 255")
