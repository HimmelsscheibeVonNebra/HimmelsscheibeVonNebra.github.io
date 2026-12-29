# 1주차 · 주소(URL)를 쪼개고, 경로를 함수에 연결해 응답을 만든다
import json

URLS = ["http://127.0.0.1:8000/",
        "http://127.0.0.1:8000/health",
        "https://ticket.example.com/shows?genre=musical&limit=5",
        "http://127.0.0.1:8000/nope"]
DEFAULT_PORT = {"http": 80, "https": 443}


def split_url(url):
    scheme, rest = url.split("://", 1)
    hostport, _, tail = rest.partition("/")
    path, _, query = ("/" + tail).partition("?")
    host, _, port = hostport.partition(":")
    params = dict(pair.split("=", 1) for pair in query.split("&")) if query else {}
    return {"scheme": scheme, "host": host, "port": int(port) if port else DEFAULT_PORT[scheme],
            "path": path, "query": params}


ROUTES = {}                      # (메서드, 경로) -> 함수 : 프레임워크가 관리하는 라우팅 표


def get(path):                   # FastAPI 의 @app.get(path) 를 흉내 낸 데코레이터
    def register(func):
        ROUTES[("GET", path)] = func
        return func
    return register


@get("/")
def read_root():
    return {"message": "공연 예매 서비스에 오신 것을 환영합니다"}


@get("/health")
def health():
    return {"status": "ok"}


def handle(method, url):         # 요청 해석 -> 함수 실행 -> 응답 작성
    parts = split_url(url)
    func = ROUTES.get((method, parts["path"]))
    status, body = (200, func()) if func else (404, {"detail": "Not Found"})
    text = json.dumps(body, ensure_ascii=False)
    headers = {"content-type": "application/json", "content-length": str(len(text.encode("utf-8")))}
    return status, headers, text


print("스킴   호스트              포트  경로     쿼리")
for url in URLS:
    p = split_url(url)
    print(f"{p['scheme']:<6} {p['host']:<19} {p['port']:<5} {p['path']:<8} {p['query']}")

print("\n라우팅 표:", sorted(ROUTES))
results = []
for url in URLS:
    status, headers, text = handle("GET", url)
    results.append(status)
    print(f"GET {split_url(url)['path']:<8} -> {status}  {headers['content-length']:>3}바이트  {text}")

assert split_url(URLS[2]) == {"scheme": "https", "host": "ticket.example.com", "port": 443,
                              "path": "/shows", "query": {"genre": "musical", "limit": "5"}}
assert split_url(URLS[0])["port"] == 8000 and split_url(URLS[0])["path"] == "/"
assert results == [200, 200, 404, 404]
assert handle("GET", URLS[1])[2] == '{"status": "ok"}'
assert handle("POST", URLS[1])[0] == 404      # 이 모형은 등록되지 않은 (메서드, 경로)를 모두 404 로 답한다
print("PASS URL 4개를 분해하고 등록된 경로 2개는 200, 나머지는 404")
