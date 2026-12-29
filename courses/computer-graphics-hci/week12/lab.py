# 12주차 · 지각·인지와 Fitts·Hick 법칙: 난이도 지수와 예측 시간
from math import log2, isclose

# 아래 a, b 는 실습을 위해 가정한 예시 값이다. 실제 값은 장치와 사용자를 측정해 회귀로 구한다.
FITTS_A, FITTS_B = 0.2, 0.1                            # 초, 초/비트
HICK_A, HICK_B = 0.2, 0.15                             # 초, 초/비트
TARGETS = [("가까운 큰 버튼", 240, 80), ("보통 버튼", 480, 32), ("먼 작은 아이콘", 1260, 20),
           ("두 배로 확대한 화면", 960, 64), ("거리 = 폭", 160, 160)]   # (이름, 거리 D, 폭 W) 화소
MEASURED = [(1, 0.31), (2, 0.39), (3, 0.52), (4, 0.60), (5, 0.68)]    # 꾸며 낸 측정값 (ID, 평균 시간)


def fitts_id(d, w):                                    # 섀넌 공식: ID = log2(D/W + 1) 비트
    return log2(d / w + 1)


def fitts_time(d, w, a=FITTS_A, b=FITTS_B):            # MT = a + b·ID
    return a + b * fitts_id(d, w)


def hick_time(n, a=HICK_A, b=HICK_B):                  # 같은 확률의 선택지 n 개: T = a + b·log2(n + 1)
    return a + b * log2(n + 1)


def fit_line(points):                                  # 최소제곱 직선 y = a + b x
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    b = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    return my - b * mx, b


print("목표                    D     W   D/W    ID(비트)  예측 MT(초)")
for name, d, w in TARGETS:
    print(f"{name:12s}\t{d:6d} {w:5d} {d / w:5.1f}  {fitts_id(d, w):7.3f}  {fitts_time(d, w):8.3f}")
assert all(isclose(fitts_id(d, w), k) for (_, d, w), k in zip(TARGETS, (2, 4, 6, 4, 1)))
assert isclose(fitts_time(480, 32), 0.6) and isclose(fitts_time(960, 64), 0.6)   # D 와 W 를 함께 키우면 같다
assert isclose(fitts_time(1260, 20) - fitts_time(1260, 40), FITTS_B * (6 - log2(32.5)))

print("선택지 n   log2(n+1)  예측 결정 시간(초)")
for n in (1, 3, 7, 15, 16):
    print(f"{n:6d}   {log2(n + 1):8.3f}   {hick_time(n):8.3f}")
flat = hick_time(16)                                   # 16개를 한 화면에
nested = 2 * hick_time(4)                              # 4개 묶음에서 고르고 다시 4개 중에서
print(f"16개 한 단계 {flat:.3f}초, 4x4 두 단계 {nested:.3f}초")
assert isclose(hick_time(7), 0.65) and flat < nested   # 로그 법칙에서는 단계를 나누면 절편이 두 번 든다

a, b = fit_line(MEASURED)
print(f"측정값에 맞춘 직선: MT = {a:.3f} + {b:.3f}·ID  (처리율 1/b = {1 / b:.2f} 비트/초)")
assert isclose(a, 0.215) and isclose(b, 0.095)
task = hick_time(7) + fitts_time(480, 32)              # 7개 중 고르고, 그 버튼까지 움직인다
print(f"결정 + 이동: {hick_time(7):.2f} + {fitts_time(480, 32):.2f} = {task:.2f}초")
assert isclose(task, 1.25)
print("PASS Fitts ID 2·4·6·4·1 비트, Hick 7개 0.65초, 회귀 a=0.215 b=0.095")
