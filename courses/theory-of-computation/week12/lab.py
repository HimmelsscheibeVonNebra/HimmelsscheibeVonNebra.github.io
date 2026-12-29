# 12주차: 인식기와 판정기. "한 걸음씩 번갈아 실행"(도브테일링)으로 인식기 둘을 판정기로 만든다.
# 기계는 제너레이터로 흉내 낸다: yield 한 번이 한 걸음, return True 는 수락, 끝나지 않으면 무한 루프.
from itertools import count
from math import isqrt

LIMIT = 20            # 판정기를 검산할 입력 범위
STAGES = 5            # 열거기를 돌릴 단계 수


def rec_square(n):
    """A = {제곱수} 의 인식기: k = 0, 1, 2, … 를 끝없이 시도한다. 제곱수가 아니면 멈추지 않는다."""
    for k in count():
        yield
        if k * k == n:
            return True


def rec_nonsquare(n):
    """A 의 여집합의 인식기: k² < n < (k+1)² 인 k 를 끝없이 찾는다. 제곱수이면 멈추지 않는다."""
    for k in count():
        yield
        if k * k < n < (k + 1) * (k + 1):
            return True


def run_for(machine, n, budget):
    """기계를 budget 걸음까지만 돌린다. 그 안에 수락하면 True, 아니면 None(아직 모른다)."""
    gen = machine(n)
    for _ in range(budget):
        try:
            next(gen)
        except StopIteration as stop:
            return stop.value
    return None


def decide(n):
    """두 인식기를 한 걸음씩 번갈아 돌린다. 둘 중 정확히 하나는 반드시 멈추므로 항상 답한다."""
    yes, no = rec_square(n), rec_nonsquare(n)
    for steps in count(1):
        for gen, answer in ((yes, True), (no, False)):
            try:
                next(gen)
            except StopIteration:
                return answer, steps


def enumerate_language(machine, stages):
    """열거기: s 단계에서 입력 0..s 를 각각 s 걸음씩 돌려, 새로 수락한 입력을 출력한다."""
    printed = []
    for s in range(1, stages + 1):
        new = [n for n in range(s + 1) if n not in printed and run_for(machine, n, s)]
        printed += new
        print(f"  {s}단계: 입력 0..{s} 를 {s}걸음씩 → 새로 출력 {new}")
    return printed


print("인식기만 10걸음 돌렸을 때:", {n: run_for(rec_square, n, 10) for n in (4, 5, 81, 200)})
assert run_for(rec_square, 5, 10_000) is None        # 아무리 기다려도 '거부'라는 답은 오지 않는다
print("  n  판정  번갈아 돌린 걸음")
for n in range(LIMIT + 1):
    answer, steps = decide(n)
    assert answer == (isqrt(n) ** 2 == n)
    if n in (0, 5, 9, 16, 20):
        print(f"{n:>3}  {'수락' if answer else '거부'} {steps:>8}")
print("인식기로 만든 열거기:")
listed = enumerate_language(rec_square, STAGES)
assert STAGES < 3 or listed == [k * k for k in range(isqrt(STAGES) + 1)]
assert decide(16) == (True, 6) and decide(20) == (False, 6)
print(f"PASS 인식기 둘을 번갈아 돌려 0..{LIMIT} 을 모두 판정, 열거기는 {STAGES}단계까지 {listed} 출력")
