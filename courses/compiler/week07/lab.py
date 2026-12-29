# 7주차 · 프레임과 호출 규약: 임시 값은 프레임의 칸에, 인자는 레지스터에, 결과는 %eax 에
ARGS = ("%edi", "%esi", "%edx", "%ecx", "%r8d", "%r9d")
SHAPES = [(0, 1), (0, 2), (1, 2), (2, 2), (3, 2), (3, 3)]        # (지역 슬롯 수, peak)
CALLEES = {"dec": lambda n: n - 1, "diff": lambda a, b: a - b}
# return 10 - dec(4);        와        return 4 + diff(8, 2);     의 main (지역 슬롯 0개)
MAIN_A = [("const", 10), ("const", 4), ("call", "dec", 1), ("sub",), ("ret",)]
MAIN_B = [("const", 4), ("const", 8), ("const", 2), ("call", "diff", 2), ("add",), ("ret",)]

def frame_bytes(slots, peak):            # 4바이트 칸을 세고 16의 배수로 올린다
    return (4 * (slots + peak) + 15) // 16 * 16

def cell(index):                         # 칸 번호 -> %rbp 기준 주소
    return f"{-4 * (index + 1)}(%rbp)"

def run(code, nslots=0):
    mem, reg, depth = {}, {"%eax": "?"}, 0
    tmp = lambda i: cell(nslots + i)     # 임시 칸은 지역 슬롯 바로 뒤에 놓인다
    for ins in code:
        op = ins[0]
        if op == "const":
            mem[tmp(depth)] = ins[1]
            depth += 1
        elif op in ("add", "sub"):
            left, right = mem[tmp(depth - 2)], mem.pop(tmp(depth - 1))
            reg["%eax"] = left + right if op == "add" else left - right
            mem[tmp(depth - 2)] = reg["%eax"]
            depth -= 1
        elif op == "call":
            name, count = ins[1], ins[2]
            base = depth - count         # 인자 묶음이 시작하는 임시 칸
            for i in range(count):
                reg[ARGS[i]] = mem.pop(tmp(base + i))
            print(f"    call 직전: 깊이 {depth}, base {base}, 인자 "
                  + ", ".join(f"{ARGS[i]}={reg[ARGS[i]]}" for i in range(count)) + f", 남은 칸 {mem}")
            reg["%eax"] = CALLEES[name](*(reg[ARGS[i]] for i in range(count)))   # 피호출자가 %eax 를 덮어쓴다
            mem[tmp(base)] = reg["%eax"]                                         # 결과는 인자 묶음의 첫 칸으로
            depth = base + 1
            print(f"    call 직후: %eax={reg['%eax']}, 칸 {mem}")
        elif op == "ret":
            reg["%eax"] = mem.pop(tmp(depth - 1))
            return reg["%eax"]

print("slots peak  필요  프레임   s0 주소      t0 주소")
table = {}
for slots, peak in SHAPES:
    table[slots, peak] = frame_bytes(slots, peak)
    print(f"{slots:>5} {peak:>4} {4 * (slots + peak):>5} {table[slots, peak]:>7}   "
          f"{cell(0) if slots else '-':<12} {cell(slots)}")
assert table[1, 2] == 16 and table[3, 2] == 32 and table[2, 2] == 16 and table[3, 3] == 32
assert cell(0) == "-4(%rbp)" and cell(3) == "-16(%rbp)"

print("[A] return 10 - dec(4);")
a = run(MAIN_A)
print("[B] return 4 + diff(8, 2);")
b = run(MAIN_B)
print(f"반환값 A={a}, B={b}")
assert (a, b) == (7, 10)
print("PASS 프레임은 16의 배수(12->16, 20->32), 10-dec(4)=7, 4+diff(8,2)=10 에서 왼쪽 값은 칸에 남는다")
