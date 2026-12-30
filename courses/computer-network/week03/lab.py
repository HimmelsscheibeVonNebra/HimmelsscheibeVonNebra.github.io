# 3주차 · 심볼과 비트, 직렬화와 전파 지연, 레벨 수와 잡음
import random
from math import erfc, isclose, sqrt

LEVELS = 4                      # 신호 레벨 수 (2의 거듭제곱)
SYMBOL_RATE = 1000              # 초당 심볼 수
BITS = 800                      # 보낼 비트 수
DISTANCE, SPEED = 200_000, 200_000_000   # 거리(m), 전파 속도(m/s)
MESSAGE = "110100101100"        # 심볼로 바꿔 볼 비트열
SIGMA = 0.2                     # 잡음의 표준편차 (V), 신호 범위는 -1V ~ +1V
SEED, TRIALS = 1, 2000


def bit_rate(levels, symbols_per_second):
    return (levels.bit_length() - 1) * symbols_per_second


def voltage(symbol, levels):    # 0 ~ levels-1 을 -1V ~ +1V 에 같은 간격으로 놓는다
    return -1 + 2 * symbol / (levels - 1)


def decide(volt, levels):       # 수신기는 가장 가까운 레벨을 고른다
    return min(range(levels), key=lambda s: abs(volt - voltage(s, levels)))


rng = random.Random(SEED)
k = LEVELS.bit_length() - 1
print(f"비트열 {MESSAGE} 를 {LEVELS}레벨로 보낸다 (심볼당 {k}비트)")
received = ""
for i in range(0, len(MESSAGE), k):
    symbol = int(MESSAGE[i:i + k], 2)
    sent = voltage(symbol, LEVELS)
    noisy = sent + rng.gauss(0, SIGMA)
    got = decide(noisy, LEVELS)
    received += f"{got:0{k}b}"
    mark = "" if got == symbol else "  ← 심볼 오류"
    print(f"  {MESSAGE[i:i + k]} → {sent:+.3f}V, 잡음 뒤 {noisy:+.3f}V → {got:0{k}b}{mark}")
wrong = sum(a != b for a, b in zip(MESSAGE, received))
print(f"  틀린 비트 {wrong}개")

rate = bit_rate(LEVELS, SYMBOL_RATE)
serial, propagation = BITS / rate, DISTANCE / SPEED
print(f"전송률 {rate} bit/s, 직렬화 {serial * 1000:.3f} ms + 전파 {propagation * 1000:.3f} ms"
      f" = {(serial + propagation) * 1000:.3f} ms")

print("레벨  비트/심볼   전송률  직렬화(ms)  간격(V)  심볼 오류(식)  심볼 오류(모의)")
for m in (2, 4, 8, 16):
    gap = 2 / (m - 1)
    formula = (m - 1) / m * erfc(gap / 2 / (SIGMA * sqrt(2)))
    errors = 0
    for _ in range(TRIALS):
        s = rng.randrange(m)
        errors += decide(voltage(s, m) + rng.gauss(0, SIGMA), m) != s
    r = bit_rate(m, SYMBOL_RATE)
    assert 2 ** (r // SYMBOL_RATE) == m                    # 비트 수를 거꾸로 확인
    assert abs(errors / TRIALS - formula) < 0.05           # 식과 모의 실험이 가깝다
    print(f"{m:4d} {r // SYMBOL_RATE:8d} {r:10d} {BITS / r * 1000:10.1f} {gap:9.3f} {formula:12.1%} {errors / TRIALS:14.1%}")

assert bit_rate(4, 1000) == 2000
assert bit_rate(8, 1000) == 3000
assert isclose(800 / bit_rate(4, 1000) + 200_000 / 200_000_000, .401)
print("PASS 4레벨·8레벨 전송률과 직렬화·전파 지연, 레벨 수에 따른 오류를 확인했다")
