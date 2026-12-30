# 6주차: 타이머 분주기(PSC)와 자동 재적재 값(ARR) 계산, PWM 듀티와 비교 값(CCR)
F_CLK = 48_000_000         # 타이머에 들어오는 클록 (Hz)
COUNTER_BITS = 16          # 16비트 카운터: ARR 은 0 ~ 65535
TARGETS = [1000, 50, 1]    # 만들고 싶은 주파수 (Hz)
DUTY = 0.25                # PWM 듀티
SERVO_PULSE_MS = 1.5       # 50 Hz 서보의 중립 펄스 폭


def timer_setup(f_target):
    """주기 = (PSC + 1) * (ARR + 1) / F_CLK.  ARR 이 16비트에 들어가는 가장 작은 PSC 를 고른다."""
    counts = F_CLK / f_target                       # 한 주기에 필요한 클록 수
    div = -(-int(counts) // (1 << COUNTER_BITS))    # 올림 나눗셈
    div = max(div, 1)
    arr = round(counts / div) - 1
    actual = F_CLK / (div * (arr + 1))
    return div - 1, arr, actual


def waveform(arr, ccr, periods=2):
    """업카운터가 0 ~ ARR 을 세는 동안 CNT < CCR 이면 출력이 높다 (PWM 모드 1)."""
    return "".join("H" if cnt < ccr else "L" for _ in range(periods) for cnt in range(arr + 1))


print("목표(Hz)   PSC    ARR    실제(Hz)        오차(ppm)   분해능(단계)")
setup = {}
for f in TARGETS:
    psc, arr, actual = timer_setup(f)
    setup[f] = (psc, arr)
    ppm = (actual - f) / f * 1e6
    print(f"{f:>7} {psc:>6} {arr:>6}   {actual:>12.6f} {ppm:>10.2f} {arr + 1:>10}")

psc, arr = setup[1000]
ccr = round(DUTY * (arr + 1))
print(f"1 kHz PWM, 듀티 {DUTY:.0%}: CCR = {ccr}  (높은 구간 {ccr / F_CLK * (psc + 1) * 1e6:.1f} us)")
psc50, arr50 = setup[50]
tick_us = (psc50 + 1) / F_CLK * 1e6
ccr50 = round(SERVO_PULSE_MS * 1000 / tick_us)
print(f"50 Hz 서보: 카운터 한 칸 = {tick_us:.4f} us, 펄스 {SERVO_PULSE_MS} ms 는 CCR = {ccr50}")
small = waveform(arr=9, ccr=3)
print("ARR = 9, CCR = 3 인 PWM 두 주기:", small, f" 듀티 {small.count('H') / len(small):.0%}")
print("ARR = 9 에서 낼 수 있는 듀티는 10 % 간격뿐이다.  분해능 = ARR + 1 단계")

assert setup[1000] == (0, 47999) and setup[50] == (14, 63999) and setup[1] == (732, 65483)
assert ccr == 12000 and ccr50 == 4800 and abs(tick_us - 0.3125) < 1e-9
assert small == "HHHLLLLLLL" * 2
print("PASS 1 kHz 는 PSC 0 / ARR 47999 / CCR 12000, 50 Hz 는 PSC 14 / ARR 63999, 1 Hz 는 PSC 732 / ARR 65483")
