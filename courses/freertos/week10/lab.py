# 10주차: 소프트웨어 타이머 — 데몬 태스크, 명령 큐, 만료 시각 순으로 정렬된 활성 타이머 리스트
TIMERS = {"LED": (3, True), "무입력": (5, False)}        # 이름: (주기 틱, 자동 재적재 여부)
COMMANDS = {0: [("start", "LED"), ("start", "무입력")],   # 틱: 그 틱에 응용 태스크가 보낸 명령
            2: [("reset", "무입력")], 4: [("reset", "무입력")], 7: [("reset", "무입력")], 14: [("stop", "LED")]}
BUSY = (8, 11)          # 데몬보다 우선순위가 높은 태스크가 CPU 를 쓰는 구간 [8, 11)
TICKS = 20


def simulate(commands, busy=None):
    queue, active, fired = [], {}, []                 # 명령 큐, 활성 리스트 {이름: 만료 틱}, 콜백 기록
    for tick in range(TICKS):
        for command in commands.get(tick, []):
            queue.append((tick, *command))            # 명령에는 보낸 시각이 함께 실린다
        if busy and busy[0] <= tick < busy[1]:
            continue                                  # 데몬 태스크가 실행되지 못한다
        while queue:                                  # 데몬: 명령 처리
            sent, kind, name = queue.pop(0)
            if kind == "stop":
                active.pop(name, None)
            else:                                     # start 와 reset: 보낸 시각 + 주기로 만료 시각을 다시 잡는다
                active[name] = sent + TIMERS[name][0]
        for name, expiry in sorted(active.items(), key=lambda item: item[1]):
            period, auto = TIMERS[name]
            while name in active and active[name] <= tick:
                fired.append((name, active[name], tick))          # (타이머, 예정 틱, 콜백이 실행된 틱)
                if auto:
                    active[name] += period            # 다음 만료는 예정 시각 기준 → 누적 오차가 없다
                else:
                    del active[name]                  # 원샷: 휴면 상태로
    return fired


ideal = simulate(COMMANDS)
loaded = simulate(COMMANDS, busy=BUSY)
print("타이머    예정  콜백 실행  지연   (바쁜 구간 [8, 11) 이 있을 때)")
for name, due, ran in loaded:
    print(f"  {name:<6} {due:>4} {ran:>8} {ran - due:>6}")
no_reset = simulate({0: [("start", "무입력")]})
print("리셋이 없을 때 '무입력' 타이머:", no_reset)
toggles = {}
for name, due, ran in ideal:                          # 콜백 하나를 여러 타이머가 함께 쓰고, 타이머 ID 로 구분
    toggles[name] = toggles.get(name, 0) + 1
print("콜백 호출 횟수(타이머 ID 별):", toggles)

assert [f for f in ideal if f[0] == "LED"] == [("LED", t, t) for t in (3, 6, 9, 12)]
assert ("무입력", 12, 12) in ideal and no_reset == [("무입력", 5, 5)]
assert [(due, ran) for name, due, ran in loaded if name == "LED"] == [(3, 3), (6, 6), (9, 11), (12, 12)]
assert toggles == {"LED": 4, "무입력": 1}
print("PASS 리셋 3번으로 만료가 5 → 12틱으로 밀리고, 데몬이 밀리면 콜백은 늦지만(9 → 11) 다음 주기는 12 그대로")
