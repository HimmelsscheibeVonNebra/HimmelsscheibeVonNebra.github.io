# 2주차 · HTML 토큰화 → DOM 트리 → 접근성 점검 (브라우저 파서와 접근성 검사 도구의 작은 모형)
import re

HTML = """<!DOCTYPE html>
<html><head><title>공연 일정</title></head>
<body><header><h1>공연 일정</h1><nav><a href="/shows">전체 공연</a></nav></header>
<main><h2>이번 주</h2><img src="poster.png"><p>레미제라블<br>저녁 7시</p>
<h4>예매 안내</h4><img src="map.png" alt="공연장 약도"><input type="text" id="q"></main></body></html>"""
VOID = {"br", "img", "input", "meta", "link", "hr"}            # 닫는 태그가 없는 빈 요소
TOKEN = re.compile(r'<!DOCTYPE[^>]*>|</([a-z0-9]+)>|<([a-z0-9]+)((?:\s+[a-z-]+="[^"]*")*)\s*>|([^<]+)')

def tokenize(html):
    for m in TOKEN.finditer(html):
        end, start, attrs, text = m.groups()
        if end:
            yield ("end", end, None)
        elif start:
            yield ("start", start, dict(re.findall(r'([a-z-]+)="([^"]*)"', attrs)))
        elif text and text.strip():
            yield ("text", text.strip(), None)

def build(tokens):                                   # 열린 요소의 스택으로 트리를 만든다
    root = {"tag": "#document", "attrs": {}, "children": []}
    stack = [root]
    for kind, value, attrs in tokens:
        if kind == "text":
            stack[-1]["children"].append(value)
        elif kind == "start":
            node = {"tag": value, "attrs": attrs, "children": []}
            stack[-1]["children"].append(node)
            if value not in VOID:
                stack.append(node)
        else:
            assert stack[-1]["tag"] == value, f"</{value}> 가 <{stack[-1]['tag']}> 를 닫으려 한다"
            stack.pop()
    assert len(stack) == 1, "닫지 않은 요소가 있다"
    return root

def walk(node, depth=0):                             # (깊이, 노드) 를 문서 순서로
    yield depth, node
    if isinstance(node, dict):
        for child in node["children"]:
            yield from walk(child, depth + 1)

def text_of(node):
    return node if isinstance(node, str) else "".join(text_of(c) for c in node["children"])

tokens = list(tokenize(HTML))
dom = build(tokens)
print(f"토큰 {len(tokens)}개 → DOM 트리")
for depth, node in walk(dom):
    print("  " * depth + (f'"{node}"' if isinstance(node, str) else node["tag"]))

elements = [n for _, n in walk(dom) if isinstance(n, dict) and n["tag"] != "#document"]
headings = [(int(n["tag"][1]), text_of(n)) for n in elements if re.fullmatch(r"h[1-6]", n["tag"])]
problems = []
if "lang" not in elements[0]["attrs"]:
    problems.append("html 요소에 lang 속성이 없다")
problems += [f'img {n["attrs"]["src"]} 에 alt 가 없다' for n in elements if n["tag"] == "img" and "alt" not in n["attrs"]]
problems += [f"제목 단계가 h{a} 에서 h{b} 로 건너뛴다" for (a, _), (b, _) in zip(headings, headings[1:]) if b > a + 1]
labelled = {n["attrs"].get("for") for n in elements if n["tag"] == "label"}
problems += [f'input #{n["attrs"].get("id")} 에 연결된 label 이 없다' for n in elements
             if n["tag"] == "input" and n["attrs"].get("id") not in labelled]
print("\n문서 개요:", headings)
print("랜드마크:", [n["tag"] for n in elements if n["tag"] in ("header", "nav", "main", "footer", "aside")])
print("접근성 점검:")
for p in problems:
    print("  -", p)

assert len(tokens) == 35 and len(elements) == 16
assert headings == [(1, "공연 일정"), (2, "이번 주"), (4, "예매 안내")]
assert len(problems) == 4
print(f"PASS 요소 {len(elements)}개의 트리를 만들고 접근성 문제 {len(problems)}건을 찾았다")
