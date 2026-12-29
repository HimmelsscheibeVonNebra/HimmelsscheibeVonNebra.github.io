# 1주차 모형: 소스 -> javac(바이트코드) -> JVM(스택 기계)
# 실제 javac 가 아니라, 정수 식 하나를 바이트코드로 옮기고 피연산자 스택으로 실행하는 작은 모형이다.
SOURCE = "(a + b) * c"                 # 식을 바꿔 다시 실행해 본다
LOCALS = {"a": 3, "b": 4, "c": 5}      # int a = 3, b = 4, c = 5;
SLOT = {"a": 1, "b": 2, "c": 3}        # 지역 변수 칸 번호 (0번 칸은 main 의 this 또는 args)
OPS = {"+": "iadd", "-": "isub", "*": "imul"}
PREC = {"+": 1, "-": 1, "*": 2}

def compile_expr(src):
    """중위식을 후위 순서의 바이트코드로 바꾼다 (연산자 우선순위와 괄호 처리)."""
    code, stack = [], []
    for tok in src.replace("(", " ( ").replace(")", " ) ").split():
        if tok in SLOT:
            code.append(f"iload_{SLOT[tok]}")
        elif tok in OPS:
            while stack and stack[-1] != "(" and PREC[stack[-1]] >= PREC[tok]:
                code.append(OPS[stack.pop()])
            stack.append(tok)
        elif tok == "(":
            stack.append(tok)
        elif tok == ")":
            while stack[-1] != "(":
                code.append(OPS[stack.pop()])
            stack.pop()
        else:
            raise SyntaxError(f"컴파일 오류: 알 수 없는 기호 {tok}")
    while stack:
        code.append(OPS[stack.pop()])
    return code

def run(code, slots):
    """JVM 모형: 명령을 하나씩 읽어 피연산자 스택을 바꾼다."""
    stack = []
    print(f"{'pc':>2}  {'명령':<8} 스택")
    for pc, ins in enumerate(code):
        if ins.startswith("iload_"):
            stack.append(slots[int(ins[-1])])
        else:
            b, a = stack.pop(), stack.pop()
            stack.append({"iadd": a + b, "isub": a - b, "imul": a * b}[ins])
        print(f"{pc:>2}  {ins:<8} {stack}")
    return stack.pop()

code = compile_expr(SOURCE)
print("소스     :", SOURCE)
print("바이트코드:", " ".join(code))
result = run(code, {SLOT[k]: v for k, v in LOCALS.items()})
print("결과     :", result)

assert compile_expr("(a + b) * c") == ["iload_1", "iload_2", "iadd", "iload_3", "imul"]
assert compile_expr("a + b * c") == ["iload_1", "iload_2", "iload_3", "imul", "iadd"]
assert result == eval(SOURCE, {}, LOCALS)
try:
    compile_expr("a + d")
    raise AssertionError("오류가 나야 한다")
except SyntaxError as e:
    print(e)
print(f"PASS {SOURCE} = {result}, 바이트코드 {len(code)}개를 스택 기계로 실행")
