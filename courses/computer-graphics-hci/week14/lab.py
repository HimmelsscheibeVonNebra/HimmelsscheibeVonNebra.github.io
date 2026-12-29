# 14주차 · 사용성 평가: SUS 점수 계산과 A/B 테스트 해석
from math import sqrt, erf, isclose
from statistics import mean, stdev

# 참가자별 SUS 응답 10문항 (1 = 전혀 그렇지 않다 … 5 = 매우 그렇다). 꾸며 낸 예시 자료.
RESPONSES = {"P1": [4, 2, 4, 1, 4, 2, 5, 2, 4, 2], "P2": [5, 1, 5, 1, 5, 1, 5, 1, 5, 1],
             "P3": [3, 3, 3, 3, 3, 3, 3, 3, 3, 3], "P4": [2, 4, 3, 4, 2, 3, 2, 4, 3, 4],
             "P5": [4, 1, 5, 2, 4, 2, 4, 1, 4, 3]}
AB_TESTS = [("큰 표본", 1000, 120, 1000, 150), ("작은 표본", 100, 12, 100, 15)]   # (이름, nA, 전환A, nB, 전환B)


def sus(answers):                                      # 홀수 문항: 응답-1, 짝수 문항: 5-응답, 합 x 2.5
    assert len(answers) == 10 and all(1 <= a <= 5 for a in answers)
    odd = sum(a - 1 for a in answers[0::2])            # 1, 3, 5, 7, 9번 (긍정 문항)
    even = sum(5 - a for a in answers[1::2])           # 2, 4, 6, 8, 10번 (부정 문항)
    return (odd + even) * 2.5, odd, even


def normal_cdf(z):
    return 0.5 * (1 + erf(z / sqrt(2)))


def ab_test(n_a, x_a, n_b, x_b):                       # 두 비율의 차에 대한 z 검정(양측)과 95% 신뢰구간
    p_a, p_b, pooled = x_a / n_a, x_b / n_b, (x_a + x_b) / (n_a + n_b)
    z = (p_b - p_a) / sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    p_value = 2 * (1 - normal_cdf(abs(z)))
    se = sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    return p_b - p_a, z, p_value, (p_b - p_a - 1.96 * se, p_b - p_a + 1.96 * se)


print("참가자  홀수 기여  짝수 기여  SUS")
scores = []
for who, answers in RESPONSES.items():
    score, odd, even = sus(answers)
    scores.append(score)
    print(f"  {who}      {odd:2d}        {even:2d}     {score:5.1f}")
print(f"평균 {mean(scores):.1f}, 표준편차 {stdev(scores):.1f}, 범위 {min(scores)}~{max(scores)} (n = {len(scores)})")
assert scores == [80.0, 100.0, 50.0, 32.5, 80.0] and mean(scores) == 68.5
assert sus([1, 5] * 5)[0] == 0 and sus([5, 5, 5, 5, 5, 5, 5, 5, 5, 5])[0] == 50   # 모두 5 로 찍어도 50

print("실험       전환율 A  전환율 B   차이     z      p값     95% 신뢰구간")
results = {}
for name, n_a, x_a, n_b, x_b in AB_TESTS:
    diff, z, p, (lo, hi) = results[name] = ab_test(n_a, x_a, n_b, x_b)
    print(f"{name}\t{x_a / n_a:7.3f}  {x_b / n_b:7.3f}  {diff:6.3f}  {z:5.2f}  {p:6.4f}  [{lo:7.4f}, {hi:6.4f}]")
big, small = results["큰 표본"], results["작은 표본"]
assert isclose(big[0], small[0]) and big[2] < 0.05 < small[2]      # 같은 차이라도 표본 크기에 따라 결론이 다르다
assert round(big[1], 2) == 1.96 and round(big[2], 3) == 0.050 and round(small[2], 2) == 0.53
assert big[3][0] > 0 and small[3][0] < 0 < small[3][1]
print(f"PASS SUS 평균 68.5, A/B 큰 표본 p = {big[2]:.4f}, 작은 표본 p = {small[2]:.4f}")
