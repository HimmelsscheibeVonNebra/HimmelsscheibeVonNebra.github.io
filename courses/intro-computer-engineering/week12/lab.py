# 12주차 실습: 은닉 상태가 순서를 기억하는 방식, 기울기의 반복 곱, 다음 글자 예측에 필요한 문맥
import math
from collections import Counter, defaultdict

TEXT = "hello hello hello"          # 다음 글자 예측에 쓸 문자열
W, U = 0.5, 1.0                     # 선형 상태 모형 h ← W·h + U·x
SEQUENCES = [[1, 0, 0], [0, 0, 1]]  # 같은 값, 다른 순서
FACTORS, LENGTHS = [0.5, 0.9, 1.0, 1.1], [1, 10, 50]

def run_state(xs, w=W, u=U, squash=False):
    """같은 가중치를 시점마다 다시 쓰며 상태를 갱신한다."""
    h, states = 0.0, []
    for x in xs:
        h = w * h + u * x
        h = math.tanh(h) if squash else h
        states.append(h)
    return states

def context_table(text, k):
    """앞의 k글자(문맥) → 그 다음에 나온 글자들의 횟수"""
    table = defaultdict(Counter)
    for i in range(k, len(text)):
        table[text[i - k:i]][text[i]] += 1
    return table

def accuracy(text, k):
    """문맥마다 가장 자주 나온 다음 글자를 예측으로 삼았을 때 맞히는 비율"""
    table = context_table(text, k)
    correct = sum(max(counter.values()) for counter in table.values())
    return correct, len(text) - k

print("[1] 선형 상태 h ← 0.5·h + x: 순서가 다르면 마지막 상태가 다르다")
for xs in SEQUENCES:
    print(f"  입력 {xs} → 상태 {run_state(xs)}")
print(f"  tanh를 씌운 RNN 꼴: {[round(h, 4) for h in run_state(SEQUENCES[0], squash=True)]}")

print("[2] 기울기 배율 = 국소 배율을 시점 수만큼 곱한 값")
print("  배율   " + "".join(f"{n:>4}단계      " for n in LENGTHS))
for f in FACTORS:
    print(f"  {f:<5}  " + "".join(f"{f ** n:<14.6g}" for n in LENGTHS))

print("[3] 입력과 정답은 한 칸 차이")
print(f"  입력 {TEXT[:5]!r} → 정답 {TEXT[1:6]!r}")

print("[4] 문맥 길이별 다음 글자 예측")
for k in (1, 2):
    table = context_table(TEXT, k)
    correct, total = accuracy(TEXT, k)
    ambiguous = {ctx: dict(c) for ctx, c in table.items() if len(c) > 1}
    print(f"  문맥 {k}글자: {correct}/{total} 정답, 갈리는 문맥 {ambiguous}")

assert run_state([1, 0, 0], 0.5, 1.0) == [1.0, 0.5, 0.25] and run_state([0, 0, 1], 0.5, 1.0) == [0.0, 0.0, 1.0]
assert abs(0.5 ** 10 - 0.0009765625) < 1e-15 and 0.9 ** 50 < 0.01 < 100 < 1.1 ** 50
assert TEXT != "hello hello hello" or (accuracy(TEXT, 1) == (13, 16) and accuracy(TEXT, 2) == (15, 15))
print("PASS 순서에 따른 상태 차이, 기울기 소실·폭주 배율, 문맥 길이의 효과 확인")
