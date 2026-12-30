# 13주차: 표로 쓴 상태 기계와 협조형(실행 완료형) 스케줄러 — 긴 작업을 쪼개면 지연이 준다
# (현재 상태, 사건) → 다음 상태.  표에 없는 조합은 무시한다
TABLE = {("OFF", "press"): "ON", ("ON", "press"): "BLINK", ("BLINK", "press"): "OFF",
         ("ON", "timeout"): "OFF", ("BLINK", "timeout"): "OFF"}
EVENTS = ["press", "press", "timeout", "timeout", "press", "press", "press"]
# (작업, 주기 ms, 실행 시간 ms).  표의 위쪽이 먼저 검사된다
TASKS = [("센서", 10, 2), ("표시", 50, 8), ("통신", 100, 15)]
SPLIT = [("센서", 10, 2), ("표시", 50, 8), ("통신1", 100, 5), ("통신2", 100, 5), ("통신3", 100, 5)]
TOTAL_MS = 200


def run_fsm(events, state="OFF"):
    path = [state]
    for event in events:
        state = TABLE.get((state, event), state)
        path.append(state)
    return path


def schedule(tasks):
    """기한이 된 작업 중 표에서 가장 위의 것을 끝까지 실행한다.  (작업별 최대 시작 지연, 실행 기록)"""
    due = {name: 0 for name, _, _ in tasks}
    worst = {name: 0 for name, _, _ in tasks}
    t, log, busy = 0, [], 0
    while t < TOTAL_MS:
        for name, period, cost in tasks:
            if due[name] <= t:
                worst[name] = max(worst[name], t - due[name])
                log.append((t, name))
                t += cost                          # 선점이 없다: 끝날 때까지 다른 작업은 기다린다
                busy += cost
                due[name] += period
                break
        else:
            t += 1                                 # 할 일이 없으면 다음 틱까지 쉰다
    return worst, log, busy


path = run_fsm(EVENTS)
print("사건      → 상태")
for event, state in zip(EVENTS, path[1:]):
    print(f"  {event:<8}→ {state}")
worst, log, busy = schedule(TASKS)
worst2, log2, busy2 = schedule(SPLIT)
print("처음 40 ms 의 실행 기록 (시작 시각, 작업)")
print("  통신 한 덩어리:", [item for item in log if item[0] < 40])
print("  통신 세 조각  :", [item for item in log2 if item[0] < 40])
print("작업   주기  최대 시작 지연(한 덩어리)  (세 조각)")
for name, period, _ in TASKS:
    print(f"{name}  {period:>5} {worst[name]:>12} ms {worst2.get(name, worst2.get(name + '1')):>14} ms")
util = sum(cost / period for _, period, cost in TASKS)
print(f"CPU 이용률 = {util:.0%}, {TOTAL_MS} ms 중 실제 실행 {busy} ms")

assert path == ["OFF", "ON", "BLINK", "OFF", "OFF", "ON", "BLINK", "OFF"]
assert worst == {"센서": 7, "표시": 2, "통신": 12} and worst2["센서"] == 2
assert abs(util - 0.51) < 1e-9 and busy == busy2 == 102
print("PASS 상태 기계는 OFF 로 돌아오고, 통신 15 ms 를 5 ms 세 조각으로 나누면 센서의 최대 지연이 7 → 2 ms 가 된다")
