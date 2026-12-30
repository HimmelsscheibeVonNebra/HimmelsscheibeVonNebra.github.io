# 21주차 · 단계별 기록에서 첫 실패 찾기, 두 지점의 기록과 시계 차이, 두 요인 실험
from itertools import accumulate

STAGES = ('dns', 'tcp', 'http')
BUDGET = 100                                    # 요청 하나의 총예산(ms)
REQUESTS = {                                    # 단계마다 걸리는 시간(ms)
    "req-1": (10, 10, 30),
    "req-2": (70, 20, 30),
    "req-3": (10, 150, 30),
    "req-4": (120, 10, 30),
}
INCOMPLETE = {'dns': 'ok', 'http': 'ok'}      # TCP 기록이 빠진 요청
SERVER_LOGS = {"req-5": (False, False), "req-6": (True, False), "req-7": (True, True)}   # (수신, 송신) 기록
T1, T2, T3, T4 = 1000, 1530, 1550, 1080         # 보냄, 서버 수신, 서버 송신, 받음(ms)
WINDOW, RTT, CAPACITY = 10000, 0.1, 100000      # 15주차 모형의 창(B), 왕복(s), 용량(B/s)


def diagnose(log): return next((stage for stage in ('dns', 'tcp', 'http') if log.get(stage) != 'ok'), 'complete')


def run(durations, budget):                     # 예산이 끝난 단계에서 멈추고 그 뒤는 기록이 없다
    log, now = {}, 0
    for stage, took in zip(STAGES, durations):
        now += took
        log[stage] = 'ok' if now <= budget else 'timeout'
        if now > budget:
            break
    return log


def locate(received, sent):                     # TCP 는 성공했고 HTTP 응답이 없을 때
    if not received:
        return "요청이 가는 길"
    return "응답이 돌아오는 길" if sent else "서버 처리"


def clock(t1, t2, t3, t4):                      # 왕복 전달 시간, 시계 차이의 추정값
    return (t4 - t1) - (t3 - t2), ((t2 - t1) + (t3 - t4)) / 2


print(f"[1] 총예산 {BUDGET}ms 에서 단계별 기록")
for name, durations in REQUESTS.items():
    log = run(durations, BUDGET)
    first = diagnose(log)
    done = [stage for stage in STAGES if log.get(stage) == 'ok']
    print(f"  {name} {durations}: {log}")
    print(f"        마지막 성공 {done[-1] if done else '없음'}, 첫 실패 {first}")
    late = [s for s, total in zip(STAGES, accumulate(durations)) if total > BUDGET]
    assert first == (late[0] if late else 'complete')       # 누적 시간으로 따로 구한 답
print(f"  기록 누락 {INCOMPLETE}: 판정 {diagnose(INCOMPLETE)}")

print("[2] 클라이언트 기록은 모두 dns·tcp 성공, http 없음")
for name, (received, sent) in SERVER_LOGS.items():
    print(f"  {name}: 서버 수신 {'있음' if received else '없음'}, 송신 {'있음' if sent else '없음'}"
          f" → 의심할 곳: {locate(received, sent)}")

trip, offset = clock(T1, T2, T3, T4)
print(f"[3] 왕복 전달 {trip}ms, 서버 처리 {T3 - T2}ms, 시계 차이 추정 {offset:.0f}ms (오차 {trip / 2:.0f}ms 이하)")
for go in range(0, trip + 1, max(1, trip // 6)):            # 가는 지연을 모르므로 가능한 값을 모두 본다
    theta = T2 - T1 - go
    print(f"  가는 지연 {go:3d}, 오는 지연 {trip - go:3d} → 실제 시계 차이 {theta}, 추정 오차 {offset - theta:+.0f}")

print("[4] 두 요인의 네 조합: 처리량 = min(창/RTT, 용량)")
grid = {(a, b): min(WINDOW * a / RTT, CAPACITY * b) for a in (1, 2) for b in (1, 2)}
for (a, b), value in grid.items():
    print(f"  창 {a}배, 용량 {b}배: {value:.0f}B/s")

assert diagnose({'dns': 'ok', 'tcp': 'ok'}) == 'http'
assert diagnose({'dns': 'ok'}) == 'tcp' and diagnose({'dns': 'ok', 'http': 'ok'}) == 'tcp'
assert trip == (T4 - T1) - (T3 - T2) >= 0
for go in range(trip + 1):                      # 시계 차이를 정해 네 시각을 다시 만들어 본다
    theta = T2 - T1 - go
    assert T3 - theta + (trip - go) == T4 and abs(offset - theta) <= trip / 2
assert grid[2, 1] == grid[1, 1] == grid[1, 2] and grid[2, 2] == 2 * grid[1, 1], "한 요인만 바꿔도 달라진다"
print(f"PASS 요청 {len(REQUESTS)}개의 첫 실패, 왕복 {trip}ms, 시계 차이 {offset:.0f}±{trip / 2:.0f}ms")
