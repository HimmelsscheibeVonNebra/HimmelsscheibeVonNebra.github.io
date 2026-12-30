# 15주차 · 처리량 상한, 혼잡 창의 톱니, 두 흐름의 공정성
CAPACITY, RTT = 120000, 0.1                    # 병목 용량(B/s), 왕복 시간(s)
SETTINGS = [(10000, 1), (10000, 2), (12000, 1), (24000, 1)]   # (창 B, 흐름 수)
SSTHRESH, LOSS_ROUND, ROUNDS = 8, 7, 12        # 임계값, 손실이 난 RTT, 추적할 RTT 수
FLOW_X, FLOW_Y, PIPE = 2, 16, 20               # 두 흐름의 처음 창과 합의 한계
SAWTOOTH = 80                                  # 손실이 날 때의 창 W (20 이상의 짝수)


def rate(window, rtt, capacity, flows): return min(window / rtt, capacity / flows)


def cwnd_trace(ssthresh, loss_round, rounds, timeout):
    window, history = 1, []
    for number in range(1, rounds + 1):
        history.append(window)
        if number == loss_round:               # 손실: 임계값은 절반, 창은 사건에 따라
            ssthresh = window / 2
            window = 1 if timeout else ssthresh
        elif window < ssthresh:                # 느린 시작
            window = min(2 * window, ssthresh)
        else:                                  # 혼잡 회피
            window += 1
    return history


def increase(window):
    return window + 1


def decrease(window):
    return window / 2


def share(x, y, losses):                       # 합이 PIPE 를 넘으면 둘 다 손실을 겪는다
    peaks = []
    while len(peaks) < losses:
        while x + y <= PIPE:
            x, y = increase(x), increase(y)
        peaks.append((x, y))
        x, y = decrease(x), decrease(y)
    return peaks


print(f"[1] 처리량 상한: 용량 {CAPACITY}B/s, RTT {RTT}s")
for window, flows in SETTINGS:
    limit, fair = window / RTT, CAPACITY / flows
    r = rate(window, RTT, CAPACITY, flows)
    print(f"  창 {window:5d}B, 흐름 {flows}개: 창 상한 {limit:6.0f}, 균등 몫 {fair:6.0f} → {r:6.0f}B/s"
          f" ({'창이' if limit < fair else '링크가'} 제한)")

print(f"[2] 혼잡 창(세그먼트): 임계값 {SSTHRESH}, {LOSS_ROUND}번째 RTT 에 손실")
duplicate = cwnd_trace(SSTHRESH, LOSS_ROUND, ROUNDS, timeout=False)
expired = cwnd_trace(SSTHRESH, LOSS_ROUND, ROUNDS, timeout=True)
print("  RTT      " + "".join(f"{n:5d}" for n in range(1, ROUNDS + 1)))
print("  중복 ACK " + "".join(f"{w:5g}" for w in duplicate))
print("  타임아웃 " + "".join(f"{w:5g}" for w in expired))

print(f"[3] 두 흐름의 손실 직전 창: 처음 ({FLOW_X}, {FLOW_Y}), 합의 한계 {PIPE}, 넘으면 손실")
peaks = share(FLOW_X, FLOW_Y, 6)
for n, (x, y) in enumerate(peaks, 1):
    print(f"  손실 {n}: ({x:.3f}, {y:.3f}) 차이 {y - x:.4f}")

sent = sum(range(SAWTOOTH // 2, SAWTOOTH))     # W/2 에서 시작해 W 직전까지 한 주기
theory = 3 * SAWTOOTH ** 2 / 8
print(f"[4] 톱니 한 주기: W={SAWTOOTH}, 센 값 {sent}개, 근사 3W²/8 = {theory:.0f}개")
assert abs(rate(10000, .1, 120000, 1) - 100000) < 1e-6
assert abs(rate(10000, .1, 120000, 2) - 60000) < 1e-6
assert duplicate[:LOSS_ROUND] == expired[:LOSS_ROUND]
for n, (x, y) in enumerate(peaks):             # 닫힌 식: 손실마다 차이가 절반
    assert abs((y - x) - (FLOW_Y - FLOW_X) / 2 ** n) < 1e-9, "차이가 절반으로 줄지 않는다"
assert abs(sent - theory) / theory < 0.05
print(f"PASS 창의 차이 {FLOW_Y - FLOW_X} → {peaks[-1][1] - peaks[-1][0]:.4f}, 톱니 근사 오차 {abs(sent - theory) / theory:.1%}")
