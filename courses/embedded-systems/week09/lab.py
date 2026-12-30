# 9주차: ADC 양자화(분해능, LSB, 오차)와 샘플링(에일리어싱), 센서 값 환산
import math

VREF = 3.3                 # 기준 전압 (V)
BITS = 12                  # ADC 분해능
INPUTS = [0.0, 0.5, 1.0, 3.2999, 3.3]       # 입력 전압 (V)
FS = 1000                  # 샘플링 주파수 (Hz)
TONES = [100, 400, 600, 900, 1100]          # 입력 신호 주파수 (Hz)
TEMP_C = 25.0              # 가상의 온도 센서: V = 0.5 + 0.01 * T  (10 mV/도, 0 도에서 0.5 V)


def adc(volt, bits=BITS):
    levels = 1 << bits
    return max(0, min(levels - 1, int(volt / VREF * levels)))     # 내림하고, 범위 밖은 잘라 낸다


def to_volt(code, bits=BITS):
    return code * VREF / (1 << bits)


def alias(f, fs):
    return abs(f - round(f / fs) * fs)             # 샘플링한 뒤에 보이는 주파수


lsb_mv = VREF / (1 << BITS) * 1000
print(f"{BITS}비트, VREF {VREF} V: 단계 {1 << BITS}개, 1 LSB = {lsb_mv:.4f} mV")
print("입력(V)    코드   되돌린 전압(V)  오차(mV)")
codes = {}
for v in INPUTS:
    codes[v] = adc(v)
    print(f"{v:<8} {codes[v]:>6} {to_volt(codes[v]):>12.4f} {(v - to_volt(codes[v])) * 1000:>10.4f}")
print("비트  1 LSB(mV)  이상적인 SQNR(dB) = 6.02 N + 1.76")
sqnr = {}
for bits in (8, 10, 12):
    sqnr[bits] = 6.02 * bits + 1.76
    print(f"{bits:>3} {VREF / (1 << bits) * 1000:>9.3f} {sqnr[bits]:>12.2f}")
print(f"fs = {FS} Hz (나이퀴스트 주파수 {FS // 2} Hz)")
seen = {f: alias(f, FS) for f in TONES}
for f in TONES:
    print(f"  입력 {f:>5} Hz → 보이는 주파수 {seen[f]:>4} Hz", "" if f <= FS / 2 else " (에일리어싱)")
code_t = adc(0.5 + 0.01 * TEMP_C)
temp_back = (to_volt(code_t) - 0.5) / 0.01
step_c = lsb_mv / 10
print(f"온도 {TEMP_C} 도 → {0.5 + 0.01 * TEMP_C:.3f} V → 코드 {code_t} → {temp_back:.2f} 도 (한 단계 = {step_c:.4f} 도)")
print(f"8비트였다면 코드 {adc(0.75, 8)}, 한 단계 = {VREF / 256 * 100:.2f} 도")

assert [codes[v] for v in INPUTS] == [0, 620, 1241, 4095, 4095]
assert abs(lsb_mv - 0.8057) < 1e-4 and abs(sqnr[12] - 74.0) < 1e-9
assert seen == {100: 100, 400: 400, 600: 400, 900: 100, 1100: 100}
assert code_t == 930 and adc(0.75, 8) == 58 and math.isclose(temp_back, 24.93, abs_tol=0.005)
print("PASS 1 LSB = 0.8057 mV, 0.5 V → 620, 900 Hz 는 100 Hz 로 보이고, 25 도는 코드 930 이다")
