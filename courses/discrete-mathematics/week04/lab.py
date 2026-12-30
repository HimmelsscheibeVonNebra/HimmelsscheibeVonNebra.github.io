# 4주차 종합 실습 · 곱의 법칙, 순서 버리기, 후보 수와 검사 비용
from collections import Counter
from itertools import combinations, permutations
from math import comb, factorial, perm

DIGITS, PLACES = 10, 3                     # 1단계: 숫자 종류와 자리 수
PEOPLE, TEAM = "ABCDE", 2                  # 2단계: 사람과 팀 크기
VERTICES, SIZE = 6, 3                      # 3단계: 정점 수와 후보 집합의 크기

# %% 1단계 · 곱의 법칙
print(f"[1단계] 숫자 {DIGITS}종류, 서로 다른 {PLACES}자리, 앞자리는 0이 아님")
prefixes, product_rule = [()], 1
for place in range(PLACES):
    grown = [p + (d,) for p in prefixes for d in range(DIGITS) if d not in p and (place or d)]
    choices = DIGITS - 1 if place == 0 else DIGITS - place
    branch = Counter(p[:-1] for p in grown)    # 앞부분마다 이어지는 선택의 수
    assert set(branch.values()) == {choices}   # 모든 가지의 선택 수가 같아야 곱할 수 있다
    product_rule *= choices
    print(f"  {place + 1}번째 자리: 가지마다 {choices}가지 → 누적 {product_rule}")
    prefixes = grown
numbers = [p for p in permutations(range(DIGITS), PLACES) if p[0] != 0]
assert len(numbers) == product_rule and sorted(prefixes) == sorted(numbers)
print("후보 수:", len(numbers))

# %% 2단계 · 순서와 조합
lists = list(permutations(PEOPLE, TEAM))
times = Counter("".join(sorted(p)) for p in lists)     # 같은 팀이 몇 번 나왔는가
print("[2단계] 팀별 나열 수:", " ".join(f"{team}:{k}" for team, k in sorted(times.items())))
print("역할 있음:", len(lists))
print("역할 없음:", len(list(combinations(PEOPLE, TEAM))))
assert set(times.values()) == {factorial(TEAM)} and len(times) == len(lists) // factorial(TEAM)
print("  크기 r   나열   r!   팀")
for r in range(len(PEOPLE) + 1):
    teams = len({frozenset(p) for p in permutations(PEOPLE, r)})
    assert teams == comb(len(PEOPLE), r) == perm(len(PEOPLE), r) // factorial(r)
    print(f"  {r:6d}{perm(len(PEOPLE), r):7d}{factorial(r):5d}{teams:5d}")
print(f"  팀 크기를 모두 더하면 {sum(comb(len(PEOPLE), r) for r in range(len(PEOPLE) + 1))} = 2^{len(PEOPLE)}")

# 거짓 주장: 'A 나 B 를 적어도 한 명' = A·B 중 하나를 고르고 나머지를 아무나 고른다
claimed = [frozenset((first, *others)) for first in "AB"
           for others in combinations([p for p in PEOPLE if p != first], TEAM - 1)]
actual = [t for t in combinations(PEOPLE, TEAM) if "A" in t or "B" in t]
twice = sorted("".join(sorted(t)) for t, k in Counter(claimed).items() if k > 1)
print(f"거짓 주장 'A나 B 포함 = 먼저 고르고 나머지': 주장 {len(claimed)}, 실제 {len(actual)}, 두 번 센 팀 {twice}")
assert len(claimed) - len(twice) == len(actual) == comb(len(PEOPLE), TEAM) - comb(len(PEOPLE) - 2, TEAM)


# %% 3단계 · 비용 분해
def checks(n, k):                          # 고리 그래프에서 이웃 없는 k개 고르기: 이웃 쌍을 보면 멈춘다
    done = 0
    for chosen in combinations(range(n), k):
        for a, b in combinations(chosen, 2):
            done += 1
            if (b - a) % n in (1, n - 1):
                break
    return done


print("[3단계] 정점   후보  후보당 쌍  쌍 검사 상한  조기 중단  (전체 부분집합 수)")
for n in (VERTICES, VERTICES + 2, 2 * VERTICES):
    upper, real = comb(n, SIZE) * comb(SIZE, 2), checks(n, SIZE)
    assert len(list(combinations(range(n), SIZE))) == comb(n, SIZE) and real <= upper
    print(f"  {n:9d}{comb(n, SIZE):7d}{comb(SIZE, 2):10d}{upper:12d}{real:11d}{2**n:14d}")
print("후보", comb(VERTICES, SIZE), "후보당 쌍", comb(SIZE, 2),
      "전체 쌍 검사 상한", comb(VERTICES, SIZE) * comb(SIZE, 2))
print("PASS 곱의 법칙과 r! 나누기가 열거와 같고, 중복해서 센 주장은 반례 팀으로 드러난다")
