# 4주차: 고정 우선순위 선점 스케줄러 — 틱 단위 추적, 타임 슬라이싱 켜기/끄기
# 태스크: (이름, 우선순위, 한 번에 실행하는 틱 수, 그 뒤 블록하는 틱 수).  블록 0 = 블록하지 않는 연속 태스크
TASKS = [("H", 3, 1, 4), ("M", 2, 2, 6), ("A", 1, 1, 0), ("B", 1, 1, 0)]
TICKS = 16


def simulate(tasks, time_slicing, preemption=True):
    wake = {name: 0 for name, *_ in tasks}            # 준비 상태가 되는 틱
    left = {name: run for name, _, run, _ in tasks}   # 이번 실행에서 남은 틱
    prio = {name: p for name, p, *_ in tasks}
    info = {name: (run, block) for name, _, run, block in tasks}
    last = {}                                         # 우선순위별로 마지막에 고른 태스크의 위치
    current, trace = None, ""
    for tick in range(TICKS):
        ready = [name for name, *_ in tasks if wake[name] <= tick]
        top = max(prio[name] for name in ready)
        same = [name for name in ready if prio[name] == top]
        keep = current in ready and (prio[current] == top or not preemption)
        if keep and not (time_slicing and preemption and len(same) > 1):
            pass                                      # 문맥 전환 없음
        else:                                         # 준비 리스트에서 다음 항목을 고른다(순환)
            order = [name for name, p, *_ in tasks if p == top]
            start = last.get(top, -1)
            for step in range(1, len(order) + 1):
                candidate = order[(start + step) % len(order)]
                if candidate in same:
                    current, last[top] = candidate, (start + step) % len(order)
                    break
        trace += current
        left[current] -= 1
        run, block = info[current]
        if left[current] == 0:
            left[current] = run
            if block:
                wake[current] = tick + 1 + block      # 다음 틱부터 block 틱 동안 블록
                current = None
    return trace


on = simulate(TASKS, time_slicing=True)
off = simulate(TASKS, time_slicing=False)
coop = simulate(TASKS, time_slicing=False, preemption=False)
print("틱                 ", "".join(f"{t % 10}" for t in range(TICKS)))
print("타임 슬라이싱 켬   ", on)
print("타임 슬라이싱 끔   ", off)
print("협조형(선점 끔)    ", coop)
print("태스크별 실행 틱 수(켬/끔):")
for name, *_ in TASKS:
    print(f"  {name}: {on.count(name):>2} / {off.count(name):>2}")

assert on == "HMMABHABAMHMBABH"
assert off == "HMMAAHBBBMHMAAAH"
assert coop == "HMM" + "A" * 13                # 연속 태스크 A 가 taskYIELD 를 부르지 않으면 아무도 못 끼어든다
assert on.count("H") == 4 and on.count("A") == on.count("B") == 4
assert [i for i, c in enumerate(on) if c == "H"] == [0, 5, 10, 15]
print("PASS 16틱 추적: H 는 5틱마다 선점, 같은 우선순위 A·B 는 슬라이싱을 켜야 틱마다 교대")
