# 15주차 · 회귀·차등 시험: 어떤 테스트가 어떤 결함(변이) 컴파일러를 잡아내는가
def c_div(a, b):                         # C 의 정수 나눗셈: 0 쪽으로 버린다
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q

CORRECT = {"add": lambda a, b: a + b, "sub": lambda a, b: a - b, "div": c_div,
           "mod": lambda a, b: a - c_div(a, b) * b, "le": lambda a, b: int(a <= b), "eq": lambda a, b: int(a == b)}
MUTANTS = {                              # 한 군데씩만 틀린 구현
    "기준 구현": CORRECT,
    "내림 나눗셈": {**CORRECT, "div": lambda a, b: a // b},
    "le 를 lt 로": {**CORRECT, "le": lambda a, b: int(a < b)},
    "뺄셈 순서 뒤집힘": {**CORRECT, "sub": lambda a, b: b - a},
}
# (C 식, 손으로 구한 기대값, IR)
WEAK = [("8 / 2", 4, "const 8; const 2; div; ret"),
        ("3 <= 5", 1, "const 3; const 5; le; ret"),
        ("5 - 5", 0, "const 5; const 5; sub; ret")]
STRONG = [("-13 / 4 == -3", 1, "const 13; neg; const 4; div; const 3; neg; eq; ret"),
          ("13 <= 13", 1, "const 13; const 13; le; ret"),
          ("10 - 4", 6, "const 10; const 4; sub; ret"),
          ("(-13 / 4 == -3) + (-13 % 4 == -1)", 2,
           "const 13; neg; const 4; div; const 3; neg; eq; const 13; neg; const 4; mod; const 1; neg; eq; add; ret")]

def run(ir, ops):
    stack = []
    for ins in ir.split("; "):
        op, *arg = ins.split()
        if op == "const": stack.append(int(arg[0]))
        elif op == "neg": stack.append(-stack.pop())
        elif op == "ret": return stack.pop()
        else:
            right, left = stack.pop(), stack.pop()
            stack.append(ops[op](left, right))

def killers(tests, ops):                 # 기대값과 다른 결과를 낸 테스트들
    return [text for text, expected, ir in tests if run(ir, ops) != expected]

report = {}
for suite_name, suite in (("약한 묶음", WEAK), ("강한 묶음", STRONG)):
    print(f"[{suite_name}] " + ", ".join(text for text, _, _ in suite))
    for name, ops in MUTANTS.items():
        failed = killers(suite, ops)
        report[suite_name, name] = len(failed)
        print(f"  {name:<10} 실패 {len(failed)}건  {failed}")

assert all(report["약한 묶음", name] == 0 for name in MUTANTS)          # 전부 통과: 결함 셋을 하나도 못 잡는다
assert report["강한 묶음", "기준 구현"] == 0
assert [report["강한 묶음", name] for name in list(MUTANTS)[1:]] == [2, 1, 1]

# 관측 한계: 종료 상태는 아래 8비트뿐이라 서로 다른 반환값이 같아 보일 수 있다
pairs = [(0, 256), (6, 262), (-1, 255)]
for a, b in pairs:
    print(f"반환값 {a:>3} 과 {b:>3} 의 종료 상태: {a % 256} / {b % 256}")
    assert a != b and a % 256 == b % 256
assert run("const 256; const 0; eq; ret", CORRECT) == 0                # 안에서 비교하면 0/1 로 구별된다
print("PASS 약한 묶음은 변이 3개를 모두 놓치고, 경계·음수·비대칭 입력을 넣은 강한 묶음은 3개를 모두 잡는다")
