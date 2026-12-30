# 9주차 · 명령열에서 파이프라인 사이클 표를 만들고 정지 수를 센다
FORWARDING = True      # 결과를 WB 전에 뒤 명령의 EX 로 바로 보내는가
LOAD_GAP = 2           # 포워딩이 있을 때 load 의 EX 와 소비자의 EX 사이에 필요한 사이클
BRANCH_PENALTY = 2     # 분기를 EX 에서 판정할 때 버리는 사이클
N_ELEMENTS = 2         # 배열 합 루프의 원소 수
# 명령의 꼴: (글자, 종류, 쓰는 레지스터, 읽는 레지스터들)
INDEPENDENT = [(f"addi x{i},x0,{i}", "alu", i, ()) for i in (1, 2, 3, 4)]
TWO_LOAD_USE = [("lw x5,0(x1)", "load", 5, (1,)), ("add x6,x5,x5", "alu", 6, (5,)),
                ("lw x7,4(x1)", "load", 7, (1,)), ("add x8,x7,x7", "alu", 8, (7,))]
SUM_OF_TWO = [("lw x5,0(x1)", "load", 5, (1,)), ("lw x6,4(x1)", "load", 6, (1,)),
              ("add x7,x5,x6", "alu", 7, (5, 6)), ("sw x7,8(x1)", "store", None, (7, 1))]


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"    검사 통과: {actual!r}")


def cycles(depth, instructions, stalls): return depth + instructions - 1 + stalls


def array_loop(n, reordered=False):      # 2주차의 배열 합. taken: 실제로 분기한 bne
    lw, add = ("lw x7,0(x6)", "load", 7, (6,)), ("add a0,a0,x7", "alu", 10, (10, 7))
    step = ("addi x6,x6,4", "alu", 6, (6,))
    body = [lw, step, add] if reordered else [lw, add, step]
    program = [("addi x5,x0,n", "alu", 5, ())]
    for i in range(n):
        kind = "taken" if i < n - 1 else "branch"
        program += body + [("addi x5,x5,-1", "alu", 5, (5,)), ("bne x5,x0,loop", kind, None, (5,))]
    return program


def schedule(program, forwarding):       # 명령마다 (IF, ID, EX) 에 들어가는 사이클
    table, writer = [], {}               # writer: 레지스터 → (값을 만드는 명령의 EX, 종류)
    fetch, decode = 1, 2
    for _, kind, rd, sources in program:
        execute = decode + 1
        for source in sources:
            if source in writer:
                made, maker = writer[source]
                gap = 3 if not forwarding else LOAD_GAP if maker == "load" else 1
                execute = max(execute, made + gap)
        table.append((fetch, decode, execute))
        writer[rd] = (execute, kind)
        fetch, decode = decode, execute                          # 다음 명령은 비워 준 단계로 들어간다
        if kind == "taken":
            fetch, decode = execute + BRANCH_PENALTY - 1, execute + BRANCH_PENALTY
    return table


def total_cycles(program, forwarding=FORWARDING):                # EX 다음에 MEM, WB
    return schedule(program, forwarding)[-1][2] + 2


def count_stalls(program):               # 검산용 규칙: 바로 뒤에서 쓰는 load 는 1, 실제 분기는 2
    pairs = zip(program, program[1:])
    return sum((a[1] == "load" and a[2] in b[3]) + 2 * (a[1] == "taken") for a, b in pairs)


def show(title, program):
    print(f"{title}\n    {'사이클':12s} " + " ".join(f"{c:2d}" for c in range(1, total_cycles(program) + 1)))
    for (text, *_), (f, d, e) in zip(program, schedule(program, FORWARDING)):
        at = {f: "IF", d: "ID", e: "EX", e + 1: "ME", e + 2: "WB"}
        print(f"    {text:15s} " + " ".join(at.get(c, "--" if f < c < e else "  ") for c in range(1, e + 3)))


show("[1] 독립 명령 4개", INDEPENDENT)
show("[2] load 직후 소비 두 번 (-- 는 정지)", TWO_LOAD_USE)
check(cycles(5, 4, 0), 8)
check(cycles(5, 4, 2), 10)
print("[3] 명령  사이클   CPI   프로그램")
for name, program in {"독립 명령": INDEPENDENT, "load 직후 소비 두 번": TWO_LOAD_USE, "두 수의 합": SUM_OF_TWO,
                      "배열 합": array_loop(N_ELEMENTS), "배열 합, 순서 변경": array_loop(N_ELEMENTS, True)}.items():
    n, total = len(program), total_cycles(program)
    print(f"    {n:4d}  {total:5d}   {total / n:.3f}  {name}")
    if FORWARDING:
        assert total == cycles(5, n, count_stalls(program)), f"{name}: 정지 수 규칙과 표가 다르다"
assert LOAD_GAP != 2 or (total_cycles(SUM_OF_TWO, True), total_cycles(SUM_OF_TWO, False)) == (9, 12)
print("PASS 사이클 표의 길이가 깊이 + 명령 수 − 1 + 정지와 일치" if FORWARDING else "PASS 포워딩이 없는 사이클 표")
