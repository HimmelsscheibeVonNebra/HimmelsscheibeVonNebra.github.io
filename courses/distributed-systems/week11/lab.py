# 11주차 · 2단계 커밋(2PC): 조정자가 고장 나는 시점에 따라 참여자가 어떻게 되는지 추적한다
PARTICIPANTS = ["주문", "결제", "재고"]

def two_phase_commit(votes, crash=None, show=False):
    """votes: 참여자별 찬반. crash: 조정자가 멈추는 시점 (None, "결정 전", "결정 기록 뒤", "일부 전송 뒤")."""
    state = {p: "INIT" for p in PARTICIPANTS}
    coordinator_log, trace = [], []
    def note(text):
        trace.append(text)
        if show:
            print("   ", text)
    # 1단계: 준비 요청과 투표
    received = {}
    for p in PARTICIPANTS:
        note(f"조정자 → {p}: PREPARE")
        if votes[p]:
            state[p] = "READY"                           # 찬성하면 락을 쥔 채 결정을 기다린다
            received[p] = "YES"
        else:
            state[p] = "ABORTED"                         # 반대한 참여자는 혼자 중단할 수 있다
            received[p] = "NO"
        note(f"{p} → 조정자: {received[p]}")
    if crash == "결정 전":
        note("조정자 고장 (결정을 기록하기 전)")
    else:
        # 2단계: 결정을 로그에 남긴 뒤 알린다
        decision = "COMMIT" if all(v == "YES" for v in received.values()) else "ABORT"
        coordinator_log.append(decision)
        note(f"조정자 로그: {decision}")
        if crash == "결정 기록 뒤":
            note("조정자 고장 (아무에게도 알리지 못함)")
        else:
            for k, p in enumerate(PARTICIPANTS):
                if crash == "일부 전송 뒤" and k == 1:
                    note("조정자 고장 (첫 참여자에게만 알림)")
                    break
                if state[p] == "READY":
                    state[p] = decision + "TED" if decision == "COMMIT" else "ABORTED"
                    note(f"조정자 → {p}: {decision}")
    # 조정자 없이 참여자끼리 묻기(협력적 종료): 결정을 아는 참여자가 하나라도 있으면 따라간다
    known = {s for s in state.values() if s in ("COMMITTED", "ABORTED")}
    if known and "READY" in state.values():
        outcome = known.pop()
        for p in PARTICIPANTS:
            if state[p] == "READY":
                state[p] = outcome
                note(f"{p}: 다른 참여자에게 물어 {outcome}")
    blocked = [p for p in PARTICIPANTS if state[p] == "READY"]
    return state, blocked, coordinator_log

ALL_YES = {p: True for p in PARTICIPANTS}
CASES = [("모두 찬성", ALL_YES, None), ("재고가 반대", {**ALL_YES, "재고": False}, None),
         ("결정 전 조정자 고장", ALL_YES, "결정 전"), ("결정 기록 뒤 고장", ALL_YES, "결정 기록 뒤"),
         ("일부 전송 뒤 고장", ALL_YES, "일부 전송 뒤"), ("반대 뒤 결정 전 고장", {**ALL_YES, "재고": False}, "결정 전")]
results = {}
print("경우                    참여자 상태                              막힌 참여자")
for name, votes, crash in CASES:
    state, blocked, log = two_phase_commit(votes, crash)
    results[name] = (state, blocked, log)
    assert not {"COMMITTED", "ABORTED"} <= set(state.values())      # 원자성: 커밋과 중단이 섞이지 않는다
    print(f"{name:<18} {' '.join(f'{p}={s}' for p, s in state.items()):<46} {len(blocked)}")

print("\n'결정 기록 뒤 고장' 을 한 줄씩:")
state, blocked, log = two_phase_commit(ALL_YES, "결정 기록 뒤", show=True)
print("    막힌 참여자:", blocked, "/ 조정자 로그:", log)
print("    조정자가 복구되어 로그를 읽으면:", {p: log[0] + "TED" for p in blocked})

assert results["모두 찬성"][1] == [] and set(results["모두 찬성"][0].values()) == {"COMMITTED"}
assert set(results["재고가 반대"][0].values()) == {"ABORTED"}
assert results["결정 전 조정자 고장"][1] == PARTICIPANTS and results["결정 기록 뒤 고장"][1] == PARTICIPANTS
assert results["일부 전송 뒤 고장"][1] == [] and results["반대 뒤 결정 전 고장"][1] == []
print("PASS 모두 READY 인 채 조정자가 멈추면 세 참여자가 모두 막히고, 결정을 아는 참여자가 하나라도 있으면 풀린다")
