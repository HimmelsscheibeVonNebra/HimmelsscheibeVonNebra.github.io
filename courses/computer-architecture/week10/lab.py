# 10주차 · 타이머 인터럽트의 진입과 복귀, 의존성 그래프로 본 명령어 수준 병렬성
from itertools import product

ARRIVALS = [2, 3]          # 명령을 이만큼 실행한 뒤 인터럽트가 도착한다
MASK_ON_ENTRY = True       # 핸들러에 들어갈 때 다음 인터럽트를 막는가
RENAME = True              # 이름만 겹치는 의존을 이름 바꾸기로 없애는가
CODE = {32: "x5 += 1", 36: "x5 += 1", 40: "x6 = x5 + x5",
        128: "x5 보관", 132: "복귀 상태 옮김", 136: "인터럽트 허용", 140: "x5 = 0 (처리)",
        144: "막고 복귀 상태 되돌림", 148: "x5 되돌림", 152: "복귀(mret)"}
PROGRAM = [("lw  x5,0(x1)", "x5", ["x1"], 2), ("add x6,x5,x2", "x6", ["x5", "x2"], 1),   # (글, 쓰기, 읽기, 사이클)
           ("add x7,x5,x3", "x7", ["x5", "x3"], 1), ("add x8,x6,x7", "x8", ["x6", "x7"], 1)]


def check(actual, expected):
    assert actual == expected, f"기댓값 {expected!r}, 실제값 {actual!r}"
    print(f"PASS {actual!r}")

saved = state = (40, "user")                          # 판서 예제: 보관, 진입, 복귀
state = (128, "kernel")
check(state, (128, "kernel"))
state = saved
check(state, (40, "user"))

def run(arrivals, show=False, limit=40):
    state, saved, enabled, pending = (32, "user"), None, True, 0
    x5, x6, stack = 5, 0, []
    for step in range(limit):
        pending += arrivals.count(step)
        if pending and enabled:                       # 명령 사이에서만 받아들인다
            pending, saved, state = pending - 1, state, (128, "kernel")
            enabled = not MASK_ON_ENTRY
            if show: print(f"  -- 인터럽트: {saved} 보관, PC 128 kernel 로 진입")
        if state[0] == 44:
            return state, x5, x6
        pc, mode = state
        state = (pc + 4, mode)
        if pc < 40: x5 += 1
        elif pc == 40: x6 = x5 + x5
        elif pc == 128: stack.append(x5)
        elif pc == 132: stack.append(saved)
        elif pc == 136: enabled = True
        elif pc == 140: x5 = 0
        elif pc in (144, 148) and not stack: break    # 되돌릴 것이 남아 있지 않다
        elif pc == 144: enabled, saved = False, stack.pop()
        elif pc == 148: x5 = stack.pop()
        elif pc == 152: state, enabled = saved, True  # PC 와 모드를 함께 되돌린다
        if show: print(f"{step:4d}  PC {pc:3d} {mode:6s} x5={x5} x6={x6:<2d} 보관={saved}  {CODE[pc]}")
    return None                                       # 사용자 프로그램으로 돌아오지 못했다

def depends(program):                                 # 뒤 명령 j 가 기다려야 하는 앞 명령들
    waits = []
    for j, (_, dest, reads, _) in enumerate(program):
        need = {max(i for i in range(j) if program[i][1] == r) for r in reads if r in [p[1] for p in program[:j]]}
        if not RENAME:                                # 같은 이름에 다시 쓰기: 앞의 읽기와 쓰기가 끝나야 한다
            need |= {i for i in range(j) if dest == program[i][1] or dest in program[i][2]}
        waits.append(need)
    return waits

def schedule(program, width):                         # 준비된 명령을 사이클마다 width 개까지 시작한다
    waits, start, now = depends(program), {}, 0
    while len(start) < len(program):
        ready = [j for j in range(len(program)) if j not in start
                 and all(i in start and start[i] + program[i][3] <= now for i in waits[j])]
        start.update((j, now) for j in ready[:width])
        now += 1
    return [start[j] for j in range(len(program))], max(start[j] + p[3] for j, p in enumerate(program))

print("시각  실행한 명령과 실행 뒤의 상태")
result, quiet = run(ARRIVALS, show=True), run([])
print(f"인터럽트가 없을 때 {quiet}, 있을 때 {result}")
assert run([2]) == quiet == ((44, "user"), 7, 14), "인터럽트 한 번의 앞뒤로 사용자 상태가 달라졌다"
assert result == quiet, "겹친 인터럽트에서 사용자 상태를 되찾지 못했다"
print("시작 폭   각 명령의 시작 시각   끝나는 데 걸린 사이클")
for width in (1, 2, len(PROGRAM)):
    (start, total), waits = schedule(PROGRAM, width), depends(PROGRAM)   # 가능한 시작 시각을 모두 시험해 비교한다
    best = min(max(s + p[3] for s, p in zip(t, PROGRAM)) for t in product(range(6), repeat=len(PROGRAM))
               if all(t.count(v) <= width for v in t) and all(t[i] + PROGRAM[i][3] <= t[j] for j in range(len(t)) for i in waits[j]))
    print(f"{width:4d}      {start}          {total}")
    assert total == best
print(f"PASS 인터럽트 뒤에도 x5=7, x6=14 와 사용자 PC 를 되찾고, 폭 {len(PROGRAM)} 에서도 {total}사이클보다 줄지 않는다")
