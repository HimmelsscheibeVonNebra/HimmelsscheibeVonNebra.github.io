# 14주차: 저전력 모드와 배터리 예산 — 평균 전류와 수명을 계산한다 (전류 값은 가상의 교육용 MCU)
BATTERY_MAH = 220          # 배터리 용량
USABLE = 0.8               # 실제로 꺼내 쓸 수 있는 비율
# 주기마다 하는 일: (이름, 전류 mA, 시간 ms)
ACTIVE = [("측정", 12.0, 20), ("무선 송신", 25.0, 5)]
# 나머지 시간에 머무는 모드: (이름, 전류 mA, 깨어나는 시간 us)
MODES = [("Run 유지", 12.0, 0), ("Sleep", 2.0, 5), ("Stop", 0.005, 100), ("Standby", 0.001, 5000)]
PERIOD_S = 10              # 깨어나는 주기
PERIODS = [1, 10, 60, 600]


def average_ma(period_s, idle_ma):
    """평균 전류 = (각 구간의 전류 * 시간)의 합 / 주기."""
    period_ms = period_s * 1000
    active_ms = sum(ms for _, _, ms in ACTIVE)
    charge = sum(ma * ms for _, ma, ms in ACTIVE) + idle_ma * (period_ms - active_ms)   # mA * ms
    return charge / period_ms


def life_hours(avg_ma):
    return BATTERY_MAH * USABLE / avg_ma


active_ms = sum(ms for _, _, ms in ACTIVE)
active_charge = sum(ma * ms for _, ma, ms in ACTIVE) / 1000          # mA * s
print(f"주기 {PERIOD_S} s 중 활동 {active_ms} ms (듀티 {active_ms / (PERIOD_S * 1000):.2%}), 활동 전하 {active_charge:.3f} mA*s")
print("쉬는 모드   전류(mA)  깨어남(us)  평균 전류(mA)  수명(시간)   수명(일)")
life = {}
for name, idle_ma, wake_us in MODES:
    avg = average_ma(PERIOD_S, idle_ma)
    life[name] = life_hours(avg)
    print(f"{name:<9} {idle_ma:>8.3f} {wake_us:>9} {avg:>13.5f} {life[name]:>11.1f} {life[name] / 24:>9.1f}")
stop_ma = dict((n, ma) for n, ma, _ in MODES)["Stop"]
avg_stop = average_ma(PERIOD_S, stop_ma)
share = stop_ma * (PERIOD_S * 1000 - active_ms) / 1000 / (avg_stop * PERIOD_S)
print(f"Stop 모드: 평균 {avg_stop * 1000:.2f} uA 중 쉬는 구간의 몫 {share:.1%}")
print("주기(s)  평균 전류(uA)  수명(일)   (Stop 모드)")
days = {}
for p in PERIODS:
    days[p] = life_hours(average_ma(p, stop_ma)) / 24
    print(f"{p:>6} {average_ma(p, stop_ma) * 1000:>13.2f} {days[p]:>9.1f}")
floor_days = life_hours(stop_ma) / 24
print(f"한 번도 깨어나지 않을 때의 상한: {floor_days:.0f} 일 (Stop 전류 {stop_ma * 1000:.0f} uA 만 흐른다)")

assert abs(active_charge - 0.365) < 1e-9 and abs(avg_stop - 0.0414875) < 1e-9
assert round(life["Run 유지"], 1) == 14.7 and round(life["Sleep"], 1) == 86.6
assert round(life["Stop"] / 24, 1) == 176.8 and round(days[1], 1) == 19.8 and round(days[600], 1) == 1307.6
print("PASS 10 s 주기에서 평균 전류 41.49 uA, 수명은 Run 유지 14.7 시간 → Stop 모드 176.8 일")
