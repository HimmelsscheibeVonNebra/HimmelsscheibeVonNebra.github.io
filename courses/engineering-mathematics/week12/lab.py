# 12주차 · 푸리에 변환과 이산 푸리에 변환
import cmath
import math

FS = 32                          # 표본화 주파수 (Hz)
N = 32                           # 표본 수. 주파수 간격은 FS/N = 1 Hz
TONES = [(3, 1.0), (7, 0.5)]     # (주파수 Hz, 진폭) 의 목록
F_HIGH = 20                      # 나이퀴스트 주파수 FS/2 를 넘는 주파수

def signal(tones):               # x[n] = Σ A·sin(2π f n / FS)
    return [sum(a * math.sin(2 * math.pi * f * n / FS) for f, a in tones) for n in range(N)]

def dft(x):                      # X[k] = Σ x[n]·e^(−2πi·kn/N)
    n_ = len(x)
    return [sum(x[n] * cmath.exp(-2j * math.pi * k * n / n_) for n in range(n_)) for k in range(n_)]

def idft(X):                     # x[n] = (1/N) Σ X[k]·e^(+2πi·kn/N)
    n_ = len(X)
    return [sum(X[k] * cmath.exp(2j * math.pi * k * n / n_) for k in range(n_)) / n_ for n in range(n_)]

def peaks(X):                    # 0 ~ FS/2 범위에서 진폭 2|X[k]|/N 이 큰 칸
    return [(k * FS / N, 2 * abs(X[k]) / N) for k in range(N // 2 + 1) if 2 * abs(X[k]) / N > 0.1]

# 1) 연속 푸리에 변환: f(t) = e^(−t) (t ≥ 0) 의 F(ω) = 1/(1 + iω) 를 수치 적분으로 확인
W, DT, STEPS = 2.0, 0.05, 400
num = sum(math.exp(-(i + 0.5) * DT) * cmath.exp(-1j * W * (i + 0.5) * DT) for i in range(STEPS)) * DT
print(f"F({W}) 수치 적분 = {num.real:.4f} {num.imag:+.4f}i, 공식 1/(1+{W}i) = {(1 / (1 + 1j * W)).real:.4f} {(1 / (1 + 1j * W)).imag:+.4f}i")
assert abs(num - 1 / (1 + 1j * W)) < 1e-3

# 2) 합성 신호의 DFT
small = dft([1, 0, -1, 0])                                         # 손으로 계산하는 N = 4 예
print("x = [1, 0, -1, 0] 의 DFT:", [round(v.real, 6) + 0.0 for v in small])
assert all(abs(v - w) < 1e-9 for v, w in zip(small, [0, 2, 0, 2]))
x = signal(TONES)
X = dft(x)
print("  k   주파수(Hz)   |X[k]|    진폭 2|X[k]|/N")
for k in range(N // 2 + 1):
    if k <= 8 or abs(X[k]) > 1e-6:
        print(f"{k:3d}   {k * FS / N:8.1f}   {abs(X[k]):7.3f}   {2 * abs(X[k]) / N:7.3f}")
found = peaks(X)
print("찾은 주파수와 진폭:", [(f, round(a, 3)) for f, a in found])
assert abs(X[N - 3] - X[3].conjugate()) < 1e-9                     # 실수 신호: X[N−k] 는 X[k] 의 켤레

back = idft(X)
err = max(abs(b - a) for a, b in zip(x, back))
print(f"역변환 최대 오차 = {err:.1e}")
assert err < 1e-9

power_t = sum(v * v for v in x)                                    # 파세발: Σ x² = (1/N) Σ |X|²
power_f = sum(abs(v) ** 2 for v in X) / N
print(f"파세발: Σ x[n]² = {power_t:.4f}, (1/N) Σ |X[k]|² = {power_f:.4f}")
assert abs(power_t - power_f) < 1e-9

# 3) 에일리어싱: FS/2 를 넘는 주파수는 FS − f 로 접혀 보인다
alias = peaks(dft(signal([(F_HIGH, 1.0)])))
print(f"{F_HIGH} Hz 신호를 {FS} Hz 로 표본화하면 봉우리:", [(f, round(a, 3)) for f, a in alias])
if TONES == [(3, 1.0), (7, 0.5)] and (FS, N, F_HIGH) == (32, 32, 20):
    assert [f for f, _ in found] == [3.0, 7.0] and abs(found[0][1] - 1.0) < 1e-9 and abs(found[1][1] - 0.5) < 1e-9
    assert [f for f, _ in alias] == [12.0]
print(f"PASS 봉우리 {[f for f, _ in found]} Hz, 역변환 오차 {err:.0e}, {F_HIGH} Hz 는 {alias[0][0]:.0f} Hz 로 보인다")
