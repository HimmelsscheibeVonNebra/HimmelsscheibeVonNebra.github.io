# 13주차: 작은 만능 해석기 U 와 유한 표 위의 대각선 논법. 걸음 수 제한이 '정지 여부'를 가리지 못함을 본다.
# 프로그램은 카운터 x 하나를 쓰는 명령 목록이다. x 의 처음 값이 입력이다.
#   ("jz", t): x = 0 이면 t 번 명령으로   ("jmp", t)   ("dec",)   ("inc",)   ("acc",) 수락   ("rej",) 거부
PROGRAMS = [
    [("acc",)],                                                        # P0: 모두 수락
    [("jz", 2), ("rej",), ("acc",)],                                   # P1: x = 0 만 수락
    [("jz", 5), ("dec",), ("jz", 6), ("dec",), ("jmp", 0), ("acc",), ("rej",)],   # P2: 짝수만 수락
    [("jz", 3), ("inc",), ("jmp", 0), ("acc",)],                       # P3: x = 0 이면 수락, 아니면 영원히 돈다
    [("rej",)],                                                        # P4: 모두 거부
    [("jz", 4), ("dec",), ("jz", 4), ("acc",), ("rej",)],              # P5: x ≥ 2 만 수락
]
FUELS = [3, 8, 100]


def universal(i, x, fuel):
    """U(<P_i>, x): i 번 프로그램을 x 에 대해 fuel 걸음까지 흉내 낸다. 결과는 'A', 'R', '?'(아직 모른다)."""
    program, pc = PROGRAMS[i], 0
    for _ in range(fuel):
        op = program[pc]
        if op[0] == "acc":
            return "A"
        if op[0] == "rej":
            return "R"
        if op[0] == "jz":
            pc = op[1] if x == 0 else pc + 1
        elif op[0] == "jmp":
            pc = op[1]
        else:
            x += 1 if op[0] == "inc" else -1
            pc += 1
    return "?"


n = len(PROGRAMS)
for fuel in FUELS:
    table = [[universal(i, j, fuel) for j in range(n)] for i in range(n)]
    unknown = sum(row.count("?") for row in table)
    print(f"걸음 수 상한 {fuel:>3}: '?' 가 {unknown}칸")
    if fuel == FUELS[-1]:
        print("      입력 " + " ".join(str(j) for j in range(n)))
        for i, row in enumerate(table):
            print(f"  P{i}      " + " ".join(row))
assert [i for i, row in enumerate(table) if "?" in row] == [3]      # 남은 '?' 는 모두 P3 의 행이다

# 대각선 언어 D = { j | P_j 가 j 를 수락하지 않는다 }.  P3 은 3 에서 영원히 도므로 3 ∈ D 이다.
diagonal = [table[j][j] for j in range(n)]
D = [j for j in range(n) if diagonal[j] != "A"]
print("대각선 T[j][j]:", " ".join(diagonal), "→ D =", D)
for i in range(n):
    accepted = [j for j in range(n) if table[i][j] == "A"]
    differs = (i in D) != (i in accepted)
    print(f"  L(P{i}) ∩ {{0..{n - 1}}} = {accepted}: 입력 {i} 에서 D 와 {'다르다' if differs else '같다'}")
    assert differs                                                    # 어느 행도 D 와 같을 수 없다
assert D == [1, 3, 4]
print(f"PASS 프로그램 {n}개의 표에서 D = {D} 는 어느 L(P_i) 와도 다르고, P3 의 '?' 는 상한을 늘려도 남는다")
