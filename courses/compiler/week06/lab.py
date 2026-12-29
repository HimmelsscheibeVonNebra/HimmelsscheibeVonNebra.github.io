# 6주차 · 스택 IR 검증기: 명령마다 실행 "전" 깊이 d 를 구하고 합류점에서 깊이가 같은지 본다
from collections import deque

# examples/sum.c 의 sum_to: int acc = 0; while (n > 0) { acc = acc + n; n = n - 1; } return acc;
SUM_TO = """const 0; store 1; label B0; load 0; const 0; gt; jz B1; load 1; load 0; add; store 1;
load 0; const 1; sub; store 0; jmp B0; label B1; load 1; ret"""
# if (a < 13) return 3; else return 5;  -> 두 갈래가 모두 반환하면 뒤의 jmp 와 label 은 도달 불가
PICK = "load 0; const 13; lt; jz B0; const 3; ret; jmp B1; label B0; const 5; ret; label B1"
# 일부러 망가뜨린 예: 참 경로만 값 하나를 남긴 채 합류한다
BROKEN = "load 0; jz B0; const 7; label B0; const 1; ret"
BINARY = {"add", "sub", "mul", "div", "mod", "lt", "le", "gt", "ge", "eq", "ne"}

def effect(ins):                         # (꺼내는 수, 올리는 수)
    op = ins[0]
    if op in ("const", "load"): return 0, 1
    if op in ("store", "jz", "ret"): return 1, 0
    if op in BINARY: return 2, 1
    if op in ("neg", "not"): return 1, 1
    if op in ("label", "jmp"): return 0, 0
    if op == "call": return int(ins[2]), 1
    raise ValueError(f"unknown opcode {op}")

def verify(code):
    labels = {ins[1]: pc for pc, ins in enumerate(code) if ins[0] == "label"}
    todo, depths, peak = deque([(0, 0)]), {}, 0
    while todo:
        pc, depth = todo.popleft()
        if not 0 <= pc < len(code): raise ValueError("IR fallthrough")
        if pc in depths:                 # 이미 방문한 곳에 다시 도착: 같은 깊이여야 한다
            if depths[pc] != depth: raise ValueError(f"inconsistent join depth at pc {pc}")
            continue
        depths[pc] = depth
        take, give = effect(code[pc])
        if depth < take: raise ValueError("IR stack underflow")
        after = depth - take + give
        peak = max(peak, depth, after)
        op = code[pc][0]
        if op == "ret":
            if after: raise ValueError("unbalanced return")
            continue                     # ret 뒤에는 후속점이 없다
        if op in ("jz", "jmp"): todo.append((labels[code[pc][1]], after))
        if op != "jmp": todo.append((pc + 1, after))
    return depths, peak

def check(name, text):
    code = [tuple(part.split()) for part in text.replace("\n", " ").split(";")]
    depths, peak = verify(code)
    print(f"[{name}] 명령 {len(code)}개, peak={peak}")
    for pc, ins in enumerate(code):
        print(f"  {pc:02}  d={depths.get(pc, '-')}  {' '.join(ins)}")
    return code, depths, peak

code, depths, peak = check("sum_to", SUM_TO)
assert peak == 2 and depths[2] == 0 and depths[16] == 0      # 반복 머리 B0 와 출구 B1 의 깊이는 0
assert [depths[pc] for pc in (5, 6, 7)] == [2, 1, 0]        # gt 앞 2, jz 앞 1, 본문 첫 명령 앞 0
code, depths, peak = check("pick", PICK)
assert peak == 2 and sorted(set(range(len(code))) - set(depths)) == [6, 10]   # 도달 불가 PC
try:
    check("broken", BROKEN)
    raise AssertionError("깊이가 다른 합류를 통과시켰다")
except ValueError as e:
    print(f"[broken] 거절: {e}")
    assert str(e) == "inconsistent join depth at pc 3"
print("PASS sum_to peak=2·합류 깊이 0, pick 은 PC 6·10 도달 불가, 깊이가 다른 합류는 거절")
