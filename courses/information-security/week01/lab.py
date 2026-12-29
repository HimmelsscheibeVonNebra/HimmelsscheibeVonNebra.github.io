# 1주차 실습: 위험 = 가능성 x 영향, 연간 기대 손실(ALE)과 통제의 순편익
from fractions import Fraction

# (위협, 깨지는 보안 목표, 가능성 1~5, 영향 1~5, 1회 손실 SLE(만원), 연간 발생 횟수 ARO)
THREATS = [
    ("성적 무단 열람", "기밀성", 2, 5, 4000, Fraction(1, 10)),
    ("성적 무단 변경", "무결성", 1, 5, 6000, Fraction(1, 20)),
    ("수강신청 서버 중단", "가용성", 4, 3, 500, Fraction(2)),
    ("조교 계정 비밀번호 추측", "기밀성", 3, 4, 1200, Fraction(1, 2)),
]
# (통제, 대상 위협 번호, 통제 후 ARO 배율, 연간 비용(만원))
CONTROLS = [
    ("조교 계정 다중 인증", 3, Fraction(1, 10), 100),
    ("수강신청 서버 증설", 2, Fraction(1, 4), 900),
    ("성적 변경 감사 로그와 이중 승인", 1, Fraction(1, 5), 150),
]


def level(score):
    return "높음" if score >= 15 else "중간" if score >= 8 else "낮음"


def ale(sle, aro):
    """연간 기대 손실 = 1회 손실 x 연간 발생 횟수"""
    return sle * aro


print("번호 위협                     목표    가능성x영향  등급   ALE(만원)")
scores, ales = [], []
for i, (name, goal, like, impact, sle, aro) in enumerate(THREATS):
    scores.append(like * impact)
    ales.append(ale(sle, aro))
    print(f"{i:>3}  {name:<14} {goal}  {like}x{impact}={scores[-1]:>2}  {level(scores[-1])}  {ales[-1]}")

order = sorted(range(len(THREATS)), key=lambda i: (-scores[i], -ales[i]))
print("처리 우선순위(점수, 같은 점수면 ALE 순):", [THREATS[i][0] for i in order])

print("\n통제                         ALE 전 -> 후   절감   비용   순편익")
net = {}
for name, target, factor, cost in CONTROLS:
    before = ales[target]
    after = before * factor
    net[name] = before - after - cost
    verdict = "도입" if net[name] > 0 else "보류"
    print(f"{name:<18} {before} -> {after}   {before - after}   {cost}   {net[name]}  {verdict}")

assert scores == [10, 5, 12, 12]
assert ales == [400, 300, 1000, 600]
assert [level(s) for s in scores] == ["중간", "낮음", "중간", "중간"]
assert net["조교 계정 다중 인증"] == 440
assert net["수강신청 서버 증설"] == -150
assert net["성적 변경 감사 로그와 이중 승인"] == 90
assert order[0] == 2
print("PASS 위협 4개의 위험 점수와 ALE, 통제 3개의 순편익 440/-150/90")
