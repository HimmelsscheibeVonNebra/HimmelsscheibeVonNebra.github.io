# 11주차: 단일 테이프 튜링 기계 시뮬레이터. { 0^n 1^n | n ≥ 0 } 을 판정하고 형상을 추적한다.
from itertools import product

BLANK = "_"
# 전이 = {(상태, 읽은 기호): (다음 상태, 쓸 기호, 이동 L/R)}.  표에 없는 경우는 거부하고 멈춘다.
DELTA = {
    ("q0", "0"): ("q1", "X", "R"),      # 맨 왼쪽 0 을 X 로 지우고 짝이 될 1 을 찾으러 간다
    ("q0", "Y"): ("q3", "Y", "R"),      # 0 이 더 없다: 남은 것이 Y 뿐인지 확인한다
    ("q0", BLANK): ("acc", BLANK, "R"),
    ("q1", "0"): ("q1", "0", "R"), ("q1", "Y"): ("q1", "Y", "R"),
    ("q1", "1"): ("q2", "Y", "L"),      # 짝이 되는 1 을 Y 로 바꾸고 돌아간다
    ("q2", "0"): ("q2", "0", "L"), ("q2", "Y"): ("q2", "Y", "L"),
    ("q2", "X"): ("q0", "X", "R"),
    ("q3", "Y"): ("q3", "Y", "R"), ("q3", BLANK): ("acc", BLANK, "R"),
}
TRACE_INPUT = "0011"
MAX_STEPS = 10_000


def run(w, trace=False):
    """(수락 여부, 걸음 수, 형상 목록) 을 돌려준다. 형상은 '왼쪽 [상태] 머리 아래부터' 꼴이다."""
    tape, head, state, steps, configs = dict(enumerate(w)), 0, "q0", 0, []
    while True:
        if trace:
            right = max(max(tape, default=0), head)
            cells = "".join(tape.get(i, BLANK) for i in range(right + 1))
            configs.append(f"{cells[:head]}[{state}]{cells[head:]}")
        key = (state, tape.get(head, BLANK))
        if state == "acc" or key not in DELTA:
            return state == "acc", steps, configs
        state, tape[head], move = DELTA[key]
        head = max(head + (1 if move == "R" else -1), 0)      # 왼쪽 끝에서는 제자리에 머문다
        steps += 1
        assert steps <= MAX_STEPS, "걸음 수 상한을 넘었다"


ok, steps, configs = run(TRACE_INPUT, trace=True)
print(f"입력 {TRACE_INPUT} 의 형상 추적 ({steps}걸음)")
for k, c in enumerate(configs):
    print(f"  {k:>2}: {c}")
assert ok and steps == 13

print("  n  입력 길이  걸음 수")
table = []
for n in range(7):
    ok, steps, _ = run("0" * n + "1" * n)
    table.append(steps)
    print(f"{n:>3} {2 * n:>8} {steps:>8}")
    assert ok
assert table == [2 * n * n + 2 * n + 1 for n in range(7)]      # 걸음 수가 n 의 제곱에 비례해 늘어난다

words = ["".join(p) for k in range(9) for p in product("01", repeat=k)]
assert all(run(w)[0] == (w == "0" * (len(w) // 2) + "1" * (len(w) // 2)) for w in words)
rejected = ["001", "0101", "10"]
print("거부 예:", {w: run(w)[1] for w in rejected}, "(값은 멈출 때까지의 걸음 수)")
print(f"PASS 문자열 {len(words)}개를 모두 멈추면서 옳게 판정, 0^n1^n 의 걸음 수 = 2n²+2n+1")
