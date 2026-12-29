# 13주차 실습: 3점 추정(PERT)과 임계 경로(CPM)로 일정과 기한 내 완료 확률을 계산한다
from statistics import NormalDist

TASKS = {            # 작업: (이름, 낙관, 최빈, 비관 [일], 선행 작업)
    "A": ("요구 정리", 2, 3, 4, []),
    "B": ("설계", 3, 5, 13, ["A"]),
    "C": ("화면 구현", 2, 4, 6, ["B"]),
    "D": ("서버 구현", 4, 6, 14, ["B"]),
    "E": ("통합 시험", 1, 2, 3, ["C", "D"]),
    "F": ("사용 설명서", 1, 1, 1, ["A"]),
}
DEADLINE = 20

te = {k: (o + 4 * m + p) / 6 for k, (_, o, m, p, _) in TASKS.items()}       # 기대 소요
var = {k: ((p - o) / 6) ** 2 for k, (_, o, m, p, _) in TASKS.items()}       # 분산

es, ef = {}, {}
for k, (_, _, _, _, deps) in TASKS.items():          # 전진 계산 (입력이 선행 → 후행 순서로 적혀 있다)
    es[k] = max((ef[d] for d in deps), default=0)
    ef[k] = es[k] + te[k]
total = max(ef.values())

ls, lf = {}, {}
for k in reversed(TASKS):                            # 후진 계산
    followers = [j for j, t in TASKS.items() if k in t[4]]
    lf[k] = min((ls[j] for j in followers), default=total)
    ls[k] = lf[k] - te[k]

slack = {k: ls[k] - es[k] for k in TASKS}
critical = [k for k in TASKS if abs(slack[k]) < 1e-9]

print("작업 이름         te   분산   ES   EF   LS   LF  여유")
for k, (name, *_) in TASKS.items():
    mark = " *" if k in critical else ""
    print(f"{k}    {name:8s} {te[k]:5.1f} {var[k]:6.3f} {es[k]:4.0f} {ef[k]:4.0f} {ls[k]:4.0f} {lf[k]:4.0f} {slack[k]:5.0f}{mark}")

sigma = sum(var[k] for k in critical) ** 0.5
z = (DEADLINE - total) / sigma
prob = NormalDist().cdf(z)
p90 = total + NormalDist().inv_cdf(0.9) * sigma
print(f"임계 경로 {'-'.join(critical)}, 기대 기간 {total:.0f}일, 표준편차 {sigma:.2f}일")
print(f"{DEADLINE}일 안에 끝날 확률: z = {z:.2f} → {prob:.1%}")
print(f"90% 확률로 약속할 수 있는 기간: {p90:.1f}일")

assert te == {"A": 3, "B": 6, "C": 4, "D": 7, "E": 2, "F": 1}
assert critical == ["A", "B", "D", "E"] and total == 18
assert slack["C"] == 3 and slack["F"] == 14
assert round(sigma, 2) == 2.40 and round(prob, 3) == 0.797 and round(p90, 1) == 21.1
print("PASS 임계 경로 A-B-D-E 18일, 20일 내 완료 확률 79.7%")
