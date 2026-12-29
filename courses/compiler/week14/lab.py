# 14주차 · x86-64 백엔드: 검증된 깊이로 임시 칸을 정해 AT&T 어셈블리를 내고, 축소 CPU 로 실행해 본다
ALU = {"add": "addl", "sub": "subl", "mul": "imull"}
# (이름, 지역 슬롯 수, IR)  — IR 은 12주 형식 그대로
UNITS = [("return 2 + 3;", 0, ["const 2", "const 3", "add", "ret"]),
         ("return 10 - 4;", 0, ["const 10", "const 4", "sub", "ret"]),
         ("int n = 3; return n * 2;", 1, ["const 3", "store 0", "load 0", "const 2", "mul", "ret"]),
         ("return 2147483647 + 1;", 0, ["const 2147483647", "const 1", "add", "ret"])]

def cell(index):
    return f"{-4 * (index + 1)}(%rbp)"

def assembly(nslots, code):
    depth, peak, body = 0, 0, []
    tmp = lambda i: cell(nslots + i)                  # 깊이 d 의 임시 값은 지역 칸 뒤 d 번째 칸
    for ins in code:
        op, *arg = ins.split()
        if op == "const":
            body.append(f"movl ${arg[0]}, {tmp(depth)}"); depth += 1
        elif op == "load":                            # 메모리끼리는 한 명령으로 못 옮긴다: %eax 를 거친다
            body += [f"movl {cell(int(arg[0]))}, %eax", f"movl %eax, {tmp(depth)}"]; depth += 1
        elif op == "store":
            body += [f"movl {tmp(depth - 1)}, %eax", f"movl %eax, {cell(int(arg[0]))}"]; depth -= 1
        elif op in ALU:                               # 왼쪽 칸을 %eax 로, 오른쪽 칸과 연산, 결과는 왼쪽 칸에
            left, right = tmp(depth - 2), tmp(depth - 1)
            body += [f"movl {left}, %eax", f"{ALU[op]} {right}, %eax", f"movl %eax, {left}"]; depth -= 1
        elif op == "ret":
            body += [f"movl {tmp(depth - 1)}, %eax", "leave", "ret"]; depth -= 1
        peak = max(peak, depth)
    frame = (4 * (nslots + peak) + 15) // 16 * 16
    return ["pushq %rbp", "movq %rsp, %rbp", f"subq ${frame}, %rsp"] + body

def wrap(v):                                          # 32비트 레지스터에 남는 값(2의 보수)
    return (v + 2**31) % 2**32 - 2**31

def execute(lines):
    mem, eax = {}, None
    def read(x):
        return int(x[1:]) if x[0] == "$" else eax if x == "%eax" else mem[x]
    for line in lines[3:]:                            # 프롤로그 세 줄은 프레임을 잡을 뿐 값은 바꾸지 않는다
        op, _, rest = line.partition(" ")
        src, _, dst = rest.partition(", ")
        if op in ("leave", "ret"): continue
        old = read(dst) if op != "movl" else 0
        new = wrap({"movl": read(src), "addl": old + read(src), "subl": old - read(src), "imull": old * read(src)}[op])
        if dst == "%eax": eax = new
        else: mem[dst] = new
    return eax

results = []
for text, nslots, code in UNITS:
    lines = assembly(nslots, code)
    results.append(execute(lines))
    print(f"[{text}]  IR {len(code)}개 -> 어셈블리 {len(lines)}줄, %eax = {results[-1]}")
    for line in lines: print("    " + line)
first = assembly(0, UNITS[0][2])
assert first == ["pushq %rbp", "movq %rsp, %rbp", "subq $16, %rsp", "movl $2, -4(%rbp)", "movl $3, -8(%rbp)",
                 "movl -4(%rbp), %eax", "addl -8(%rbp), %eax", "movl %eax, -4(%rbp)", "movl -4(%rbp), %eax", "leave", "ret"]
assert "subl -8(%rbp), %eax" in assembly(0, UNITS[1][2])        # 왼쪽(10)에서 오른쪽(4)을 뺀다
assert "movl $3, -8(%rbp)" in assembly(1, UNITS[2][2])          # 지역 s0 이 -4, 첫 임시가 -8
assert results == [5, 6, 6, -2147483648]
print("PASS return 2 + 3 은 11줄·%eax 5, 10 - 4 = 6, n * 2 = 6, 32비트 덧셈은 2147483647 + 1 에서 감긴다")
