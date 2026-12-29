# 5주차: vTaskDelay(상대 지연)와 xTaskDelayUntil(절대 주기)의 드리프트, 시계 프로젝트의 오차
PERIOD = 10                  # 주기(틱).  틱 주파수 1 kHz 이면 10 ms
WORK = [0, 1, 0, 2]          # 주기마다 작업이 넘기는 틱 수(이 무늬가 반복된다)
CYCLES = 1000
RUN_TICKS = 600_000          # 10분 = 600,000틱
OVERRUN = [0, 0, 25, 0, 0, 0, 0]


def relative(limit=None, cycles=CYCLES):
    """for (;;) { 작업(); vTaskDelay(PERIOD); } — 작업이 끝난 시각부터 PERIOD 틱을 쉰다."""
    now, starts = 0, []
    while len(starts) <= cycles if limit is None else now < limit:
        starts.append(now)
        now += WORK[(len(starts) - 1) % len(WORK)] + PERIOD
    return starts


def absolute(work=WORK, limit=None, cycles=CYCLES):
    """for (;;) { 작업(); xTaskDelayUntil(&last, PERIOD); } — 이전 기상 시각 + PERIOD 에 깨어난다."""
    now, last, starts, delayed = 0, 0, [], []
    while len(starts) <= cycles if limit is None else now < limit:
        starts.append(now)
        now += work[(len(starts) - 1) % len(work)]
        last += PERIOD
        delayed.append(last > now)          # 반환값: 실제로 블록했으면 pdTRUE
        now = max(now, last)                # 이미 지났으면 블록하지 않고 바로 돌아온다
    return starts, delayed


rel, (ab, _) = relative(), absolute()
print("주기 번호        ", [0, 1, 2, 3, 4, 5, 1000])
print("vTaskDelay 시작  ", rel[:6] + [rel[1000]])
print("DelayUntil 시작  ", ab[:6] + [ab[1000]])
drift = rel[1000] - 1000 * PERIOD
print(f"1,000주기 뒤 누적 오차: vTaskDelay {drift}틱, xTaskDelayUntil {ab[1000] - 1000 * PERIOD}틱")

clock_rel = len(relative(limit=RUN_TICKS)) * PERIOD / 1000         # 시계가 가리키는 초
clock_abs = len(absolute(limit=RUN_TICKS)[0]) * PERIOD / 1000
print(f"10분 뒤 시계: 상대 지연 {clock_rel:.2f} s, 절대 주기 {clock_abs:.2f} s (실제 600.00 s)")

over_starts, over_delayed = absolute(work=OVERRUN, cycles=6)
print("한 번 25틱이 걸린 경우 시작 시각:", over_starts)
print("xTaskDelayUntil 반환(블록했는가) :", [int(d) for d in over_delayed])

start, now = 0xFFF0, 0x0010                 # 16비트 틱 카운트가 넘어간 뒤
elapsed = (now - start) & 0xFFFF            # 부호 없는 뺄셈은 넘침 뒤에도 옳다
print(f"틱 넘침: start=0x{start:04X}, now=0x{now:04X} → 경과 {elapsed}틱, 'now > start' 는 {now > start}")

assert rel[:6] == [0, 10, 21, 31, 43, 53] and ab[:6] == [0, 10, 20, 30, 40, 50]
assert drift == 750 and ab[1000] == 10_000
assert (clock_rel, clock_abs) == (558.14, 600.0)
assert over_starts == [0, 10, 20, 45, 45, 50, 60] and over_delayed[2:4] == [False, False]
assert elapsed == 32
print("PASS 상대 지연은 1,000주기에 750틱 밀리고 10분에 41.86초 늦는다, 절대 주기는 오차 0")
