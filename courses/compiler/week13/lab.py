# 13주차 · 분기와 반복 연결: 문장 트리에서 label / jz / jmp 를 만들고 실제로 돌려 본다
from itertools import count
# 바인더를 지난 트리로 시작한다: 이름 대신 슬롯 번호가 들어 있다
N, V, B = (lambda v: ("num", v)), (lambda slot: ("var", slot)), (lambda op, a, b: ("binary", op, a, b))
BIN = {"+": "add", "-": "sub", "<": "lt", ">": "gt"}
# sum_to(int n) { int acc = 0; while (n > 0) { acc = acc + n; n = n - 1; } return acc; }   n=s0, acc=s1
LOOP_BODY = ("block", ("store", 1, B("+", V(1), V(0))), ("store", 0, B("-", V(0), N(1))))
SUM_TO = ("block", ("store", 1, N(0)), ("while", B(">", V(0), N(0)), LOOP_BODY), ("return", V(1)))
# fee(int age) { int unit = 0; if (age < 13) unit = 3; else unit = 5; return unit; }   age=s0, unit=s1
FEE = ("block", ("store", 1, N(0)),
       ("if", B("<", V(0), N(13)), ("store", 1, N(3)), ("store", 1, N(5))), ("return", V(1)))

def lower(n, code, serial):
    label = lambda: f"B{next(serial)}"            # 함수 안에서 B0, B1, ... 을 한 번씩만 발급한다
    tag = n[0]
    if tag == "num": code.append(("const", n[1]))
    elif tag == "var": code.append(("load", n[1]))
    elif tag == "binary":
        lower(n[2], code, serial), lower(n[3], code, serial), code.append((BIN[n[1]],))
    elif tag == "block":
        for kid in n[1:]: lower(kid, code, serial)
    elif tag in ("store", "return"):              # 식의 값을 만든 뒤 그 값을 소비한다
        lower(n[-1], code, serial), code.append(("store", n[1]) if tag == "store" else ("ret",))
    elif tag == "if":
        other = label()
        lower(n[1], code, serial), code.append(("jz", other))    # 거짓이면 건너뛴다. 조건값은 여기서 소비된다
        lower(n[2], code, serial)
        if len(n) == 4:
            end = label()
            code.extend([("jmp", end), ("label", other)])         # 참 본문이 else 를 지나치게 한다
            lower(n[3], code, serial)
            other = end
        code.append(("label", other))
    elif tag == "while":
        top, end = label(), label()
        code.append(("label", top))
        lower(n[1], code, serial), code.append(("jz", end))      # 조건은 머리에 올 때마다 다시 계산한다
        lower(n[2], code, serial)
        code.extend([("jmp", top), ("label", end)])               # 역점프는 조건 계산의 앞으로
    return code
def run(code, cells):
    where = {ins[1]: pc for pc, ins in enumerate(code) if ins[0] == "label"}
    stack, pc, visits = [], 0, {name: 0 for name in where}
    while True:
        op, *arg = code[pc]
        pc += 1
        if op == "label": visits[arg[0]] += 1
        elif op == "const": stack.append(arg[0])
        elif op == "load": stack.append(cells[arg[0]])
        elif op == "store": cells[arg[0]] = stack.pop()
        elif op == "jmp": pc = where[arg[0]]
        elif op == "jz": pc = where[arg[0]] if stack.pop() == 0 else pc
        elif op == "ret": return stack.pop(), visits, len(stack)
        else:
            right, left = stack.pop(), stack.pop()
            stack.append({"add": left + right, "sub": left - right, "lt": int(left < right), "gt": int(left > right)}[op])

sum_code, fee_code = lower(SUM_TO, [], count()), lower(FEE, [], count())
for name, code in (("sum_to", sum_code), ("fee", fee_code)):
    print(f"[{name}] " + "; ".join(f"{pc:02} {' '.join(map(str, ins))}" for pc, ins in enumerate(code)))
assert sum_code[2] == ("label", "B0") and sum_code[6] == ("jz", "B1") and sum_code[15:17] == [("jmp", "B0"), ("label", "B1")]
assert [i for i in fee_code if i[0] in ("jz", "jmp", "label")] == [("jz", "B0"), ("jmp", "B1"), ("label", "B0"), ("label", "B1")]
for n in (5, 0):
    value, visits, left = run(sum_code, [n, None])
    print(f"sum_to({n}) = {value}, 머리 B0 방문 {visits['B0']}회, 출구 B1 방문 {visits['B1']}회, 반환 뒤 스택 {left}")
    assert (value, visits["B0"], visits["B1"], left) == (n * (n + 1) // 2, n + 1, 1, 0)
fees = {age: run(fee_code, [age, None])[0] for age in (12, 13)}
print("fee(12), fee(13) =", fees[12], fees[13])
assert fees == {12: 3, 13: 5}
print("PASS sum_to(5)=15 에서 머리 6회·출구 1회, sum_to(0)=0 은 본문 0회, if/else 는 B0(else)·B1(끝)")
