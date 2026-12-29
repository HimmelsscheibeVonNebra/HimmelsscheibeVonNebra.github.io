# 12주차: 디지털 도어락 — 상태(잠김, 입력 중, 열림, 차단)와 원샷 타이머 세 개(리셋 패턴)
PIN = "1234"
T_INPUT, T_OPEN, T_BLOCK, MAX_FAIL = 5, 10, 30, 3      # 무입력 5초, 자동 잠금 10초, 차단 30초, 연속 실패 3번


def keys(start, digits):
    return [(start + i, "key", d) for i, d in enumerate(digits)]


SCENARIO = (keys(0, "1234") + [(4, "ok", None)]                       # 정상 인증 → 열림 → 10초 뒤 자동 잠금
            + keys(20, "12")                                          # 입력하다 멈춤 → 5초 뒤 지워짐
            + [(30, "key", "9"), (31, "ok", None), (32, "key", "9"), (33, "ok", None),
               (34, "key", "9"), (35, "ok", None)]                    # 세 번 연속 실패 → 차단
            + keys(40, "1234") + [(44, "ok", None)]                   # 차단 중 입력은 무시
            + [(66, "door", False)] + keys(67, "1234") + [(71, "ok", None)]   # 문이 열려 있으면 잠금쇠 유지
            + [(72, "door", True)] + keys(73, "1234") + [(77, "ok", None), (95, "end", None)])


def run(events):
    state, entered, fails, deadline, door_closed, log = "잠김", "", 0, None, True, []

    def go(when, new, why):
        nonlocal state
        state = new
        log.append((when, new, why))

    for now, kind, arg in events:
        if deadline is not None and deadline <= now:           # 원샷 타이머 만료(콜백)
            entered, fails = "", (0 if state == "차단" else fails)
            go(deadline, "잠김", {"입력 중": "무입력 5초", "열림": "자동 잠금", "차단": "차단 해제"}[state])
            deadline = None
        if kind == "door":
            door_closed = arg
        elif kind == "key" and state in ("잠김", "입력 중"):
            entered += arg
            deadline = now + T_INPUT                           # 키마다 타이머 리셋
            if state == "잠김":
                go(now, "입력 중", "첫 키")
        elif kind == "ok" and state == "입력 중":
            good, entered, deadline = entered == PIN, "", None
            fails = 0 if good else fails + 1
            if good and door_closed:                           # '인증 성공' AND '문 닫힘'
                deadline = now + T_OPEN
                go(now, "열림", "인증 성공")
            elif good:
                go(now, "잠김", "인증 성공, 문이 열려 있어 잠금쇠 유지")
            elif fails >= MAX_FAIL:
                deadline = now + T_BLOCK
                go(now, "차단", f"실패 {fails}번")
            else:
                go(now, "잠김", f"실패 {fails}번")
    return log


log = run(SCENARIO)
print(" 시각  상태     이유")
for when, state, why in log:
    print(f"{when:>4}s  {state:<6} {why}")

timeline = [(when, state) for when, state, _ in log]
assert timeline[:3] == [(0, "입력 중"), (4, "열림"), (14, "잠김")]
assert (26, "잠김") in timeline and (35, "차단") in timeline and (65, "잠김") in timeline
assert not any(35 < when < 65 for when, _ in timeline)        # 차단 30초 동안 아무 전이도 없다
assert (71, "잠김") in timeline and timeline[-2:] == [(77, "열림"), (87, "잠김")]
print(f"PASS 전이 {len(log)}건: 자동 잠금 14s, 무입력 초기화 26s, 차단 35~65s, 문이 닫힌 뒤에만 열림")
