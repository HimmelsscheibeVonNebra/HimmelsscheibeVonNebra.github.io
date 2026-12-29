# 2주차 실습: 프로세스 상태 기계 (CPU 1개)
# (현재 상태, 사건) → 다음 상태. 표에 없는 전이는 거부한다.
TRANSITIONS = {
    ("NEW", "admit"): "READY",
    ("READY", "dispatch"): "RUNNING",
    ("RUNNING", "timeout"): "READY",
    ("RUNNING", "io_wait"): "BLOCKED",
    ("BLOCKED", "io_done"): "READY",
    ("RUNNING", "exit"): "TERMINATED",
}
EVENTS = [
    ("A", "admit"), ("B", "admit"), ("A", "dispatch"),
    ("B", "dispatch"),                 # 거부: CPU 는 A 가 쓰는 중
    ("A", "io_wait"), ("B", "dispatch"),
    ("A", "dispatch"),                 # 거부: BLOCKED 에서 바로 RUNNING 으로 갈 수 없다
    ("A", "io_done"), ("B", "timeout"), ("A", "dispatch"), ("A", "exit"),
    ("B", "dispatch"), ("B", "exit"),
]


def simulate(events):
    state = {}                          # PCB 의 상태 칸만 모형화
    history, rejected, dispatches = {}, [], 0
    for step, (pid, event) in enumerate(events, 1):
        current = state.setdefault(pid, "NEW")
        history.setdefault(pid, ["NEW"])
        nxt = TRANSITIONS.get((current, event))
        busy = any(s == "RUNNING" for s in state.values())
        if nxt is None or (nxt == "RUNNING" and busy):
            rejected.append(step)
            verdict = "거부"
        else:
            state[pid] = nxt
            history[pid].append(nxt)
            dispatches += event == "dispatch"
            verdict = f"{current} → {nxt}"
        snapshot = " ".join(f"{p}={s}" for p, s in sorted(state.items()))
        print(f"{step:2} {pid} {event:9} {verdict:22} | {snapshot}")
        assert sum(s == "RUNNING" for s in state.values()) <= 1
    return state, history, rejected, dispatches


state, history, rejected, dispatches = simulate(EVENTS)
print("A 의 이력:", " → ".join(history["A"]))
print("거부된 사건 번호:", rejected, "| dispatch 횟수:", dispatches)
assert set(state.values()) == {"TERMINATED"}
assert history["A"] == ["NEW", "READY", "RUNNING", "BLOCKED", "READY", "RUNNING", "TERMINATED"]
assert rejected == [4, 7] and dispatches == 4
print("PASS 사건 13개 중 2개 거부, dispatch 4회, 두 프로세스 모두 TERMINATED")
