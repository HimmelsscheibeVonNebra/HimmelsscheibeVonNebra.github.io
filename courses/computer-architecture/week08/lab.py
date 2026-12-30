# 8주차 · 제어표가 움직이는 단일 사이클 데이터패스와 명령별 경로 지연
DELAY = {"명령 메모리": 200, "레지스터 읽기": 100, "ALU": 200, "데이터 메모리": 200, "레지스터 쓰기": 100}  # ps

# control: (레지스터 쓰기, 쓸 값의 출처)    path: (ALU 둘째 입력, ALU 연산, 메모리 읽기, 메모리 쓰기, 분기)
control = {'load': (True, 'memory'), 'add': (True, 'alu'), 'branch': (False, None)}
path = {'load': ('imm', '+', True, False, False), 'add': ('reg', '+', False, False, False),
        'branch': ('reg', '-', False, False, True)}

# (종류, rd 자리, rs1, rs2 자리, 즉시값). I형의 rs2 자리와 S·B형의 rd 자리에는 즉시값의 아래 비트가 있다.
PROGRAM = [('load', 7, 6, 4, 4),        #  0: lw  x7, 4(x6)
           ('add', 10, 10, 7, 0),       #  4: add x10, x10, x7
           ('branch', 8, 10, 5, 8),     #  8: beq x10, x5, +8
           ('add', 10, 10, 10, 0),      # 12: add x10, x10, x10   분기하면 건너뛴다
           ]
REGISTERS = {4: 20, 5: 8, 6: 100, 8: 77, 10: 3}
MEMORY = {100: 3, 104: 5}


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"    검사 통과: {actual!r}")


def datapath(program, regs, memory, trace=False):    # 모든 명령이 같은 길을 지나고 제어 신호만 다르다
    pc, kinds = 0, []
    while pc < 4 * len(program):
        kind, rd, rs1, rs2, imm = program[pc // 4]
        (reg_write, source), (second, operation, mem_read, mem_write, branch) = control[kind], path[kind]
        a, b = regs.get(rs1, 0), imm if second == 'imm' else regs.get(rs2, 0)
        alu = a + b if operation == '+' else a - b
        data = memory.get(alu, 0) if mem_read else None      # 값이 없는 주소는 0 으로 읽는다
        written = {'memory': data, 'alu': alu, None: None}[source]
        following = pc + imm if branch and alu == 0 else pc + 4
        if trace:
            effect = f"x{rd} ← {written}" if reg_write else "없음"
            print(f"    {pc:2d} {kind:6s} {a:3d} {operation} {b:3d} = {alu:3d}   {str(data):4s}  {effect:8s}  {following:2d}")
        if mem_write:                                # 에지: 상태는 여기서만 바뀐다
            memory[alu] = regs.get(rs2, 0)
        if reg_write and rd != 0:
            regs[rd] = written
        kinds.append(kind)
        pc = following
    return regs, memory, kinds


def by_definition(program, regs, memory):            # 검산용: 제어표 없이 명령의 뜻을 그대로 실행
    pc = 0
    while pc < 4 * len(program):
        kind, rd, rs1, rs2, imm = program[pc // 4]
        pc += imm if kind == 'branch' and regs[rs1] == regs[rs2] else 4
        if kind == 'store':
            memory[regs[rs1] + imm] = regs[rs2]
        elif kind != 'branch':
            regs[rd] = memory[regs[rs1] + imm] if kind == 'load' else regs[rs1] + regs[rs2]
    return regs, memory


def latency(kind):                                   # 제어 신호가 켠 부품만 지난다
    used = [True, True, True, path[kind][2] or path[kind][3], control[kind][0]]
    return sum(delay for delay, on in zip(DELAY.values(), used) if on)


print("[1] 종류    레지스터쓰기 출처    ALU둘째 연산 메모리읽기 메모리쓰기 분기")
for kind in control:
    (w, src), (second, operation, mr, mw, br) = control[kind], path[kind]
    print(f"    {kind:6s}  {w:d}           {src or '-':6s}  {second:3s}     {operation}    {mr:d}          {mw:d}          {br:d}")
check(control['load'], (True, 'memory'))
check(control['branch'][0], False)

print("[2] PC 종류    ALU               읽은값 쓰기      다음PC")
regs, memory, kinds = datapath(PROGRAM, dict(REGISTERS), dict(MEMORY), trace=True)
want = by_definition(PROGRAM, dict(REGISTERS), dict(MEMORY))
print(f"    x7={regs[7]}, x8={regs[8]}, x10={regs[10]}, 메모리 {memory}")
assert (regs, memory) == want, f"정의대로 실행한 상태와 다르다: {want}"

print("[3] 경로 지연: " + ", ".join(f"{kind} {latency(kind)} ps" for kind in control))
period = max(latency(kind) for kind in control)
print(f"    주기 {period} ps × 명령 {len(kinds)}개 = {period * len(kinds)} ps (필요한 만큼만 쓰면 {sum(map(latency, kinds))} ps)")
print("PASS 제어표로 움직인 데이터패스가 명령의 정의와 같은 상태를 만든다")
