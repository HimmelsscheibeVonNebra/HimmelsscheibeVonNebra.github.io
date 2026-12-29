# 4주차 실습: 수업용 8비트 가상 CPU (명령당 2바이트: opcode, operand)
PROGRAM = "10 81 30 80 20 81 10 80 31 82 20 80 51 10 50 00 FF 00"   # 3+2+1 누적
DATA = {0x80: 3, 0x81: 0, 0x82: 1}        # n, total, 상수 1
NAMES = {0x40: "LDI", 0x10: "LDA", 0x20: "STA", 0x30: "ADD",
         0x31: "SUB", 0x50: "JMP", 0x51: "JZ", 0xFF: "HLT"}

def run(program, data, limit=500, show=True):
    mem = [0] * 256
    code = bytes.fromhex(program)
    mem[:len(code)] = code
    for address, value in data.items():
        mem[address] = value
    pc, acc, z, count = 0, 0, 1, 0
    while count < limit:
        at = pc
        op, arg = mem[pc], mem[(pc + 1) & 255]      # 인출
        pc = (pc + 2) & 255
        count += 1
        if op not in NAMES:                          # 해독
            raise ValueError(f"주소 {at:02X}: 알 수 없는 opcode {op:02X}")
        if op == 0x40:                               # 실행
            acc = arg
        elif op == 0x10:
            acc = mem[arg]
        elif op == 0x20:
            mem[arg] = acc
        elif op == 0x30:
            acc = (acc + mem[arg]) & 255
        elif op == 0x31:
            acc = (acc - mem[arg]) & 255
        elif op == 0x50:
            pc = arg
        elif op == 0x51 and z == 1:
            pc = arg
        if op in (0x40, 0x10, 0x30, 0x31):           # Z는 ACC를 바꾸는 명령만 갱신
            z = int(acc == 0)
        if show:
            print(f"  {count:>2}  {at:02X}  {NAMES[op]:<3} {arg:02X}   PC={pc:02X} ACC={acc:>3} Z={z}"
                  f"  M[80]={mem[0x80]} M[81]={mem[0x81]}")
        if op == 0xFF:
            return {"pc": pc, "acc": acc, "z": z, "count": count, "mem": mem}
    raise RuntimeError("명령 수 한도를 넘었다 (무한 반복?)")

print("[1] 직선 프로그램: LDI 07 / ADD 80 / STA 81 / HLT, M[80]=5")
print("   #  주소 명령     실행 직후 상태")
s1 = run("40 07 30 80 20 81 FF 00", {0x80: 5})
assert (s1["pc"], s1["acc"], s1["z"], s1["mem"][0x81]) == (8, 12, 0, 12)

print("[2] 반복 프로그램: total ← total + n, n ← n − 1, n = 0 이면 정지")
print("   #  주소 명령     실행 직후 상태")
s2 = run(PROGRAM, DATA)
n = DATA[0x80] or 256                   # n=0 으로 시작하면 255, 254, … 로 256바퀴를 돈다
print(f"  실행한 명령 {s2['count']}개, M[81]={s2['mem'][0x81]}, 마지막 ACC={s2['acc']}, PC={s2['pc']:02X}")

assert s2["mem"][0x81] == sum(range(1, n + 1)) % 256 and s2["mem"][0x80] == 0
assert s2["count"] == 8 * n and s2["pc"] == 0x12 and s2["acc"] == 0 and s2["z"] == 1
wrap = run("10 80 30 81 20 82 FF 00", {0x80: 250, 0x81: 10}, show=False)
assert wrap["mem"][0x82] == 4      # 250 + 10 = 260 → mod 256
print("PASS 가상 CPU가 직선 프로그램(7+5=12)과 반복 프로그램(3+2+1=6)을 실행")
