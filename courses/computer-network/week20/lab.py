# 20주차 · 타임아웃과 총예산, 재시도의 부하, 재전송 타이머, 요청 키
from itertools import product
from math import prod

DELAYS, TIMEOUT, BUDGETS = [90, 20], 50, [60, 80]     # 시도별 응답 시간, 타임아웃, 총예산(ms)
FAIL_RATES, TRIES, ARRIVAL, CAPACITY = [0.1, 0.5], 3, 900, 1000   # 시도별 실패율, 최대 시도, 초당 요청, 용량
SAMPLES = [100, 60, 60, 60, 200]                      # RTT 표본(ms)
BALANCE, AMOUNT, USE_KEY = 100, 30, True              # 잔액, 뺄 금액, 요청 키 사용 여부


def completed(delays, timeout, budget):
    for delay in delays:
        if delay <= min(timeout, budget):
            return True
        budget -= min(timeout, budget)
    return False


def timeline(delays, timeout, budget):                # 같은 규칙을 시각으로 추적한다
    now, log = 0, []
    for number, delay in enumerate(delays, 1):
        limit = min(now + timeout, budget)            # 이 시도를 기다릴 수 있는 마지막 시각
        if now >= budget or (log and log[-1][3]):
            break
        done = now + delay <= limit
        log.append((number, now, now + delay if done else limit, done))
        now = limit
    return log


def retry_stats(q, tries):                            # 성공·실패의 모든 경우를 확률로 더한다
    fail = attempts = 0
    for outcome in product((True, False), repeat=tries):
        chance = prod(1 - q if ok else q for ok in outcome)
        fail += chance * (True not in outcome)
        attempts += chance * (outcome.index(True) + 1 if True in outcome else tries)
    return fail, attempts


def timer(samples):                                   # SRTT + 4·RTTVAR (최솟값 규칙은 뺀다)
    srtt, var = samples[0], samples[0] / 2
    yield srtt, srtt, var, srtt + 4 * var
    for r in samples[1:]:                             # RTTVAR 를 먼저, 그다음 SRTT
        var = 0.75 * var + 0.25 * abs(srtt - r)
        srtt = 0.875 * srtt + 0.125 * r
        yield r, srtt, var, srtt + 4 * var


def withdraw(account, amount, key):                   # 잔액 변경과 키 저장이 함께 일어난다고 둔다
    if not USE_KEY or key not in account["처리함"]:
        account["잔액"] -= amount
        account["처리함"][key] = account["잔액"]
    return account["처리함"][key]


print(f"[1] 응답 시간 {DELAYS}ms, 타임아웃 {TIMEOUT}ms")
for budget in BUDGETS:
    for number, start, end, done in timeline(DELAYS, TIMEOUT, budget):
        print(f"  예산 {budget}: 시도 {number} {start}~{end}ms {'완료' if done else '중단'} (남은 예산 {budget - end}ms)")
    assert completed(DELAYS, TIMEOUT, budget) == done
print(f"[2] 최대 {TRIES}번 시도, 초당 {ARRIVAL}건, 용량 {CAPACITY}건")
for q in FAIL_RATES:
    fail, attempts = retry_stats(q, TRIES)
    over = "용량 초과" if ARRIVAL * attempts > CAPACITY else "용량 안"
    print(f"  실패율 {q}: 최종 실패 {fail:.4f}, 평균 시도 {attempts:.3f}, 부하 {ARRIVAL * attempts:.0f}건/초 ({over})")
    assert abs(fail - q ** TRIES) < 1e-12 and abs(attempts - sum(q ** i for i in range(TRIES))) < 1e-12
print("[3] 재전송 타이머")
timers = list(timer(SAMPLES))
for r, srtt, var, rto in timers:
    print(f"  표본 {r:3d} → SRTT {srtt:7.3f}, RTTVAR {var:6.3f}, 타이머 {rto:7.3f}ms")

print(f"[4] 응답을 잃어 같은 출금을 두 번 보냄, 요청 키 {'사용' if USE_KEY else '없음'}")
account = {"잔액": BALANCE, "처리함": {}}
for number in (1, 2):
    print(f"  요청 {number}: 응답 {withdraw(account, AMOUNT, 'req-1')}, 잔액 {account['잔액']}")

assert not completed([90, 20], 50, 60) and completed([90, 20], 50, 80)
assert [rto for *_, rto in timer([100, 60])] == [300, 285]
assert account["잔액"] == BALANCE - AMOUNT, "한 번의 출금이 두 번 처리되었다"
print(f"PASS 예산 60 실패·80 완료, 타이머 {timers[0][3]:.0f} → {timers[1][3]:.0f}ms, 잔액 {account['잔액']}")
