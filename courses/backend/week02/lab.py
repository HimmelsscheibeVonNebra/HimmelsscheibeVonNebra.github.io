# 2주차 · HTTP 요청 문자열을 해석하고, 경로·쿼리·본문을 검증해 응답을 만든다
import json

SHOWS = {1: {"id": 1, "title": "레미제라블", "genre": "musical", "price": 90000},
         2: {"id": 2, "title": "햄릿", "genre": "play", "price": 40000},
         3: {"id": 3, "title": "캣츠", "genre": "musical", "price": 80000}}
def http(request_line, body=""):                              # 요청 줄 + 헤더 + 빈 줄 + 본문
    return f"{request_line} HTTP/1.1\r\nHost: localhost:8000\r\nContent-Type: application/json\r\n\r\n{body}"

REQUESTS = [http("GET /shows"), http("GET /shows?genre=musical&limit=1"), http("GET /shows/2"),
            http("GET /shows/99"), http("GET /shows/abc"),
            http("POST /shows", '{"title": "오페라의 유령", "genre": "musical", "price": -5}'),
            http("POST /shows", '{"title": "오페라의 유령", "genre": "musical", "price": 120000}')]
REASON = {200: "OK", 201: "Created", 404: "Not Found", 422: "Unprocessable Entity"}
SHOW_CREATE = {"title": str, "genre": str, "price": int}      # Pydantic 모델의 필드와 타입

def parse_request(raw):
    head, _, body = raw.partition("\r\n\r\n")                 # 빈 줄이 헤더와 본문을 가른다
    lines = head.split("\r\n")
    method, target, _version = lines[0].split(" ")            # 요청 줄
    headers = {k.lower(): v for k, v in (line.split(": ", 1) for line in lines[1:])}
    path, _, qs = target.partition("?")
    query = dict(pair.split("=", 1) for pair in qs.split("&")) if qs else {}
    return method, path, query, headers, body

def validate(data):                                           # 모델 검증: 오류를 모두 모아 돌려준다
    errors = []
    for field, kind in SHOW_CREATE.items():
        if field not in data:
            errors.append({"loc": ["body", field], "msg": "필수 항목이 없다"})
        elif not isinstance(data[field], kind):
            errors.append({"loc": ["body", field], "msg": f"{kind.__name__} 타입이 아니다"})
    if isinstance(data.get("price"), int) and data["price"] < 0:
        errors.append({"loc": ["body", "price"], "msg": "0 이상이어야 한다"})
    return errors

def handle(raw):
    method, path, query, _headers, body = parse_request(raw)
    seg = [s for s in path.split("/") if s]
    if method == "GET" and seg == ["shows"]:
        rows = [s for s in SHOWS.values() if query.get("genre") in (None, s["genre"])]
        return 200, rows[:int(query.get("limit", 10))]
    if method == "GET" and len(seg) == 2 and seg[0] == "shows":
        if not seg[1].isdigit():                              # show_id: int 로 바꿀 수 없다
            return 422, {"detail": [{"loc": ["path", "show_id"], "msg": "int 타입이 아니다"}]}
        show = SHOWS.get(int(seg[1]))
        return (200, show) if show else (404, {"detail": "공연을 찾을 수 없습니다"})
    if method == "POST" and seg == ["shows"]:
        data = json.loads(body)
        errors = validate(data)
        if errors:
            return 422, {"detail": errors}
        SHOWS[max(SHOWS) + 1] = show = {"id": max(SHOWS) + 1, **data}
        return 201, show
    return 404, {"detail": "Not Found"}

def to_http(status, body):                                    # 상태 줄 + 헤더 + 빈 줄 + 본문
    text = json.dumps(body, ensure_ascii=False)
    return (f"HTTP/1.1 {status} {REASON[status]}\r\ncontent-type: application/json\r\n"
            f"content-length: {len(text.encode('utf-8'))}\r\n\r\n{text}")

codes = []
for raw in REQUESTS:
    status, body = handle(raw)
    codes.append(status)
    summary = [s["title"] for s in body] if isinstance(body, list) else body
    print(f"{raw.split(chr(13))[0]:<42} -> {status} {summary}")
print("\n마지막 응답 전체:")
print(to_http(status, body).replace("\r\n", "\n"))

assert parse_request(REQUESTS[1])[:3] == ("GET", "/shows", {"genre": "musical", "limit": "1"})
assert codes == [200, 200, 200, 404, 422, 422, 201]
assert handle(REQUESTS[1])[1] == [SHOWS[1]] and SHOWS[4]["price"] == 120000
print("PASS 요청 7개의 상태 코드 200·200·200·404·422·422·201")
