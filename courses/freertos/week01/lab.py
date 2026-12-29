# 1주차: 슈퍼루프에서 버튼 응답 시간과 LED 주기 오차를 계산한다.
JOBS = [("LED 갱신", 1), ("버튼 검사", 1), ("가짜 연산", 80)]   # (작업, 실행 시간 ms) — 루프 한 바퀴의 순서
EXTRA = ("통신 처리", 200)                                      # 나중에 추가되는 기능
LED_PERIOD = 500                                                # LED 를 뒤집고 싶은 주기 ms
POLL_PERIOD, POLL_COST = 20, 1                                  # RTOS 버튼 태스크의 폴링 주기와 실행 시간 ms


def button_response(jobs):
    """버튼을 누른 시각(루프 안의 ms)마다, 검사가 끝날 때까지 걸리는 시간을 돌려준다."""
    period = sum(cost for _, cost in jobs)
    names = [name for name, _ in jobs]
    start = sum(cost for _, cost in jobs[:names.index("버튼 검사")])   # 검사가 시작되는 시각
    cost = dict(jobs)["버튼 검사"]
    times = []
    for press in range(period):
        next_check = start if press <= start else start + period      # 누른 뒤 처음 오는 검사
        times.append(next_check + cost - press)
    return period, times


def led_lateness(jobs, toggles=5):
    """타임스탬프 비교 방식: 루프가 LED 작업에 올 때만 시각을 확인하므로 늦게 뒤집힌다."""
    period = sum(cost for _, cost in jobs)
    late, due, now = [], LED_PERIOD, 0
    while len(late) < toggles:
        if now >= due:
            late.append(now - due)
            due += LED_PERIOD
        now += period
    return late


print("구성              루프 주기  최선  평균    최악   (버튼 응답 ms)")
results = {}
for label, jobs in (("기본 3작업", JOBS), ("통신 처리 추가", JOBS + [EXTRA])):
    period, times = button_response(jobs)
    results[label] = (period, min(times), max(times))
    print(f"{label:<14} {period:>8} {min(times):>6} {sum(times) / len(times):>6.1f} {max(times):>6}")

late_a, late_b = led_lateness(JOBS), led_lateness(JOBS + [EXTRA])
print("LED 가 늦게 뒤집힌 시간(ms), 기본 3작업    :", late_a)
print("LED 가 늦게 뒤집힌 시간(ms), 통신 처리 추가:", late_b)

rtos_worst = POLL_PERIOD + POLL_COST      # 최고 우선순위 버튼 태스크: 다른 작업 길이와 무관
print(f"RTOS 버튼 태스크(주기 {POLL_PERIOD} ms) 최악 응답: {rtos_worst} ms — 가짜 연산이 길어져도 같다")

assert results["기본 3작업"] == (82, 1, 82)
assert results["통신 처리 추가"] == (282, 1, 282)
assert late_a == [74, 66, 58, 50, 42] and max(late_b) < 282
assert rtos_worst == 21
print("PASS 슈퍼루프의 최악 응답은 루프 한 바퀴(82 → 282 ms), 버튼 태스크는 21 ms")
