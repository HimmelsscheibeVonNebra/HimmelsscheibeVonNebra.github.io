# 16주차 · 종합: 하나의 시스템을 여러 방법으로
import cmath
import math

R, L, C = 2.0, 1.0, 0.2              # 직렬 RLC 회로 (Ω, H, F)
E = 1.0                              # 입력 전압의 크기 (V)
DT, T_END = 0.1, 8.0                 # 걸음 크기와 끝 시각 (s)
OMEGA = 0.0                          # 0 이면 계단 입력 E, 양수면 E·sin(OMEGA·t)

alpha, w0sq = R / (2 * L), 1 / (L * C)                   # v'' + 2α v' + ω₀² v = ω₀² e(t)
root = cmath.sqrt(alpha * alpha - w0sq)
s1, s2 = -alpha + root, -alpha - root                    # 특성근 = 전달 함수의 극점
assert s1 != s2, "임계감쇠(중근)는 해의 꼴이 달라 이 식을 쓸 수 없다"
kind = "부족감쇠" if root.imag else "과감쇠"

def source(t):
    return E * math.sin(OMEGA * t) if OMEGA > 0 else E

def exact(t):                        # 방법 1: 특성근(라플라스 역변환)으로 구한 계단 응답
    return E * (1 - (s2 * cmath.exp(s1 * t) - s1 * cmath.exp(s2 * t)) / (s2 - s1)).real

def impulse(t):                      # 충격 응답 h(t) = ω₀²(e^(s1 t) − e^(s2 t))/(s1 − s2)
    return (w0sq * (cmath.exp(s1 * t) - cmath.exp(s2 * t)) / (s1 - s2)).real

def deriv(t, v, w):                  # 상태 (v, w = v') 의 1계 연립 방정식
    return w, w0sq * (source(t) - v) - 2 * alpha * w

def gain(w):                         # 주파수 응답의 크기 |H(iω)|, H(s) = ω₀²/(s² + 2αs + ω₀²)
    return abs(w0sq / ((1j * w) ** 2 + 2 * alpha * 1j * w + w0sq))

n = round(T_END / DT)
ts = [k * DT for k in range(n + 1)]
rk, v, w = [0.0], 0.0, 0.0           # 방법 2: 4차 룽게–쿠타, v(0) = v'(0) = 0
for t in ts[:-1]:
    k1 = deriv(t, v, w)
    k2 = deriv(t + DT / 2, v + DT / 2 * k1[0], w + DT / 2 * k1[1])
    k3 = deriv(t + DT / 2, v + DT / 2 * k2[0], w + DT / 2 * k2[1])
    k4 = deriv(t + DT, v + DT * k3[0], w + DT * k3[1])
    v += DT / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
    w += DT / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    rk.append(v)
hs, es = [impulse(t) for t in ts], [source(t) for t in ts]
conv = [0.0]                         # 방법 3: v(t) = ∫ h(t − τ) e(τ) dτ 를 사다리꼴 공식으로
for m in range(1, n + 1):
    total = sum(hs[m - k] * es[k] for k in range(m + 1)) - (hs[m] * es[0] + hs[0] * es[m]) / 2
    conv.append(total * DT)

print(f"R = {R}, L = {L}, C = {C}: 특성근 {s1:.3f}, {s2:.3f} ({kind}), ω₀ = {math.sqrt(w0sq):.4f}, ζ = {alpha / math.sqrt(w0sq):.4f}")
print("  t      해석해     룽게–쿠타   합성곱")
for k in range(0, n + 1, round(1 / DT)):
    print(f"{ts[k]:4.1f}   {exact(ts[k]) if OMEGA == 0 else float('nan'):8.5f}   {rk[k]:8.5f}   {conv[k]:8.5f}")
err_conv = max(abs(a - b) for a, b in zip(rk, conv))
print(f"룽게–쿠타와 합성곱의 최대 차 = {err_conv:.2e}")
assert err_conv < 2e-2
if OMEGA == 0:
    err_rk = max(abs(exact(t) - x) for t, x in zip(ts, rk))
    peak = max(rk)
    print(f"해석해와 룽게–쿠타의 최대 차 = {err_rk:.2e}, 최댓값 {peak:.4f} V (t = {ts[rk.index(peak)]:.1f} s), 최종값 {rk[-1]:.4f} V")
    assert err_rk < 1e-3 and abs(rk[-1] - E) < 0.01 * E
    best = max((gain(k / 100), k / 100) for k in range(0, 501))
    print(f"주파수 응답: |H(i·0)| = {gain(0):.3f}, 최대 |H| = {best[0]:.4f} (ω = {best[1]:.2f} rad/s)")
    print(f"PASS {kind} 계단 응답: 해석해·룽게–쿠타·합성곱이 일치, 최댓값 {peak:.4f} V")
else:
    amp = max(abs(x) for x in rk[-round(2 * math.pi / OMEGA / DT) - 1:])
    print(f"마지막 한 주기의 진폭 = {amp:.4f}, 예측 |H(iω)|·E = {gain(OMEGA) * E:.4f}")
    assert abs(amp - gain(OMEGA) * E) < 0.05 * E
    print(f"PASS 사인 입력 ω = {OMEGA:.4f}: 정상 상태 진폭 {amp:.4f} ≈ |H(iω)|·E = {gain(OMEGA) * E:.4f}")
