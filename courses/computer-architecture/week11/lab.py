# 11주차 · 중간 평가: 명령의 의미(ISA)와 사이클 수(구현)를 따로 계산한다
CLOCK_A, CLOCK_B = 2, 3            # 설계 A, B 의 클록 주기(ns)
STALL_A, STALL_B = 0.5, 0.0        # 명령당 정지 수
CLOCK_FORWARD, CLOCK_STALL = 220, 200   # 포워딩 회로가 있을 때와 없을 때의 주기(ps)
WORD, X5 = 0xffe28293, 1           # 해석할 명령어와 실행 전 x5
ADD4 = (0b0111, 0b0011)            # 4비트 덧셈
PROGRAM = [("lw", 5, 1, 0), ("add", 6, 5, 5), ("addi", 6, 6, 1), ("sw", 6, 1, 4)]   # (명령, rd, rs1, rs2 또는 상수)
MEMORY = {0: 7}

def check(actual, expected):
    assert actual == expected, f"기댓값 {expected!r}, 실제값 {actual!r}"
    print(f"PASS {actual!r}")

def signed(value, bits):
    return value - (1 << bits) if value >> (bits - 1) else value

def decode_addi(word):             # imm[11:0] | rs1 | funct3 | rd | opcode
    assert word & 0x7f == 0x13 and word >> 12 & 7 == 0, "addi 가 아니다"
    return word >> 7 & 31, word >> 15 & 31, signed(word >> 20, 12)

def execute(program, memory):      # 하나씩 순서대로 실행한다. 파이프라인은 값에 관여하지 않는다
    x, memory = [0] * 32, dict(memory)
    for op, rd, rs1, last in program:
        if op == "sw":
            memory[x[rs1] + last] = x[rd]
        else:
            x[rd] = memory[x[rs1] + last] if op == "lw" else x[rs1] + (x[last] if op == "add" else last)
            x[0] = 0
    return x, memory

def reads(op, rd, rs1, last):
    return [rs1] + ([last] if op == "add" else [rd] if op == "sw" else [])

def cycles(program, forwarding, show=False):
    ex, ready, stalls = 2, {}, 0   # ready[r] = 레지스터 r 의 값을 쓰는 명령이 EX 에 들어갈 수 있는 가장 이른 사이클
    for op, rd, rs1, last in program:
        start = max([ex + 1] + [ready.get(r, 0) for r in reads(op, rd, rs1, last)])
        stalls, wait, ex = stalls + start - ex - 1, start - ex - 1, start
        if op != "sw" and rd != 0:
            ready[rd] = ex + (3 if not forwarding else 2 if op == "lw" else 1)
        if show:
            print(f"  {op:5s} 정지 {wait}  EX {ex:2d}  MEM {ex + 1:2d}  WB {ex + 2:2d}")
    return ex + 2, stalls

def tick(program, forwarding):     # 검산: 한 사이클씩 진행하며 아직 값을 못 내는 앞 명령이 있으면 기다린다
    cycle, busy, waiting = 2, [], list(program)
    while waiting:
        cycle += 1
        if not any(cycle < until for reg, until in busy if reg in reads(*waiting[0]) and reg):
            op, rd = waiting.pop(0)[:2]
            busy += [(rd, cycle + (3 if not forwarding else 1 + (op == "lw")))] if op != "sw" else []
    return cycle + 2

check((10 / 4, 10 * CLOCK_A), (2.5, 20))      # 판서 예제: 4명령 10사이클의 CPI 와 시간
check(8 * CLOCK_B, 24)
rd, rs1, imm = decode_addi(WORD)
result = (X5 + imm) & 0xffffffff
print(f"{WORD:#010x} → addi x{rd},x{rs1},{imm} : x{rd} = {signed(result, 32)} = {result:#010x}")
assert (imm & 0xfff) << 20 | rs1 << 15 | rd << 7 | 0x13 == WORD       # 다시 인코딩해 되돌아오는지 본다
total, exact = sum(ADD4), sum(signed(v, 4) for v in ADD4)
bits = total & 15
overflow = int(signed(bits, 4) != exact)
print(f"{ADD4[0]:04b} + {ADD4[1]:04b} = {bits:04b} : 부호 있는 값 {signed(bits, 4)}, 올림 {total >> 4}, 오버플로 {overflow}")
assert overflow == (((ADD4[0] ^ bits) & (ADD4[1] ^ bits)) >> 3)       # 부호 비트만 보는 판정과 비교한다
registers, memory = execute(PROGRAM, MEMORY)
print(f"명령열의 결과: x5={registers[5]}, x6={registers[6]}, 메모리 {memory}")
times = {}
for forwarding, clock in ((True, CLOCK_FORWARD), (False, CLOCK_STALL)):
    print(f"포워딩 {'있음' if forwarding else '없음'}")
    count, stalls = cycles(PROGRAM, forwarding, show=True)
    times[forwarding] = count * clock
    print(f"  {count}사이클 × {clock}ps = {count * clock}ps")
    assert count == 5 + len(PROGRAM) - 1 + stalls == tick(PROGRAM, forwarding)
print("명령 수 N   A(ns)     B(ns)     B/A")
for n in (4, 20, 100, 10000):
    a, b = CLOCK_A * (4 + (1 + STALL_A) * n), CLOCK_B * (4 + (1 + STALL_B) * n)
    print(f"{n:7d} {a:9.1f} {b:9.1f}   {b / a:.3f}")
assert times[True] < times[False], "이 명령열에서는 포워딩이 손해다"
print(f"PASS 값은 구현과 무관하고, 시간은 포워딩이 {times[False] / times[True]:.2f}배 빠르다")
