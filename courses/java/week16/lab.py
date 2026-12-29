# 16주차 모형: MiniLib 최종 데모 점검표
# 9~15주의 규칙(회원 유형별 한도, 예외, Map 과 대기열, 집계, CSV 저장)을 한 시나리오로 묶어 확인한다.
from collections import deque

LIMIT = {"Student": 5, "Faculty": 10, "Guest": 2}               # sealed interface Member 의 세 유형
members = {"s1": "Student", "f1": "Faculty", "g1": "Guest"}
items = {f"B{i}": f"자바 {i}권" for i in range(1, 5)}              # Map<String, LibraryItem>
loans = {m: [] for m in members}                                # Map<Member, List<Loan>>
holder, waiting = {}, {i: deque() for i in items}               # 자료 -> 빌린 회원, 자료 -> 예약 대기열
history = []

def borrow(member, item):
    if item not in items:
        return "NoSuchElementException"
    if len(loans[member]) >= LIMIT[members[member]]:
        return "LoanLimitExceededException"
    if item in holder:
        waiting[item].append(member)                            # 대출 중이면 예약 대기열 끝에 선다
        return "ItemNotAvailableException, 예약"
    holder[item] = member
    loans[member].append(item)
    history.append(member)
    return "대출"

def give_back(item):
    loans[holder.pop(item)].remove(item)
    if waiting[item]:                                           # FIFO: 먼저 예약한 회원에게 넘긴다
        return f"반납, {waiting[item][0]} 에게 " + borrow(waiting[item].popleft(), item)
    return "반납"

def save():                                                     # loans.csv 의 줄들
    return [f"{item},{member}" for item, member in sorted(holder.items())]

def load(lines):
    return dict(line.split(",") for line in lines)

SCENARIO = [("borrow", "g1", "B1", "대출"), ("borrow", "g1", "B2", "대출"),
            ("borrow", "g1", "B3", "LoanLimitExceededException"),
            ("borrow", "s1", "B1", "ItemNotAvailableException, 예약"),
            ("borrow", "f1", "B1", "ItemNotAvailableException, 예약"),
            ("borrow", "f1", "B9", "NoSuchElementException"),
            ("return", None, "B1", "반납, s1 에게 대출"), ("borrow", "f1", "B3", "대출")]
print("동작    회원  자료  결과")
for action, member, item, expected in SCENARIO:
    actual = borrow(member, item) if action == "borrow" else give_back(item)
    print(f"{action:<6}  {member or '-':<4}  {item:<4}  {actual}")
    assert actual == expected, (actual, expected)

count = {m: history.count(m) for m in members}                  # groupingBy(member, counting())
top = sorted(count, key=lambda m: (-count[m], m))
csv = save()
print("대출 중:", holder, "/ B1 대기열:", list(waiting["B1"]))
print("누적 대출 횟수:", count, "-> 상위:", top[0], "/ loans.csv:", csv)
assert holder == {"B2": "g1", "B1": "s1", "B3": "f1"} and list(waiting["B1"]) == ["f1"]
assert count == {"s1": 1, "f1": 1, "g1": 2} and top[0] == "g1"
assert load(csv) == holder and all(len(loans[m]) <= LIMIT[members[m]] for m in members)
print(f"PASS 시나리오 {len(SCENARIO)}단계 통과, 한도 초과 1건과 예약 2건 처리, CSV 왕복 일치")
