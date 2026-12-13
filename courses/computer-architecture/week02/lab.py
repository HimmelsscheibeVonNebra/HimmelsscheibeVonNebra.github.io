def run(program, memory):
    registers = [0] * 32
    pc = 0
    while 0 <= pc < len(program) * 4:
        op, rd, rs1, operand = program[pc // 4]
        if op == "bne":
            pc += operand if registers[rd] != registers[rs1] else 4
            continue
        if op == "lw":
            value = memory[registers[rs1] + operand]
        elif op == "add":
            value = registers[rs1] + registers[operand]
        elif op == "addi":
            value = registers[rs1] + operand
        else:
            raise ValueError(f"지원하지 않는 명령: {op}")
        if rd != 0:
            registers[rd] = value & 0xffffffff
        pc += 4
    return registers


# x5: remaining words, x6: byte address, x10 (a0): sum.
program = [
    ("addi", 5, 0, 2),
    ("lw", 7, 6, 0),
    ("add", 10, 10, 7),
    ("addi", 6, 6, 4),
    ("addi", 5, 5, -1),
    ("bne", 5, 0, -16),
]
registers = run(program, {0: 3, 4: 5})
assert (registers[0], registers[5], registers[6], registers[10]) == (0, 0, 8, 8)
print("PASS 배열 합 a0=8, 마지막 주소 x6=8")
