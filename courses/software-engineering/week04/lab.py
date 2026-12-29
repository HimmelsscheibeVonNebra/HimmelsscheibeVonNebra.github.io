# 4주차 실습: 예약의 상태 기계 명세를 검사한다 (도달 불가, 막다른 상태, 비결정, 미정의 사건)
EVENTS = ["승인", "거절", "입실", "퇴실", "취소", "시간초과"]
FINAL = {"완료", "취소됨", "노쇼"}
START = "요청"

DRAFT_STATES = ["요청", "확정", "사용중", "완료", "취소됨", "노쇼", "보류"]
DRAFT = [  # (현재 상태, 사건, 다음 상태) - 팀의 초안
    ("요청", "승인", "확정"), ("요청", "거절", "취소됨"), ("요청", "취소", "취소됨"),
    ("확정", "입실", "사용중"), ("확정", "취소", "취소됨"),
    ("확정", "시간초과", "노쇼"), ("확정", "시간초과", "취소됨"),
    ("보류", "승인", "확정"),
]
FIXED_STATES = [s for s in DRAFT_STATES if s != "보류"]
FIXED = [t for t in DRAFT if t not in (("확정", "시간초과", "취소됨"), ("보류", "승인", "확정"))]
FIXED += [("사용중", "퇴실", "완료"), ("사용중", "시간초과", "완료")]


def check(states, transitions):
    table = {}
    for src, event, dst in transitions:
        table.setdefault((src, event), set()).add(dst)
    reached, frontier = {START}, [START]
    while frontier:                                   # 시작 상태에서 너비 우선으로 퍼진다
        s = frontier.pop(0)
        for (src, _), targets in table.items():
            for dst in sorted(targets):
                if src == s and dst not in reached:
                    reached.add(dst)
                    frontier.append(dst)
    unreachable = [s for s in states if s not in reached]
    dead = [s for s in states if s in reached and s not in FINAL and not any(k[0] == s for k in table)]
    conflicts = sorted(k for k, v in table.items() if len(v) > 1)
    live = [s for s in states if s in reached and s not in FINAL]
    undefined = [(s, e) for s in live for e in EVENTS if (s, e) not in table]
    return unreachable, dead, conflicts, undefined, table


def run(table, events):
    state = START
    for e in events:
        state = next(iter(table.get((state, e), {state})))   # 미정의 사건은 무시한다고 가정
    return state


for name, states, transitions in (("초안", DRAFT_STATES, DRAFT), ("수정안", FIXED_STATES, FIXED)):
    unreachable, dead, conflicts, undefined, table = check(states, transitions)
    print(f"[{name}] 상태 {len(states)}개, 전이 {len(transitions)}개")
    print("  도달 불가 상태:", unreachable)
    print("  막다른 상태(종료 아님):", dead)
    print("  비결정 (상태, 사건):", conflicts)
    print(f"  미정의 (상태, 사건) {len(undefined)}쌍, 예: {undefined[:3]}")
    if name == "초안":
        assert unreachable == ["완료", "보류"] and dead == ["사용중"]
        assert conflicts == [("확정", "시간초과")] and len(undefined) == 3 + 3 + 6
    else:
        assert not unreachable and not dead and not conflicts and len(undefined) == 3 + 3 + 4

scenario = ["승인", "퇴실", "입실", "시간초과"]
print("시나리오", scenario, "→", run(table, scenario))
assert run(table, scenario) == "완료" and run(table, ["승인", "시간초과"]) == "노쇼"
print("PASS 초안의 결함 4종(도달 불가 2, 막다른 1, 비결정 1)을 찾고 수정안은 통과")
