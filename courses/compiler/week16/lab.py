# 16주차 · 기말 인수: examples/ticket.c 의 IR 을 호출까지 실행하고 요금표·경계값·결함·거절을 판정한다
PRICE = "const 5; store 2; load 0; const 13; lt; jz B0; const 3; store 2; label B0; load 2; load 1; mul; ret"
MAIN = "const 12; const 4; call price 2; const 20; const 2; call price 2; add; ret"
ORDERS = {(12, 4): 12, (20, 2): 10, (13, 2): 10, (12, 1): 3, (13, 0): 0, (14, 1): 5}   # 손으로 만든 요금표
BIN = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b,
       "lt": lambda a, b: int(a < b), "le": lambda a, b: int(a <= b)}

def parse(text):
    return [tuple(int(w) if w.isdigit() else w for w in ins.split()) for ins in text.split("; ")]

def bind_check(program):                 # 실행 전 검사: 호출의 인자 수가 정의와 맞는가
    for name, (params, _, code) in program.items():
        for ins in code:
            if ins[0] == "call" and ins[2] != program[ins[1]][0]:
                raise ValueError(f"bind: wrong arity for {ins[1]}")

def call(program, name, args, log, level=0):
    params, nslots, code = program[name]
    cells, stack, pc = list(args) + [None] * (nslots - params), [], 0
    where = {ins[1]: i for i, ins in enumerate(code) if ins[0] == "label"}
    while True:
        op, *arg = code[pc]
        pc += 1
        if op == "const": stack.append(arg[0])
        elif op == "load": stack.append(cells[arg[0]])
        elif op == "store": cells[arg[0]] = stack.pop()
        elif op == "jz": pc = where[arg[0]] if stack.pop() == 0 else pc
        elif op == "call":
            log.append(f"{'  ' * level}call {arg[0]} 직전 스택 {stack} (깊이 {len(stack)})")
            passed = [stack.pop() for _ in range(arg[1])][::-1]
            stack.append(call(program, arg[0], passed, log, level + 1))
            log.append(f"{'  ' * level}call {arg[0]}{tuple(passed)} = {stack[-1]}, 직후 스택 {stack}")
        elif op == "ret": return stack.pop()
        elif op in BIN:
            right, left = stack.pop(), stack.pop()
            stack.append(BIN[op](left, right))

good = {"price": (2, 3, parse(PRICE)), "main": (0, 0, parse(MAIN))}
buggy = {**good, "price": (2, 3, parse(PRICE.replace("lt", "le")))}      # age < 13 을 age <= 13 으로 잘못 고친 팀

log = []
bind_check(good)
total = call(good, "main", [], log)
print("\n".join(log))
print("ticket.c 의 main 반환값:", total)
assert total == 22 and "call price 직전 스택 [12, 20, 2] (깊이 3)" in log

print("age seats  요금표  정상  결함  판정")
caught = []
for (age, seats), expected in ORDERS.items():
    ok, bad = call(good, "price", [age, seats], []), call(buggy, "price", [age, seats], [])
    assert ok == expected
    caught += [(age, seats)] * (bad != expected)
    print(f"{age:>3} {seats:>5} {expected:>6} {ok:>5} {bad:>5}  {'결함 검출' if bad != expected else '구별 못 함'}")
assert caught == [(13, 2)] and call(buggy, "price", [13, 2], []) == 6

missing = {**good, "main": (0, 0, parse("const 12; call price 1; ret"))}  # return price(12);
try:
    bind_check(missing)
    raise AssertionError("인자 누락을 통과시켰다")
except ValueError as e:
    print("인자 누락:", e)
    assert str(e) == "bind: wrong arity for price"
print("PASS price(12,4)+price(20,2)=22, 13세 2장은 정상 10·결함 6, 수량 0 은 결함을 가리지 못하고, 인자 누락은 실행 전 거절")
