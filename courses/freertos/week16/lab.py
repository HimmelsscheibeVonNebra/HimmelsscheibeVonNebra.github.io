# 16주차: tickless idle 의 슬립 시간 계산과 평균 전류, SMP 에서 동시에 실행되는 태스크
SIM_TICKS = 1000                        # 틱 주파수 1 kHz 에서 1초
TASKS = {"측정": 100, "표시": 250}      # 주기(틱).  깨어날 때마다 1틱 일하고 xTaskDelayUntil 로 잔다
POLL = {"버튼 폴링": 10}
EXPECTED_IDLE = 2                       # configEXPECTED_IDLE_TIME_BEFORE_SLEEP: 이보다 짧으면 틱을 멈추지 않는다
I_RUN, I_SLEEP = 10.0, 0.02             # 동작·슬립 전류 mA (예시 값)
TICK_COST = 0.05                        # 틱 인터럽트만 처리하고 다시 잘 때 깨어 있는 시간(틱의 비율, 모형 값)
BATTERY_MAH = 1000


def simulate(periods, mode, irq_at=None):
    """mode: 'run'(재우지 않음), 'idle'(idle 훅에서 재움, 틱은 계속), 'tickless'.  (깨어 있는 비율, 깬 횟수, 슬립 구간)"""
    next_wake = {name: 0 for name in periods}           # 지연 리스트: 태스크마다 깨어날 틱
    tick, awake, wakeups, sleeps = 0, 0.0, 0, []
    while tick < SIM_TICKS:
        due = [name for name in periods if next_wake[name] <= tick]
        if due or tick == irq_at:
            for name in due:
                next_wake[name] += periods[name]
            awake, wakeups, tick = awake + 1, wakeups + 1, tick + 1
            continue
        idle = min(min(next_wake.values()), SIM_TICKS) - tick           # 예상 idle 시간
        if irq_at is not None and tick < irq_at < tick + idle:
            idle = irq_at - tick                                        # 인터럽트가 먼저 깨웠다
        if mode == "tickless" and idle >= EXPECTED_IDLE:
            sleeps.append((tick, idle))
            tick += idle                                                # 깨어난 뒤 vTaskStepTick(잔 틱 수)
        else:
            awake += 1 if mode == "run" else TICK_COST
            wakeups, tick = wakeups + 1, tick + 1
    return awake / SIM_TICKS, wakeups, sleeps


def battery(ratio):
    average = I_RUN * ratio + I_SLEEP * (1 - ratio)
    return average, BATTERY_MAH / average


def smp_running(ready_priorities, cores, run_multiple_priorities):
    chosen = sorted(ready_priorities, reverse=True)[:cores]
    return chosen if run_multiple_priorities else [p for p in chosen if p == chosen[0]]


print("구성                     깬 횟수  깨어 있는 비율  평균 전류(mA)  수명(시간)")
rows = {}
for label, periods, mode in (("슬립 없음", TASKS, "run"), ("idle 훅 슬립", TASKS, "idle"), ("tickless", TASKS, "tickless"),
                             ("tickless + 10틱 폴링", {**TASKS, **POLL}, "tickless")):
    ratio, wakeups, sleeps = simulate(periods, mode)
    rows[label] = (wakeups, round(ratio, 4), round(battery(ratio)[1]))
    print(f"{label:<20} {wakeups:>6} {ratio:>12.4f} {battery(ratio)[0]:>12.3f} {battery(ratio)[1]:>10.0f}")
sleeps = simulate(TASKS, "tickless")[2]
print("tickless 의 처음 슬립 구간 (시작 틱, 잔 틱 수):", sleeps[:4])
early = simulate(TASKS, "tickless", irq_at=40)[2]
print("40틱에 인터럽트가 오면:", early[:3])
print("준비 우선순위 [3, 2, 2, 1], 코어 2개 → 동시에 실행:", smp_running([3, 2, 2, 1], 2, True),
      "/ configRUN_MULTIPLE_PRIORITIES 0:", smp_running([3, 2, 2, 1], 2, False))

assert rows["슬립 없음"] == (1000, 1.0, 100) and rows["idle 훅 슬립"] == (1000, 0.0614, 1580)
assert rows["tickless"] == (12, 0.012, 7155) and rows["tickless + 10틱 폴링"] == (100, 0.1, 982)
assert sleeps[:3] == [(1, 99), (101, 99), (201, 49)] and early[:2] == [(1, 39), (41, 59)]
assert smp_running([3, 2, 2, 1], 2, True) == [3, 2] and smp_running([3, 2, 2, 1], 2, False) == [3]
print("PASS 1초에 깨는 횟수 1000 → 12, 수명 1580 → 7155시간, 10틱 폴링 하나로 982시간까지 떨어진다")
