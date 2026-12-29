# 8주차 모형: 중간 실기(MiniLib ⑦ 범위)의 기준 답안과 채점표
# 자료 유형 계층, 대출/반납 상태 검증, 연체료 계산을 상태 기계로 옮기고 시나리오를 채점한다.
LOAN_DAYS = {"Book": 14, "Dvd": 3, "Magazine": 7}       # abstract int loanDays() 의 구현들
DAILY_FEE, MAX_FEE = 100, 3000
ITEMS = {"B1": "Book", "D1": "Dvd", "M1": "Magazine"}

# (날짜, 동작, 자료 ID, 기대 결과, 배점)
SCENARIO = [
    (1, "borrow", "B1", "반납 예정일 15", 10),
    (1, "borrow", "D1", "반납 예정일 4", 10),
    (2, "borrow", "B1", "거부: 이미 대출 중", 15),
    (3, "return", "M1", "거부: 대출 중이 아님", 15),
    (15, "return", "B1", "연체료 0원", 10),
    (20, "borrow", "M1", "반납 예정일 27", 10),
    (32, "return", "M1", "연체료 500원", 15),
    (40, "return", "D1", "연체료 3,000원", 15),
]

def make_library(max_fee=MAX_FEE):
    due = {}                                             # 대출 중인 자료 -> 반납 예정일

    def borrow(day, item):
        if item in due:
            return "거부: 이미 대출 중"
        due[item] = day + LOAN_DAYS[ITEMS[item]]         # 다형성: 유형마다 기간이 다르다
        return f"반납 예정일 {due[item]}"

    def give_back(day, item):
        if item not in due:
            return "거부: 대출 중이 아님"
        late = max(0, day - due.pop(item))
        return f"연체료 {min(late * DAILY_FEE, max_fee):,}원"

    return {"borrow": borrow, "return": give_back}, due

def grade(library, scenario):
    score = 0
    print("날짜  동작    자료  결과                   배점")
    for day, action, item, expected, points in scenario:
        actual = library[action](day, item)
        ok = actual == expected
        score += points if ok else 0
        print(f"{day:>4}  {action:<6}  {item:<4}  {actual:<20}  {points if ok else 0:>2}/{points}")
    return score

library, due = make_library()
score = grade(library, SCENARIO)
print(f"합계 {score}/{sum(p for *_, p in SCENARIO)}, 아직 대출 중인 자료 {sorted(due)}")
assert score == 100 and not due

# 흔한 오답: 상한을 빼먹은 연체료. 채점표가 이 실수를 잡아내는지 확인한다.
buggy, _ = make_library(max_fee=10**9)
print("-- 상한(Math.min)을 빼먹은 답안")
wrong = grade(buggy, SCENARIO)
assert wrong == 85
print(f"PASS 기준 답안 100점, 상한을 빼먹은 답안 {wrong}점")
