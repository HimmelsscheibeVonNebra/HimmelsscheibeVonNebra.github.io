# 11주차 · SPA 라우터(경로 → 화면)와 번들러(모듈 그래프 → 실행 순서) 의 모형
ROUTES = ["/", "/shows", "/shows/:id", "/shows/new", "/shows/:id/seats/:seat", "/about", "*"]

def rank(pattern):                                   # 고정 조각이 많은 경로가 먼저, * 는 맨 마지막
    return (pattern == "*", [seg.startswith(":") for seg in pattern.split("/")])

def match(path):                                     # 경로 → (패턴, 파라미터)
    segments = path.split("?")[0].rstrip("/").split("/") if path != "/" else ["", ""]
    for pattern in sorted(ROUTES, key=rank):
        parts = pattern.split("/")
        if pattern == "*":
            return pattern, {}
        if len(parts) == len(segments) and all(p == s or p.startswith(":") for p, s in zip(parts, segments)):
            return pattern, {p[1:]: s for p, s in zip(parts, segments) if p.startswith(":")}

class History:                                       # history.pushState / back / forward 의 모형
    def __init__(self, path):
        self.entries, self.index = [path], 0

    def push(self, path):                            # 새 항목을 넣으면 '앞으로' 항목은 버려진다
        self.entries = self.entries[: self.index + 1] + [path]
        self.index += 1

    def go(self, delta):                             # 범위를 벗어나면 아무 일도 없다
        if 0 <= self.index + delta < len(self.entries):
            self.index += delta
        return self.entries[self.index]

print(f"{'경로':<24} {'패턴':<24} 파라미터")
PATHS = ["/", "/shows", "/shows/new", "/shows/42", "/shows/42/seats/A7", "/shows/42?tab=cast", "/login"]
table = {path: match(path) for path in PATHS}
for path, (pattern, params) in table.items():
    print(f"{path:<26} {pattern:<26} {params}")

history = History("/")
for path in ("/shows", "/shows/42", "/shows/42/seats/A7"):
    history.push(path)
back = [history.go(-1), history.go(-1)]
history.push("/about")
print(f"\n뒤로 두 번 → {back}, 그다음 /about 으로 이동 → 기록 {history.entries}")
print(f"앞으로 → {history.go(+1)} (앞으로 갈 항목이 없다)")

# 모듈 그래프: 파일 → (import 하는 파일들, 크기 kB)
MODULES = {
    "main.js": (["router.js", "api.js"], 2), "router.js": (["views/list.js", "views/detail.js"], 3),
    "views/list.js": (["api.js", "util/format.js"], 4), "views/detail.js": (["api.js", "util/format.js"], 5),
    "api.js": (["util/http.js"], 2), "util/http.js": ([], 1), "util/format.js": ([], 1), "legacy/old-chart.js": (["util/format.js"], 40),
}

def bundle_order(entry, graph):                      # 깊이 우선으로 의존하는 모듈을 먼저 넣는다
    order, visiting = [], []
    def visit(name):
        if name in order:
            return
        if name in visiting:
            raise ValueError("순환 의존: " + " → ".join(visiting[visiting.index(name):] + [name]))
        visiting.append(name)
        for dep in graph[name][0]:
            visit(dep)
        visiting.pop()
        order.append(name)
    visit(entry)
    return order

order = bundle_order("main.js", MODULES)
print("\n번들 순서:")
for k, name in enumerate(order, 1):
    print(f"  {k}. {name:<16} {MODULES[name][1]}kB  ← import {MODULES[name][0] or '없음'}")
size = sum(MODULES[name][1] for name in order)
unused = [name for name in MODULES if name not in order]
print(f"번들 {size}kB, 진입점에서 닿지 않아 빠진 모듈 {unused}")
cyclic = dict(MODULES, **{"util/http.js": (["api.js"], 1)})
try:
    bundle_order("main.js", cyclic)
except ValueError as error:
    cycle = str(error)
    print(cycle)

assert table["/shows/new"] == ("/shows/new", {}) and table["/shows/42"] == ("/shows/:id", {"id": "42"})
assert table["/shows/42/seats/A7"][1] == {"id": "42", "seat": "A7"} and table["/login"][0] == "*"
assert history.entries == ["/", "/shows", "/about"] and back == ["/shows/42", "/shows"]
assert order[0] == "util/http.js" and order[-1] == "main.js" and size == 18 and unused == ["legacy/old-chart.js"]
assert cycle == "순환 의존: api.js → util/http.js → api.js"
print(f"PASS 경로 {len(PATHS)}개를 패턴에 맞췄고, 모듈 {len(order)}개를 의존 순서로 묶어 {size}kB")
