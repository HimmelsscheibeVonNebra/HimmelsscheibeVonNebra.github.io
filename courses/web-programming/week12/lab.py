# 12주차 · 동일 출처 판정, CORS 응답 읽기 허용 여부, HTML 이스케이프 — 브라우저가 내리는 결정의 모형
import html

DEFAULT_PORT = {"http": 80, "https": 443}
PAGE = "https://shop.example.com"                    # 스크립트가 실행되는 문서의 출처

def origin(url):                                     # 출처 = (스킴, 호스트, 포트)
    scheme, rest = url.split("://")
    host, _, port = rest.split("/")[0].partition(":")
    return (scheme, host, int(port) if port else DEFAULT_PORT[scheme])

SAFE_METHODS = {"GET", "HEAD", "POST"}
SAFE_TYPES = {"application/x-www-form-urlencoded", "multipart/form-data", "text/plain"}

def needs_preflight(method, headers):                # 단순 요청이 아니면 OPTIONS 로 먼저 물어본다
    custom = [h for h in headers if h.lower() not in ("accept", "accept-language", "content-language", "content-type")]
    return method not in SAFE_METHODS or bool(custom) or headers.get("Content-Type", "text/plain") not in SAFE_TYPES

def cors(page, url, method="GET", headers=None, credentials=False, response=None):
    headers, response = headers or {}, response or {}
    if origin(page) == origin(url):
        return "허용(같은 출처)"
    allow = response.get("Access-Control-Allow-Origin")
    if allow != page and not (allow == "*" and not credentials):
        return "차단(Allow-Origin 불일치)"
    if credentials and response.get("Access-Control-Allow-Credentials") != "true":
        return "차단(Allow-Credentials 없음)"
    if needs_preflight(method, headers):
        if method not in SAFE_METHODS and method not in response.get("Access-Control-Allow-Methods", ""):
            return "차단(프리플라이트: 메서드)"
        allowed = response.get("Access-Control-Allow-Headers", "").lower()
        if any(h.lower() not in allowed for h in headers if h.lower() != "accept"):
            return "차단(프리플라이트: 헤더)"
        return "허용(프리플라이트 통과)"
    return "허용"

API = "https://api.example.com/shows"
OPEN = {"Access-Control-Allow-Origin": "*"}
STRICT = {"Access-Control-Allow-Origin": PAGE, "Access-Control-Allow-Credentials": "true",
          "Access-Control-Allow-Methods": "GET, POST, DELETE", "Access-Control-Allow-Headers": "content-type"}
JSON_BODY = {"Content-Type": "application/json"}
CASES = [
    ("같은 출처 GET", dict(url=PAGE + "/api/me")),
    ("포트가 다른 GET, CORS 헤더 없음", dict(url="https://shop.example.com:8443/api")),
    ("다른 출처 GET, 헤더 없음", dict(url=API)),
    ("다른 출처 GET, Allow-Origin *", dict(url=API, response=OPEN)),
    ("쿠키 포함 GET, Allow-Origin *", dict(url=API, credentials=True, response=OPEN)),
    ("쿠키 포함 GET, 출처 지정", dict(url=API, credentials=True, response=STRICT)),
    ("JSON POST, Allow-Origin * 뿐", dict(url=API, method="POST", headers=JSON_BODY, response=OPEN)),
    ("JSON POST, 헤더 허용", dict(url=API, method="POST", headers=JSON_BODY, response=STRICT)),
    ("PUT, 메서드 미허용", dict(url=API, method="PUT", response=STRICT)),
]
print(f"{'요청':<28} 프리플라이트  판정")
verdicts = []
for name, case in CASES:
    verdicts.append(cors(PAGE, **case))
    pre = origin(PAGE) != origin(case["url"]) and needs_preflight(case.get("method", "GET"), case.get("headers", {}))
    print(f"{name:<24} {'필요' if pre else '-':^10} {verdicts[-1]}")

def escape(text):                                    # 텍스트를 HTML 에 넣기 전에 다섯 글자를 바꾼다
    for char, entity in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#x27;")):
        text = text.replace(char, entity)
    return text

REVIEW = '<img src=x onerror="alert(1)"> 최고 & 감동'
safe = escape(REVIEW)
print("\n후기 원문  :", REVIEW)
print("이스케이프 :", safe)
print("태그로 해석될 '<' 의 수:", REVIEW.count("<"), "→", safe.count("<"))

assert origin("http://a.com") == ("http", "a.com", 80) and origin(PAGE) != origin("http://shop.example.com")
assert [v.startswith("허용") for v in verdicts] == [True, False, False, True, False, True, False, True, False]
assert safe == html.escape(REVIEW, quote=True) and html.unescape(safe) == REVIEW
assert safe.startswith("&lt;img src=x onerror=&quot;alert(1)&quot;&gt;")
print(f"PASS 요청 {len(CASES)}건 중 {sum(v.startswith('허용') for v in verdicts)}건만 응답을 읽을 수 있고, 이스케이프한 후기에는 '<' 가 없다")
