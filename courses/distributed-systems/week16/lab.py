# 16주차 · 가용성 계산: 9의 개수와 허용 중단 시간, 직렬·병렬 구성, 정족수 가용성, 오류 예산
from math import comb

MIN_PER_YEAR, MIN_PER_30D = 365 * 24 * 60, 30 * 24 * 60

def series(*parts):                                      # 모두 살아 있어야 동작
    total = 1.0
    for a in parts:
        total *= a
    return total

def parallel(a, n):                                      # n 개 중 하나만 살아 있으면 동작 (고장이 독립이라고 가정)
    return 1 - (1 - a) ** n

def at_least(k, n, a):                                   # n 개 중 k 개 이상 살아 있을 확률
    return sum(comb(n, i) * a ** i * (1 - a) ** (n - i) for i in range(k, n + 1))

print("가용성      1년 허용 중단       30일 허용 중단")
downtime = {}
for nines in ("99", "99.9", "99.99", "99.999"):
    a = float(nines) / 100
    downtime[nines] = ((1 - a) * MIN_PER_YEAR, (1 - a) * MIN_PER_30D)
    print(f"{nines + '%':<9} {downtime[nines][0]:>10.2f}분 ({downtime[nines][0] / 60:>6.2f}시간) {downtime[nines][1]:>8.2f}분")

# 서비스 구성: 로드 밸런서 → 앱 서버 n대(병렬) → 데이터베이스
LB, APP, DB = 0.9999, 0.99, 0.9995
print("\n앱 서버 수   앱 계층      전체 가용성   1년 허용 중단(시간)")
system = {}
for n in (1, 2, 3):
    system[n] = series(LB, parallel(APP, n), DB)
    print(f"    {n}       {parallel(APP, n):.6f}    {system[n]:.6f}     {(1 - system[n]) * MIN_PER_YEAR / 60:>6.2f}")

# 복제본 N 대, 정족수 Q: 노드 하나의 가용성이 0.99 일 때 정족수를 채울 확률
print("\n N  정족수  채울 확률")
quorum = {}
for n in (1, 3, 5):
    q = n // 2 + 1
    quorum[n] = at_least(q, n, 0.99)
    print(f" {n}    {q}     {quorum[n]:.6f}")

# 오류 예산: SLO 99.9%, 30일 동안 요청 2,000,000건
SLO, REQUESTS, FAILED_SO_FAR, DAYS_PASSED = 0.999, 2_000_000, 1_200, 10
budget = round((1 - SLO) * REQUESTS)
burn_rate = (FAILED_SO_FAR / budget) / (DAYS_PASSED / 30)
print(f"\n오류 예산 {budget}건 가운데 {DAYS_PASSED}일 동안 {FAILED_SO_FAR}건 사용 ({FAILED_SO_FAR / budget:.0%}), 소진 속도 {burn_rate:.1f}배")
print(f"이 속도면 예산은 {30 / burn_rate:.1f}일째에 바닥난다")

assert round(downtime["99.9"][0], 1) == 525.6 and round(downtime["99.9"][1], 1) == 43.2
assert round(downtime["99.999"][0], 2) == 5.26
assert round(system[1], 4) == 0.9894 and round(system[2], 4) == 0.9993 and system[1] < min(LB, APP, DB)
assert quorum[1] < quorum[3] < quorum[5] and round(quorum[3], 6) == 0.999702
assert budget == 2000 and round(burn_rate, 1) == 1.8
print("PASS 99.9%는 30일에 43.2분, 앱 서버를 2대로 늘리면 전체 가용성이 0.9894에서 0.9993으로 오른다")
