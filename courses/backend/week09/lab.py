# 9주차 · 작은 테스트 실행기: 테스트 찾기, 픽스처 주입, 입력 표 반복, 가짜 저장소, 버그 잡기
import inspect

PRICE = {"VIP": 150000, "R": 110000, "S": 80000}

def ticket_price(grade, count):                      # 10장 이상이면 10% 단체 할인
    if grade not in PRICE or count < 1:
        raise ValueError("등급 또는 수량 오류")
    total = PRICE[grade] * count
    return total * 9 // 10 if count >= 10 else total

def buggy_price(grade, count):                       # 경계를 > 로 잘못 쓴 판
    total = PRICE[grade] * count
    return total * 9 // 10 if count > 10 else total

IMPL = {"price": ticket_price}                       # 테스트 대상. 아래에서 버그 판으로 바꿔 끼운다

class FakeSeatRepo:                                  # 테스트 대역: DB 대신 딕셔너리 (12번만 이미 예매됨)
    def __init__(self):
        self.seats = {n: "reserved" if n == 12 else "available" for n in range(1, 13)}

class ReservationService:
    def __init__(self, repo):
        self.repo = repo
    def reserve(self, seat_ids, grade):
        if any(self.repo.seats[s] != "available" for s in seat_ids):
            raise ValueError("이미 예매된 좌석")
        for s in seat_ids:
            self.repo.seats[s] = "reserved"
        return IMPL["price"](grade, len(seat_ids))

def service():                                       # 픽스처: 테스트마다 새 가짜 저장소 -> 서로 영향이 없다
    return ReservationService(FakeSeatRepo())
FIXTURES = {"service": service}                      # pytest 에서는 @pytest.fixture 가 등록한다

def parametrize(cases):                              # @pytest.mark.parametrize
    def mark(func):
        func.cases = cases
        return func
    return mark

def raises(error, func, *args):                      # with pytest.raises(error):
    try:
        func(*args)
    except error:
        return True
    return False

@parametrize([("R", 1, 110000), ("S", 2, 160000), ("VIP", 9, 1350000), ("VIP", 10, 1350000), ("R", 11, 1089000)])
def test_price(grade, count, expected):
    assert IMPL["price"](grade, count) == expected
def test_unknown_grade_rejected():
    assert raises(ValueError, ticket_price, "A", 1)
def test_reserve_marks_seats(service):
    assert service.reserve([1, 2], "S") == 160000 and service.repo.seats[2] == "reserved"
def test_taken_seat_rejected(service):
    assert raises(ValueError, service.reserve, [11, 12], "R") and service.repo.seats[11] == "available"
def test_group_discount_through_service(service):
    assert service.reserve(list(range(1, 11)), "S") == 720000

TESTS = [f for name, f in list(globals().items()) if name.startswith("test_")]   # 이름으로 테스트를 찾는다

def run(label):
    marks = ""
    for func in TESTS:
        for case in getattr(func, "cases", [()]):
            fixtures = {n: FIXTURES[n]() for n in inspect.signature(func).parameters if n in FIXTURES}
            try:
                func(*case, **fixtures)
                marks += "."
            except AssertionError:
                marks += "F"
                print("    FAILED", func.__name__, list(case) if case else "")
    print(f"[{label}] {marks}  {marks.count('.')} passed, {marks.count('F')} failed")
    return marks

print("찾은 테스트 함수", len(TESTS), "개:", ", ".join(f.__name__ for f in TESTS))
good = run("정상 구현")
IMPL["price"] = buggy_price
bad = run("경계 버그 구현")
assert len(TESTS) == 5 and good == "........." and bad == "...F....F"
print("PASS 정상 구현은 9개 통과, 경계 버그는 10장 경우 2개에서 잡힌다")
