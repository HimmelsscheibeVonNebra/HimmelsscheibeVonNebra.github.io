# 8주차 · 중간 복습: 손으로 푼 답을 ANSWERS 에 적고 실행하면 계산 결과와 대조한다
from itertools import combinations

ANSWERS = {                                               # 내 답을 여기에 적는다 (처음에는 정답이 들어 있다)
    "1 π publisher(σ price<10000(Book)) 의 튜플 수": 2,
    "2 굿스포츠 책을 주문한 고객 수": 3,
    "3 HAVING COUNT(*)>=2 를 통과한 출판사 수": 3,
    "4 AVG(price) (NULL 두 개 포함)": 15000,
    "5 R(ABCD), {AB→C, C→D, D→A} 의 후보 키": ["AB", "BC", "BD"],
    "6 {A→B, AB→C, A→C} 의 최소 덮개 크기": 2,
}
BOOK = [(1, "굿스포츠", 7000), (2, "나무수", 13000), (3, "대한미디어", 22000), (4, "대한미디어", 35000),
        (5, "굿스포츠", 8000), (6, "굿스포츠", 6000), (7, "이상미디어", 20000), (8, "이상미디어", 13000),
        (9, "삼성당", 7500), (10, "Pearson", 13000)]
ORDERS = [(1, 1, 1), (2, 1, 3), (3, 2, 5), (4, 3, 6), (5, 4, 7), (6, 1, 2), (7, 4, 8), (8, 3, 10), (9, 2, 10), (10, 3, 8)]
PRICES = [10000, None, 20000, None]


def closure(attrs, fds):
    result = set(attrs)
    while True:
        new = {a for l, r in fds if set(l) <= result for a in r} - result
        if not new:
            return result
        result |= new


def candidate_keys(schema, fds):
    keys = []
    for n in range(1, len(schema) + 1):
        for c in combinations(schema, n):
            if closure(c, fds) == set(schema) and not any(set(k) <= set(c) for k in keys):
                keys.append("".join(c))
    return keys


computed = {}
# 1. 관계 대수: 선택 뒤 추출 (집합이므로 중복 제거)
computed[1] = len({pub for _, pub, price in BOOK if price < 10000})
# 2. 세 릴레이션 조인 π custid(σ publisher='굿스포츠'(Book) ⋈ Orders) 와 관계 해석 ∃ 의 결과가 같아야 한다
algebra = {c for _, c, b in ORDERS for bid, pub, _ in BOOK if b == bid and pub == "굿스포츠"}
calculus = {c for c in range(1, 6) if any(oc == c and any(bid == b and pub == "굿스포츠" for bid, pub, _ in BOOK)
                                         for _, oc, b in ORDERS)}
assert algebra == calculus
computed[2] = len(algebra)
# 3. SQL: SELECT publisher, COUNT(*) FROM Book GROUP BY publisher HAVING COUNT(*) >= 2
groups = {}
for _, pub, _ in BOOK:
    groups[pub] = groups.get(pub, 0) + 1
computed[3] = len([p for p, n in groups.items() if n >= 2])
# 4. 집계 함수는 NULL 을 건너뛴다: AVG = SUM / COUNT(price), COUNT(*) 로 나누지 않는다
known = [p for p in PRICES if p is not None]
computed[4] = sum(known) // len(known)
# 5, 6. 함수 종속
FD5 = [("AB", "C"), ("C", "D"), ("D", "A")]
computed[5] = candidate_keys("ABCD", FD5)
cover = [("A", "B"), ("AB", "C"), ("A", "C")]
for i, (lhs, a) in enumerate(cover):                      # 왼쪽 줄이기: AB→C 에서 B 는 불필요하다 (A⁺ 에 C 가 있다)
    for x in lhs:
        if len(cover[i][0]) > 1 and a in closure(cover[i][0].replace(x, ""), cover):
            cover[i] = (cover[i][0].replace(x, ""), a)
cover = list(dict.fromkeys(cover))                        # 같아진 A→C 를 하나로
for fd in list(cover):                                    # 중복 종속 제거는 하나씩 차례로 한다
    rest = [g for g in cover if g != fd]
    if set(fd[1]) <= closure(fd[0], rest):
        cover = rest
computed[6] = len(cover)

print("문제                                              내 답            계산 결과        판정")
score = 0
for i, (question, mine) in enumerate(ANSWERS.items(), start=1):
    ok = mine == computed[i]
    score += ok
    print(f"{question:46s} {str(mine):16s} {str(computed[i]):16s} {'맞음' if ok else '틀림'}")
print(f"C⁺ = {''.join(sorted(closure('C', FD5)))},  남은 덮개 = {[l + '→' + r for l, r in cover]}")
print(f"점수 {score} / {len(ANSWERS)}")

assert [computed[i] for i in range(1, 7)] == [2, 3, 3, 15000, ["AB", "BC", "BD"], 2]
assert sum(known) // len(PRICES) == 7500                  # COUNT(*) 로 나누면 다른 값이 된다
assert cover == [("A", "B"), ("A", "C")]
print("PASS 1~7주 복습 문제 6개의 기준 답을 계산했다")
