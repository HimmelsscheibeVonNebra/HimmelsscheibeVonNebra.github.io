# 3주차: 태스크 상태 전이표와 기아(starvation)
# (현재 상태, 사건) → 다음 상태.  표에 없는 조합은 일어날 수 없는 전이다.
TRANSITIONS = {
    ("없음", "xTaskCreate"): "준비", ("준비", "스케줄러가 선택"): "실행", ("실행", "선점당함"): "준비",
    ("실행", "vTaskDelay"): "블록", ("실행", "큐 대기"): "블록", ("블록", "시간 만료"): "준비",
    ("블록", "사건 도착"): "준비", ("실행", "vTaskSuspend"): "일시 중지", ("준비", "vTaskSuspend"): "일시 중지",
    ("블록", "vTaskSuspend"): "일시 중지", ("일시 중지", "vTaskResume"): "준비", ("실행", "vTaskDelete"): "없음",
}
EVENTS = ["xTaskCreate", "스케줄러가 선택", "vTaskDelay", "시간 만료", "스케줄러가 선택", "선점당함",
          "vTaskSuspend", "vTaskResume", "스케줄러가 선택", "vTaskDelete"]
TICKS = 12


def follow(events):
    state, path = "없음", ["없음"]
    for event in events:
        state = TRANSITIONS[(state, event)]        # 표에 없으면 KeyError
        path.append(state)
    return path


def run(high_blocks):
    """우선순위 2 태스크 H, 우선순위 1 태스크 L(2틱 일하고 스스로 삭제), 우선순위 0 idle 을 틱 단위로 돌린다."""
    h_wake, l_left, trace, reclaimed_at = 0, 2, "", None
    for tick in range(TICKS):
        if tick >= h_wake:                         # H 가 준비 상태
            trace += "H"
            if high_blocks:
                h_wake = tick + 4                  # 1틱 일하고 3틱 블록
        elif l_left:
            trace += "L"
            l_left -= 1                            # 0 이 되면 vTaskDelete(NULL)
        else:
            trace += "i"
            if reclaimed_at is None:
                reclaimed_at = tick                # idle 태스크가 삭제된 태스크의 메모리를 회수
    return trace, reclaimed_at


path = follow(EVENTS)
print("사건 → 상태")
for event, state in zip(EVENTS, path[1:]):
    print(f"  {event:<14} → {state}")
illegal = [("블록", "스케줄러가 선택"), ("일시 중지", "시간 만료"), ("준비", "vTaskDelay")]
for pair in illegal:
    print(f"  불가능한 전이: {pair[0]} --{pair[1]}--> ?", pair not in TRANSITIONS)

good, good_reclaim = run(high_blocks=True)
bad, bad_reclaim = run(high_blocks=False)
print("틱        ", "".join(str(t % 10) for t in range(TICKS)))
print("H 가 블록 ", good, " idle 이 회수한 틱:", good_reclaim)
print("H 가 독점 ", bad, " idle 이 회수한 틱:", bad_reclaim)

assert path[-1] == "없음" and path.count("실행") == 3
assert all(pair not in TRANSITIONS for pair in illegal)
assert good == "HLLiHiiiHiii" and good_reclaim == 3
assert bad == "H" * TICKS and bad_reclaim is None
print("PASS 전이 10단계 추적, H 가 블록하지 않으면 L 과 idle 은 12틱 동안 0틱 실행")
