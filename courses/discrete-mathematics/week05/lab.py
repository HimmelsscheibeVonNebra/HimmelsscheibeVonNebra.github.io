# 5주차 종합 실습 · 파스칼 항등식, 포함배제, 별과 막대
from itertools import combinations, product
from math import comb

ITEMS, SIZE = 6, 3                         # 1단계: 6개 중 3개
ENDS = 4                                   # 2단계: 처음 또는 끝이 1인 비트열의 길이
LENGTH, POSITIONS = 5, (0, 2, 4)           # 2단계: 비트열 길이와 지정 위치
DIVISORS, LIMIT = (2, 3, 5), 100           # 2단계: 배수 세기
BALLS, LOWER = 7, (1, 1, 1)                # 3단계: 공의 수와 상자별 하한

# %% 1단계 · 파스칼 항등식
print(f"[1단계] {ITEMS}개 중 {SIZE}개: 지정 원소 0 을 넣는가")
chosen = list(combinations(range(ITEMS), SIZE))
having, lacking = [c for c in chosen if 0 in c], [c for c in chosen if 0 not in c]
print(f"  넣는다 {len(having)}개 (예 {having[:1]}), 뺀다 {len(lacking)}개 (예 {lacking[:1]})")
assert (len(having), len(lacking)) == (comb(ITEMS - 1, SIZE - 1), comb(ITEMS - 1, SIZE))
print(len(chosen), "=", len(having), "+", len(lacking))
row = [1]
for n in range(1, ITEMS + 1):              # 덧셈만으로 만든 행을 comb 와 비교한다
    row = [a + b for a, b in zip([0] + row, row + [0])]
    print(f"  {n}행: {row}")
    assert row == [comb(n, r) for r in range(n + 1)]


# %% 2단계 · 세 조건의 중복
def alternating(sets):                     # 교집합 크기의 합을 겹친 수 j 별로 돌려준다
    return [sum(len(set.intersection(*group)) for group in combinations(sets, j))
            for j in range(1, len(sets) + 1)]


def signed(sums):
    return sum(-s if j % 2 else s for j, s in enumerate(sums))


def multiples(limit):
    return [{x for x in range(1, limit + 1) if x % d == 0} for d in DIVISORS]


short = list(product(range(2), repeat=ENDS))
ends = [{w for w in short if w[i]} for i in (0, -1)]
print(f"[2단계] 길이 {ENDS}, 처음 또는 끝이 1: 합 {alternating(ends)[0]} - 교집합 {alternating(ends)[1]} = {signed(alternating(ends))}")
assert signed(alternating(ends)) == len(ends[0] | ends[1])
words = list(product(range(2), repeat=LENGTH))
sets = [{w for w in words if w[i]} for i in POSITIONS]
union = set.union(*sets)
assert len(union) == signed(alternating(sets))
print(len(union), "개; 여사건", len(set(words) - union))
sums = alternating(multiples(LIMIT))
print(f"  1~{LIMIT} 중 {DIVISORS} 의 배수: 겹친 수별 합 {sums} → 부호를 번갈아 {signed(sums)}개")
assert signed(sums) == sum(any(x % d == 0 for d in DIVISORS) for x in range(1, LIMIT + 1))
for limit in range(1, 61):                 # 여러 범위에서 직접 세기와 비교한다
    assert signed(alternating(multiples(limit))) == len(set.union(*multiples(limit)))
wrong = next((m for m in range(1, 201) if signed(alternating(multiples(m))[:2]) != len(set.union(*multiples(m)))), None)
print("거짓 주장 '두 개씩의 교집합만 빼면 된다':", "1~200 에 반례 없음" if wrong is None else f"1~{wrong} 에서 처음 깨진다 "
      f"(주장 {signed(alternating(multiples(wrong))[:2])}, 실제 {len(set.union(*multiples(wrong)))})")

# %% 3단계 · 하한이 있는 분배
boxes = len(LOWER)
print(f"[3단계] 공 {BALLS}개, 상자별 하한 {LOWER}")
allocations = [xs for xs in product(range(BALLS + 1), repeat=boxes)
               if sum(xs) == BALLS and all(x >= low for x, low in zip(xs, LOWER))]
free = BALLS - sum(LOWER)                  # 하한만큼 먼저 넣고 남은 별
pictures = set()
for xs in allocations:
    picture = "|".join("*" * (x - low) for x, low in zip(xs, LOWER))
    if len(pictures) < 4:
        print(f"  {xs} ↔ {picture}")
    pictures.add(picture)
assert len(pictures) == len(allocations) == comb(free + boxes - 1, boxes - 1)
print(len(allocations), allocations[:4])
print(f"PASS 파스칼 항등식, 포함배제, 별과 막대가 모두 열거와 일치한다 ({len(chosen)}, {signed(sums)}, {len(allocations)})")
