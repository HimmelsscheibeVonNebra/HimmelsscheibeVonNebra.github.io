# 7주차 실습: 수식을 스택 기계 명령으로 번역(컴파일)해 실행하고, OS의 시분할·주소 분해를 흉내 낸다
import re

SOURCE = "(2 + 3) * x - 4"          # 번역할 수식
VARIABLES = {"x": 7}
JOBS = {"A": 3, "B": 5, "C": 2}     # 프로세스별 남은 실행 시간
QUANTUM = 2                         # 한 번에 배정하는 시간
PAGE_SIZE, ADDRESS = 4096, 0x1234
PRIORITY = {"+": 1, "-": 1, "*": 2}
NAMES = {"+": "ADD", "-": "SUB", "*": "MUL"}

tokenize = lambda source: re.findall(r"\d+|[A-Za-z_]\w*|[-+*()]", source)

def compile_expr(tokens):
    """연산자 우선순위에 따라 후위 순서의 스택 명령으로 바꾼다 (연산자 스택 사용)."""
    code, ops = [], []
    emit = lambda: code.append((NAMES[ops.pop()], None))
    for tok in tokens:
        if tok.isdigit() or tok.isidentifier():
            code.append(("PUSH", int(tok)) if tok.isdigit() else ("LOAD", tok))
        elif tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops[-1] != "(":
                emit()
            ops.pop()
        else:
            while ops and ops[-1] != "(" and PRIORITY[ops[-1]] >= PRIORITY[tok]:
                emit()
            ops.append(tok)
    while ops:
        emit()
    return code

def execute(code, variables):
    stack = []
    for op, arg in code:
        if op == "PUSH":
            stack.append(arg)
        elif op == "LOAD":
            stack.append(variables[arg])
        else:
            b, a = stack.pop(), stack.pop()
            stack.append({"ADD": a + b, "SUB": a - b, "MUL": a * b}[op])
        print(f"  {op:<4} {'' if arg is None else arg!s:<3} 스택 = {stack}")
    return stack.pop()

print("[1] 토큰:", tokenize(SOURCE))
code = compile_expr(tokenize(SOURCE))
print("[2] 번역 결과를 한 명령씩 실행")
value = execute(code, VARIABLES)
print(f"  결과 {value}")

print(f"[3] 라운드 로빈 (시간 조각 {QUANTUM})")
remaining, clock, order, finish = dict(JOBS), 0, [], {}
while remaining:
    for name in list(remaining):
        run = min(QUANTUM, remaining[name])
        clock += run
        remaining[name] -= run
        order.append(f"{name}{run}")
        if remaining[name] == 0:
            finish[name] = clock
            del remaining[name]
print("  실행 순서:", " ".join(order), "| 종료 시각:", finish)

page, offset = divmod(ADDRESS, PAGE_SIZE)
print(f"[4] 가상 주소 0x{ADDRESS:04X} → 페이지 {page}, 오프셋 0x{offset:03X}")

assert value == eval(SOURCE, {}, VARIABLES)
assert SOURCE != "(2 + 3) * x - 4" or (value == 31 and len(code) == 7)
assert clock == sum(JOBS.values()) and set(finish) == set(JOBS)
assert (page, offset) == (ADDRESS // PAGE_SIZE, ADDRESS % PAGE_SIZE)
print("PASS 수식 컴파일·스택 실행, 라운드 로빈, 주소 분해 검산 완료")
