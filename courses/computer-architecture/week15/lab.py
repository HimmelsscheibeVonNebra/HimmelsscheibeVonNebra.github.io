# 15주차 · 폴링과 인터럽트의 지연·비용, DMA 손익분기, 인터럽트 과부하
READY, PERIODS = 12, (5, 2)              # 장치가 준비되는 시각(ms), 비교할 폴링 주기(ms)
CHECK_US, POLL_US, HANDLER_US = 1, 100, 5   # 검사 비용, 폴링 주기, 인터럽트 한 번의 처리 비용(µs)
RATES = (200, 2000, 10000, 200000)       # 초당 사건 수
WORD_CYCLES, DMA_CYCLES = 20, 2000       # CPU 가 워드 하나를 옮기는 비용, DMA 설정과 완료 처리 비용
BURST_RATE, EVENT_US = 300000, 1         # 과부하 실험의 초당 사건 수, 폴링이 사건 하나를 처리하는 시간(µs)


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def detected(ready, period):
    return ((ready + period - 1) // period) * period


def poll(ready, period, show=False):     # 검산: 시각 0 부터 실제로 하나씩 검사해 본다
    now, checks = 0, 1
    while now < ready:
        if show:
            print(f"  {now:3d}ms 검사: 아직")
        now, checks = now + period, checks + 1
    if show:
        print(f"  {now:3d}ms 검사: 준비됨 → 지연 {now - ready}ms, 검사 {checks}회")
    return now, checks


def by_interrupt(arrivals, end):         # 사건마다 HANDLER_US. 1µs 씩 진행하며 끝낸 사건 수와 바쁜 시간을 센다
    waiting = done = busy = left = 0
    for now in range(end):
        waiting += arrivals.count(now)
        if left == 0 and waiting:
            waiting, left = waiting - 1, HANDLER_US
        if left:
            left, busy = left - 1, busy + 1
            done += left == 0
    return done, busy


def by_polling(arrivals, end):           # POLL_US 마다 한 번 검사하고 모인 사건을 몰아서 처리한다
    done = busy = 0
    for now in range(POLL_US, end + 1, POLL_US):
        batch = sum(now - POLL_US <= t < now for t in arrivals)
        done, busy = done + batch, busy + CHECK_US + batch * EVENT_US
    return done, busy


for period in PERIODS:
    print(f"주기 {period}ms, 준비 {READY}ms")
    assert poll(READY, period, show=True)[0] == detected(READY, period)
check(detected(12, 5), 15)
check(detected(12, 2), 12)
period = PERIODS[0]
delays = [detected(t, period) - t for t in range(10 * period, 11 * period)]
print(f"주기 {period}ms 에서 준비 시각에 따른 지연 {delays}, 평균 {sum(delays) / period:.1f}ms")
assert sum(delays) / period == (period - 1) / 2
print("초당 사건   인터럽트 CPU%   폴링 CPU%   싼 쪽")
polling = 100 * CHECK_US / POLL_US
for rate in RATES:
    interrupt = rate * HANDLER_US / 10**4                 # 1초 = 10**6 µs 를 % 로
    winner = "같음" if interrupt == polling else "인터럽트" if interrupt < polling else "폴링"
    print(f"{rate:8d} {interrupt:12.1f} {polling:13.1f}   {winner}")
print("전송량(B)   CPU 복사(사이클)   DMA(사이클)")
even = 4 * DMA_CYCLES // WORD_CYCLES
for size in (64, even, 4096, 65536):
    print(f"{size:8d} {size // 4 * WORD_CYCLES:14d} {DMA_CYCLES:14d}")
assert next(w for w in range(10**6) if w * WORD_CYCLES >= DMA_CYCLES) * 4 == even, "손익분기가 워드 단위로 떨어지지 않는다"
END = 1000                                                # 1000µs 동안 고르게 도착하는 사건
arrivals = [i * 10**6 // BURST_RATE for i in range(BURST_RATE * END // 10**6)]
(done_i, busy_i), (done_p, busy_p) = by_interrupt(arrivals, END), by_polling(arrivals, END)
print(f"초당 {BURST_RATE}번, {END}µs 동안 도착 {len(arrivals)}개")
print(f"  인터럽트: 처리 {done_i}개, CPU {busy_i / END:.0%}, 밀린 사건 {len(arrivals) - done_i}개")
print(f"  폴링    : 처리 {done_p}개, CPU {busy_p / END:.0%}, 밀린 사건 {len(arrivals) - done_p}개")
assert done_i <= END // HANDLER_US and busy_p == END // POLL_US * CHECK_US + len(arrivals) * EVENT_US
assert done_p == len(arrivals) and busy_p <= END, "폴링도 제시간에 끝낼 수 없는 양이다"
print(f"PASS {READY}ms 의 사건을 {PERIODS[0]}ms 주기는 {detected(READY, PERIODS[0])}ms 에, {PERIODS[1]}ms 주기는 {detected(READY, PERIODS[1])}ms 에 발견한다")
