# 13주차 · 첫 렌더링까지의 시간과 HTTP 캐시의 신선도 판정 — 브라우저가 '기다릴지, 다시 받을지' 정하는 모형
HTML_MS = 200                                        # HTML 이 도착하는 시각. 그 뒤 나머지를 동시에 받기 시작한다
PAGES = {                                            # 자원: (받는 시간 ms, 렌더링을 막는가)
    "1) CSS 와 스크립트를 head 에 그대로": {"style.css": (300, True), "app.js": (400, True), "poster.jpg": (900, False)},
    "2) 스크립트에 defer": {"style.css": (300, True), "app.js": (400, False), "poster.jpg": (900, False)},
    "3) defer + 첫 화면 CSS 를 HTML 안에": {"rest.css": (300, False), "app.js": (400, False), "poster.jpg": (900, False)},
}

def first_render(resources):                         # 렌더링을 막는 자원이 모두 와야 첫 화면을 그린다
    return HTML_MS + max([ms for ms, blocking in resources.values() if blocking], default=0)

def load_done(resources):
    return HTML_MS + max(ms for ms, _ in resources.values())

print(f"{'구성':<30} 첫 렌더링  모든 자원")
renders = []
for name, resources in PAGES.items():
    renders.append(first_render(resources))
    print(f"{name:<28} {renders[-1]:>5}ms  {load_done(resources):>6}ms")

# HTTP 캐시: 자원마다 Cache-Control 과 크기(kB), 서버에서 내용이 바뀌는 시각(초)
RESOURCES = {
    "app.3f9a.js": ("max-age=31536000, immutable", 120, None),
    "index.html": ("no-cache", 8, 100),
    "api/shows": ("max-age=60", 20, 100),
    "api/me": ("no-store", 2, None),
}
VISITS = [0, 30, 90, 200]

def directives(cache_control):
    return {k.strip(): v for k, _, v in (part.partition("=") for part in cache_control.split(","))}

def fetch(name, now, cache):                         # → (판정, 전송된 본문 kB)
    control, size, changed_at = RESOURCES[name]
    d = directives(control)
    etag = "v2" if changed_at is not None and now >= changed_at else "v1"
    entry = cache.get(name)
    if entry and "no-cache" not in d and now - entry["stored"] < int(d.get("max-age", 0)):
        return "캐시(신선)", 0                       # 네트워크를 쓰지 않는다
    if entry and entry["etag"] == etag:              # If-None-Match 로 물었더니 바뀌지 않았다
        entry["stored"] = now
        return "재검증 304", 0
    if "no-store" not in d:
        cache[name] = {"etag": etag, "stored": now}
    return ("재검증 200" if entry else "새로 받음 200"), size

cache, table, sent = {}, {}, 0
print(f"\n{'자원':<13} {'Cache-Control':<28} " + "  ".join(f"t={t:<11}" for t in VISITS))
for name, (control, size, _) in RESOURCES.items():
    table[name] = [fetch(name, t, cache) for t in VISITS]
    sent += sum(kb for _, kb in table[name])
    print(f"{name:<14} {control:<28} " + "  ".join(f"{verdict:<13}" for verdict, _ in table[name]))
total = sum(size for _, size, _ in RESOURCES.values()) * len(VISITS)
requests = sum(verdict != "캐시(신선)" for row in table.values() for verdict, _ in row)
print(f"네트워크 요청 {requests}/{len(RESOURCES) * len(VISITS)}회, 전송한 본문 {sent}kB (캐시가 없으면 {total}kB)")

assert renders == [600, 500, 200]
assert [v for v, _ in table["app.3f9a.js"]] == ["새로 받음 200", "캐시(신선)", "캐시(신선)", "캐시(신선)"]
assert [v for v, _ in table["index.html"]] == ["새로 받음 200", "재검증 304", "재검증 304", "재검증 200"]
assert [v for v, _ in table["api/shows"]] == ["새로 받음 200", "캐시(신선)", "재검증 304", "재검증 200"]
assert (requests, sent, total) == (12, 184, 600)
print(f"PASS 첫 렌더링 600 → 500 → 200ms, 캐시로 본문 전송을 {total}kB 에서 {sent}kB 로 줄였다")
