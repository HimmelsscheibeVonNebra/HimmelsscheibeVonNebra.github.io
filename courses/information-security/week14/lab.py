# 14주차 실습: HTML 문맥별 출력 인코딩, 동일 출처 판정, CSRF 토큰 검사
import hmac
import html
import re
import secrets
from html.parser import HTMLParser

SAMPLES = ["Tom & Jerry", "1 < 2 > 0", "<script>alert(1)</script>", '" autofocus x="', "it's"]


def escape_html(text):
    """요소 내용과 따옴표로 감싼 속성값에 넣을 때: & 를 가장 먼저 바꾼다."""
    for ch, entity in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#x27;")):
        text = text.replace(ch, entity)
    return text


def safe_url(url):
    """href 에 넣을 주소는 스킴 허용 목록으로 거른다. 인코딩만으로는 javascript: 를 못 막는다."""
    return url if re.match(r"https?://", url, re.I) else "#"


class Shape(HTMLParser):
    """브라우저가 보게 될 구조: 태그 이름과 속성 목록"""
    def __init__(self, page):
        super().__init__()
        self.tags = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, attrs))


def origin(url):
    scheme, host, port = re.match(r"(\w+)://([^/:]+)(?::(\d+))?", url).groups()
    return scheme, host.lower(), int(port or {"http": 80, "https": 443}[scheme])


print("입력                        인코딩 결과")
for s in SAMPLES:
    print(f"{s:<27} {escape_html(s)}")
    assert escape_html(s) == html.escape(s, quote=True) and html.unescape(escape_html(s)) == s
assert escape_html(SAMPLES[2]) == "&lt;script&gt;alert(1)&lt;/script&gt;"
assert escape_html(escape_html("<")) == "&amp;lt;"           # 두 번 인코딩하면 화면에 &lt; 가 그대로 보인다

print("\n템플릿에 넣은 방식     브라우저가 보는 태그")
raw = Shape(f"<p>{SAMPLES[2]}</p>").tags
enc = Shape(f"<p>{escape_html(SAMPLES[2])}</p>").tags
print("요소 내용, 그대로     ", [t for t, _ in raw])
print("요소 내용, 인코딩     ", [t for t, _ in enc])
raw_attr = Shape(f'<input value="{SAMPLES[3]}">').tags[0][1]
enc_attr = Shape(f'<input value="{escape_html(SAMPLES[3])}">').tags[0][1]
print("속성값, 그대로        ", [name for name, _ in raw_attr])
print("속성값, 인코딩        ", [name for name, _ in enc_attr])
assert [t for t, _ in raw] == ["p", "script"] and [t for t, _ in enc] == ["p"]
assert [n for n, _ in raw_attr] == ["value", "autofocus", "x"] and enc_attr == [("value", SAMPLES[3])]
assert safe_url("https://example.kr/a") != "#" and safe_url("javascript:alert(1)") == "#"

print("\n동일 출처 판정 (기준 https://shop.example.kr/cart)")
base = origin("https://shop.example.kr/cart")
verdicts = []
for url in ("https://shop.example.kr:443/pay", "http://shop.example.kr/cart", "https://api.example.kr/cart", "https://shop.example.kr:8443/"):
    verdicts.append(origin(url) == base)
    print(f"{url:<34} {origin(url)}  {'같은 출처' if verdicts[-1] else '다른 출처'}")
assert verdicts == [True, False, False, False]

token = secrets.token_hex(16)                 # 세션마다 서버가 뽑아 폼에 심는 값
check = lambda submitted: submitted is not None and hmac.compare_digest(submitted, token)
csrf = [check(token), check(None), check("0" * 32)]
print("\nCSRF 토큰 검사 (올바른 토큰, 토큰 없음, 추측한 토큰):", csrf)
assert csrf == [True, False, False]
print("PASS 인코딩 5건이 표준 구현과 일치, 인코딩 뒤 태그는 p 하나·속성은 value 하나, 동일 출처 1/4, CSRF 1/3 통과")
