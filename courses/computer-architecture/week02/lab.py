# 2주차 · 소형 RV32I 해석기로 배열 합 루프를 한 명령씩 추적한다
import random

ARRAY = [3, 5]         # 주소 0 부터 4바이트 간격으로 놓는 워드
COUNT = 2              # x5 에 넣는 반복 횟수
STEP = 4               # x6 을 늘리는 바이트 수
BRANCH = -16           # bne 의 바이트 오프셋
MAX_STEPS = 2000       # 끝나지 않는 루프를 막는 한도


def text(op, rd, rs1, operand):
    if op == "lw":
        return f"lw x{rd},{operand}(x{rs1})"
    if op == "bne":
        return f"bne x{rd},x{rs1},{operand}"
    return f"{op} x{rd},x{rs1},{'x' if op == 'add' else ''}{operand}"


def run(program, memory, trace=False):
    registers = [0] * 32
    pc = steps = 0
    while 0 <= pc < len(program) * 4:
        steps += 1
        if steps > MAX_STEPS:
            raise RuntimeError(f"{MAX_STEPS}개를 실행해도 끝나지 않는다")
        here = pc
        op, rd, rs1, operand = program[pc // 4]
        if op == "bne":
            pc += operand if registers[rd] != registers[rs1] else 4
        else:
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
        if trace:
            x5, x6, x7, a0 = (registers[i] for i in (5, 6, 7, 10))
            print(f"{steps:4d} {here:4d}  {text(op, rd, rs1, operand):15s} {x5:3d} {x6:3d} {x7:3d} {a0:4d}  {pc:4d}")
    run.steps = steps
    return registers


def sum_program(count):  # x5: 남은 워드 수, x6: 바이트 주소, x10(a0): 합
    return [("addi", 5, 0, count), ("lw", 7, 6, 0), ("add", 10, 10, 7),
            ("addi", 6, 6, STEP), ("addi", 5, 5, -1), ("bne", 5, 0, BRANCH)]


def end_program(count):  # 개수 대신 끝 주소 x5 = 4n 과 비교하는 판본
    return [("addi", 5, 0, 4 * count), ("lw", 7, 6, 0), ("add", 10, 10, 7), ("addi", 6, 6, 4), ("bne", 6, 5, -12)]


def words(values):
    return {4 * i: v for i, v in enumerate(values)}


print("순서   PC  명령             x5  x6  x7   a0  다음 PC")
registers = run(sum_program(COUNT), words(ARRAY), trace=True)
print(f"결과: a0={registers[10]}, x6={registers[6]}, 실행 명령 {run.steps}개 (1+5n = {1 + 5 * COUNT})")
assert (registers[0], registers[5], registers[6], registers[10]) == (0, 0, 4 * len(ARRAY), sum(ARRAY)), "배열 전체의 합이 아니다"
assert run.steps == 1 + 5 * COUNT, "명령 수가 1+5n 이 아니다"

print("  n  개수를 세는 루프  끝 주소와 비교하는 루프")
rng = random.Random(2)
for n in (1, 2, 5, 10, 100):
    data = [rng.randrange(2 ** 32) for _ in range(n)]
    answers, lengths = [], []
    for program in (sum_program(n), end_program(n)):
        answers.append(run(program, words(data))[10])
        lengths.append(run.steps)
    print(f"{n:3d}  {lengths[0]:4d}개            {lengths[1]:4d}개")
    assert answers == [sum(data) % 2 ** 32] * 2 and lengths == [1 + 5 * n, 1 + 4 * n]
print(f"PASS 배열 합 a0={registers[10]}, 마지막 주소 x6={registers[6]}")
