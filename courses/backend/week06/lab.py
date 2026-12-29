# 6주차 · 라우터 → 서비스 → 저장소 3계층과 의존성 주입(Depends) 해석기 모형
import inspect

SEATS = {1: "available", 2: "reserved"}              # DB 역할
TRACE = []

class Depends:                                       # "이 인자는 저 함수의 결과로 채워 달라"는 표시
    def __init__(self, dependency):
        self.dependency = dependency

class SeatUnavailable(Exception):                    # 서비스 계층의 예외. HTTP 상태 코드를 모른다
    pass

def get_session():                                   # yield 의존성: 요청이 끝나면 뒷정리를 한다
    TRACE.append("세션 열림")
    try:
        yield SEATS
    finally:
        TRACE.append("세션 닫힘")

class SeatRepository:                                # 데이터 계층: 조회와 저장만 한다
    def __init__(self, session):
        self.session = session
    def status(self, seat_id):
        return self.session[seat_id]
    def mark_reserved(self, seat_id):
        self.session[seat_id] = "reserved"

def get_repository(session=Depends(get_session)):
    TRACE.append("저장소 생성")
    return SeatRepository(session)

def reserve(repo, seat_id):                          # 서비스 계층: 규칙만 안다. 저장소는 밖에서 받는다
    TRACE.append("서비스 규칙")
    if repo.status(seat_id) != "available":
        raise SeatUnavailable(seat_id)
    repo.mark_reserved(seat_id)
    return {"seat_id": seat_id, "status": "reserved"}

def reserve_seat(seat_id, repo=Depends(get_repository)):     # 웹 계층(라우터): 입력을 받고 응답을 만든다
    TRACE.append("라우터 실행")
    return 201, reserve(repo, seat_id)

OVERRIDES = {}                                       # app.dependency_overrides 의 역할
HANDLERS = {SeatUnavailable: lambda exc: (409, {"detail": f"좌석 {exc.args[0]}번은 이미 예매되었습니다"})}

def solve(func, cleanup, **given):                   # 인자의 기본값이 Depends 면 그 함수를 먼저 풀어서 넣는다
    kwargs = dict(given)
    for name, param in inspect.signature(func).parameters.items():
        if isinstance(param.default, Depends):
            value = solve(OVERRIDES.get(param.default.dependency, param.default.dependency), cleanup)
            if inspect.isgenerator(value):
                cleanup.append(value)
                value = next(value)
            kwargs[name] = value
    return func(**kwargs)

def request(route, **path_params):
    TRACE.clear()
    cleanup = []
    try:
        result = solve(route, cleanup, **path_params)
    except tuple(HANDLERS) as exc:                   # 예외를 한곳에서 응답으로 바꾼다
        result = HANDLERS[type(exc)](exc)
    finally:
        for generator in reversed(cleanup):          # 성공이든 실패든 세션을 닫는다
            generator.close()
    return result, list(TRACE)

first, second = request(reserve_seat, seat_id=1), request(reserve_seat, seat_id=1)
OVERRIDES[get_repository] = lambda: SeatRepository({1: "available"})    # 테스트용 가짜 저장소로 교체
third = request(reserve_seat, seat_id=1)
for label, (result, trace) in (("1번 좌석 예매", first), ("같은 좌석 다시", second), ("가짜 저장소로", third)):
    print(f"{label}: {result}\n    {' -> '.join(trace)}")

assert first[0] == (201, {"seat_id": 1, "status": "reserved"}) and second[0][0] == 409
assert first[1] == ["세션 열림", "저장소 생성", "라우터 실행", "서비스 규칙", "세션 닫힘"] == second[1]
assert third[0][0] == 201 and third[1] == ["라우터 실행", "서비스 규칙"] and SEATS[1] == "reserved"
print("PASS 의존성을 풀어 201, 규칙 위반은 409(세션은 닫힘), 저장소를 바꾸면 세션 없이 201")
