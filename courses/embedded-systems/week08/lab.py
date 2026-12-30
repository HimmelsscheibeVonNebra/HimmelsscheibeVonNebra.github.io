# 8주차: 중간 정리 — 1 ms 타이머 인터럽트가 버튼을 디바운스하고, 누를 때마다 PWM 밝기를 한 단계 올린다
F_CLK = 8_000_000          # 타이머 클록 (Hz)
TICK_HZ = 1000             # 타이머 인터럽트 주파수
N_STABLE = 3               # 디바운스: 연속 3번
RAW = "0001011111110010000011011111111000100000"     # 1 ms 마다 읽은 버튼 핀
DUTY_STEPS = [0, 25, 50, 75]                         # 밝기 단계 (%)
PWM_ARR = 999
STEP_POS, STEP_WIDTH = 4, 2                          # CTRL 레지스터의 비트 [5:4] 에 단계 번호를 둔다
CTRL_INIT = 0x81                                     # 다른 비트(7 과 0)는 건드리면 안 된다


def tick_timer():
    counts = F_CLK // TICK_HZ                        # 4주차와 6주차: (PSC + 1) * (ARR + 1) = 8000
    psc = 7                                          # 8 분주 → 1 MHz
    return psc, counts // (psc + 1) - 1


def write_field(reg, pos, width, value):
    mask = ((1 << width) - 1) << pos
    return (reg & ~mask) | ((value << pos) & mask)


def run(raw):
    state, count, step, ctrl, ccr, log = "0", 0, 0, CTRL_INIT, 0, []
    for t, sample in enumerate(raw):                 # 반복 한 번이 타이머 ISR 한 번이다
        if sample != state:
            count += 1
            if count >= N_STABLE:
                state, count = sample, 0
                if state == "1":                     # 눌림이 확정된 순간에만 단계를 올린다
                    step = (step + 1) % len(DUTY_STEPS)
                    ctrl = write_field(ctrl, STEP_POS, STEP_WIDTH, step)
                    ccr = DUTY_STEPS[step] * (PWM_ARR + 1) // 100
                    log.append((t, step, ctrl, ccr))
        else:
            count = 0
    return log, ctrl, ccr


psc, arr = tick_timer()
print(f"타이머 설정: PSC = {psc}, ARR = {arr}  →  {F_CLK / ((psc + 1) * (arr + 1)):.0f} Hz 인터럽트")
rising = sum(1 for a, b in zip(RAW, RAW[1:]) if (a, b) == ("0", "1"))
print("시각(ms) ", "".join(str(t % 10) for t in range(len(RAW))))
print("버튼 핀  ", RAW, f" 상승 에지 {rising}개")
log, ctrl, ccr = run(RAW)
print("확정 시각  단계  CTRL    CCR   듀티")
for t, step, c, r in log:
    print(f"{t:>6} ms {step:>5}  0x{c:02X} {r:>6} {DUTY_STEPS[step]:>5} %")
print(f"마지막 CTRL = 0x{ctrl:02X} = {ctrl:08b}  (비트 7 과 0 은 그대로)")

assert (psc, arr) == (7, 999) and rising == 6
assert [(t, s) for t, s, _, _ in log] == [(7, 1), (25, 2)]
assert (ctrl, ccr) == (0xA1, 500) and ctrl & 0x81 == 0x81
print("PASS 상승 에지 6개가 눌림 2번으로 확정되어 단계 2, CTRL = 0xA1, CCR = 500 (듀티 50 %)")
