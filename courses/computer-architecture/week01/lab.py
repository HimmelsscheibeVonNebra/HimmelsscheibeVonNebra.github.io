# 1주차 · 성능식: CPU 시간 = 명령 수 × 평균 CPI ÷ 클록 주파수
DESIGNS = {"A": (100, 2, 2), "B": (100, 1.5, 1)}               # 이름: (명령 수, 평균 CPI, GHz)
MIX = {"산술": (50, 1), "적재": (30, 4), "분기": (20, 2)}      # 종류: (명령 수, CPI)
FREQ_GHZ = 2
ARITH_SCALE = 0.5                                              # 컴파일러가 산술 명령 수를 몇 배로 바꾸는가


def time_ns(instructions, cpi, frequency_ghz):
    return instructions * cpi / frequency_ghz


def average_cpi(mix):                    # 실행 비율로 가중한 평균
    total = sum(count for count, _ in mix.values())
    return sum(count / total * cpi for count, cpi in mix.values())


def count_cycles(mix):                   # 검산용: 명령을 하나씩 실행하며 사이클을 센다
    clock = 0
    for count, cpi in mix.values():
        for _ in range(int(count)):
            clock += cpi
    return clock


def speedup(old_ns, new_ns):
    return old_ns / new_ns


print("[1] 두 설계의 CPU 시간")
for name, (n, cpi, ghz) in DESIGNS.items():
    print(f"  {name}: {n}개 × CPI {cpi} = {n * cpi:g}사이클, 주기 {1 / ghz:g} ns → {time_ns(n, cpi, ghz):g} ns")
t_a, t_b = (time_ns(*DESIGNS[k]) for k in "AB")
print(f"  A 에 대한 B 의 향상률 = {t_a:g}/{t_b:g} = {speedup(t_a, t_b):.3f}배")

print("[2] 명령 구성에서 평균 CPI 구하기")
total = sum(count for count, _ in MIX.values())
for kind, (count, cpi) in MIX.items():
    print(f"  {kind}: 비율 {count / total:.2f} × CPI {cpi} = {count / total * cpi:.2f}")
base = average_cpi(MIX)
print(f"  평균 CPI = {base:.2f}")

print("[3] 적재의 CPI 만 줄일 때")
count, old_cpi = MIX["적재"]
for new_cpi in range(old_cpi, -1, -1):
    changed = average_cpi({**MIX, "적재": (count, new_cpi)})
    print(f"  적재 CPI {new_cpi} → 평균 {changed:.2f}, 향상률 {base / changed:.2f}배")

print(f"[4] 산술 명령을 {ARITH_SCALE:g}배로 바꿀 때")
new_mix = {**MIX, "산술": (MIX["산술"][0] * ARITH_SCALE, MIX["산술"][1])}
times = []
for label, mix in (("전", MIX), ("후", new_mix)):
    n, cpi = sum(c for c, _ in mix.values()), average_cpi(mix)
    times.append(time_ns(n, cpi, FREQ_GHZ))
    print(f"  {label}: 명령 {n:g}개, 평균 CPI {cpi:.2f}, {times[-1]:.1f} ns, {1000 * FREQ_GHZ / cpi:.0f} MIPS")
gain = speedup(*times)
print(f"  향상률 {gain:.3f}배 (1보다 크면 빨라진 것)")

assert time_ns(100, 2, 2) == 100
assert time_ns(100, 1.5, 1) == 150
assert time_ns(60, 1.5, 1) == 90
assert abs(base * total - count_cycles(MIX)) < 1e-9
assert abs(gain - count_cycles(MIX) / count_cycles(new_mix)) < 1e-9, "향상률이 사이클 수의 비와 다르다"
print("PASS CPI와 클록에 따른 CPU 시간, 하나씩 센 사이클과 일치")
