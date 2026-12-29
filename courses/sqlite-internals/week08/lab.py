# 8주차 실습: SQL 함수 등록과 찾기 모형 (src/func.c 의 내장 함수 표, src/callback.c 의 sqlite3FindFunction)
# FuncDef = (이름, nArg, 구현). nArg 가 -1 이면 인수 개수 무관, -3 이면 1개 이상(내장 전용).
BUILTIN = [("abs", 1, lambda x: None if x is None else abs(x)),
           ("upper", 1, lambda s: s.upper()),
           ("length", 1, lambda s: len(s)),
           ("max", -3, lambda *a: max(a)),                 # 스칼라 max(x, y, ...)
           ("max", 1, "집계 함수 max(x)")]                 # 인수 1개짜리는 집계 함수가 따로 등록돼 있다
USER = []                                                  # sqlite3_create_function_v2 로 등록한 것
CALLS = [("FUNCTION", "upper", [("FUNCTION", "hello", ["world"])]),
         ("FUNCTION", "max", [3, ("FUNCTION", "abs", [-9]), ("FUNCTION", "length", ["sqlite"])])]


def match_quality(func, n_arg):
    """callback.c 의 matchQuality 에서 인코딩 가산점을 뺀 것. 0 이면 맞지 않는다."""
    _, f_narg, _ = func
    if f_narg != n_arg:
        if n_arg == -2:                    # -2: "이 이름의 함수가 하나라도 있는가"만 묻는다
            return 6
        if f_narg >= 0:
            return 0
        if f_narg < -2 and n_arg < -2 - f_narg:
            return 0
    return 4 if f_narg == n_arg else 1


def find_function(name, n_arg):
    for table in (USER, BUILTIN):          # 사용자 함수에서 먼저 찾고, 없을 때만 내장 표를 본다
        scored = [(match_quality(f, n_arg), f) for f in table if f[0] == name.lower()]
        best = max(scored, key=lambda s: s[0], default=(0, None))
        if best[0] > 0:
            return best
    return 0, None


def create_function(name, n_arg, impl):
    USER[:] = [f for f in USER if (f[0], f[1]) != (name, n_arg)] + [(name, n_arg, impl)]


def evaluate(node, depth=0):
    if not isinstance(node, tuple):
        return node
    _, name, args = node
    score, func = find_function(name, len(args))          # 해석 단계: 이름과 인수 개수로 FuncDef 를 고른다
    if func is None:
        exists = find_function(name, -2)[1] is not None
        raise LookupError(f"wrong number of arguments to function {name}()" if exists
                          else f"no such function: {name}")
    values = [evaluate(a, depth + 1) for a in args]       # 인수를 먼저 레지스터에 싣고
    result = func[2](*values)                             # OP_Function 이 구현을 부른다
    print(f"{'  ' * depth}{name}({', '.join(map(repr, values))}) -> {result!r}   [nArg={func[1]}, 점수 {score}]")
    return result


def error_of(node):
    try:
        evaluate(node)
    except LookupError as e:
        return str(e)


create_function("hello", 1, lambda x: x)                  # 변경 3호: hello(X) 는 X 를 그대로 돌려준다
print(f"{'이름':<8}{'인수':>4}  고른 FuncDef")
for name, n in [("abs", 1), ("abs", 2), ("max", 1), ("max", 3), ("max", 0), ("hello", 1), ("nosuch", 1)]:
    score, func = find_function(name, n)
    print(f"{name:<8}{n:>4}  {'없음' if func is None else f'nArg={func[1]} 점수 {score}'}")
results = [evaluate(c) for c in CALLS]
print("오류:", error_of(("FUNCTION", "hello", [])), "/", error_of(("FUNCTION", "nosuch", [1])))

assert results == ["WORLD", 9]
assert find_function("max", 1)[1][1] == 1 and find_function("max", 3) == (1, BUILTIN[3])
assert find_function("max", 0) == (0, None) and find_function("ABS", 1)[0] == 4
assert error_of(("FUNCTION", "abs", [1, 2])) == "wrong number of arguments to function abs()"
assert error_of(("FUNCTION", "nosuch", [1])) == "no such function: nosuch"
create_function("upper", 1, lambda s: "<" + s + ">")      # 같은 이름·인수 개수로 등록하면 내장 함수를 가린다
assert evaluate(("FUNCTION", "upper", ["a"])) == "<a>"
print("PASS 함수 호출 2건의 결과 'WORLD', 9 와 오류 2종, 사용자 함수의 내장 함수 가림을 확인")
