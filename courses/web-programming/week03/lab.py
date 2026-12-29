# 3주차 · 캐스케이드와 명시도, 박스 모델 — 한 요소에 선언 여러 개가 걸릴 때 이기는 값을 고르는 모형
import re

# 대상 요소: <body><nav class="menu"><a id="buy" class="btn primary">예매</a></nav></body>
ELEMENT = {"tag": "a", "id": "buy", "classes": {"btn", "primary"}}
ANCESTORS = [{"tag": "body", "id": "", "classes": set()}, {"tag": "nav", "id": "", "classes": {"menu"}}]
RULES = [                                            # (선택자, {속성: 값}) — 스타일시트에 적힌 순서
    ("a", {"color": "blue", "width": "auto"}),
    (".btn", {"color": "green", "padding": "8px", "border-width": "2px !important"}),
    ("nav a.btn", {"color": "purple"}),
    ("#buy", {"color": "red", "border-width": "1px"}),
    (".btn.primary", {"color": "orange", "width": "200px"}),
    ("footer a", {"color": "gray"}),
    (".menu .btn", {"padding": "12px"}),
]

def parts(compound):                                 # "a.btn#x" → (태그, id 목록, 클래스 목록)
    tag = re.match(r"[a-z][a-z0-9]*", compound)
    return (tag.group() if tag else "", re.findall(r"#([\w-]+)", compound), re.findall(r"\.([\w-]+)", compound))

def specificity(selector):                           # (id 수, 클래스 수, 태그 수)
    a = b = c = 0
    for compound in selector.split():
        tag, ids, classes = parts(compound)
        a, b, c = a + len(ids), b + len(classes), c + (1 if tag else 0)
    return (a, b, c)

def matches_compound(el, compound):
    tag, ids, classes = parts(compound)
    return (not tag or tag == el["tag"]) and all(i == el["id"] for i in ids) and set(classes) <= el["classes"]

def matches(selector, el, ancestors):                # 자손 결합자(공백)만 지원한다
    *outer, last = selector.split()
    if not matches_compound(el, last):
        return False
    pool = list(ancestors)
    for compound in reversed(outer):                 # 가까운 조상부터 거슬러 올라가며 찾는다
        while pool and not matches_compound(pool[-1], compound):
            pool.pop()
        if not pool:
            return False
        pool.pop()
    return True

candidates = {}
print(f"{'순서':<3} {'선택자':<14} {'명시도':<10} 일치")
for order, (selector, decls) in enumerate(RULES, 1):
    hit = matches(selector, ELEMENT, ANCESTORS)
    print(f"{order:<4} {selector:<16} {str(specificity(selector)):<12} {'O' if hit else 'X'}")
    for prop, value in decls.items() if hit else ():
        important = value.endswith("!important")
        key = (important, specificity(selector), order)          # 중요도 → 명시도 → 나중에 나온 것
        candidates.setdefault(prop, []).append((key, value.replace(" !important", ""), selector))

computed = {}
print("\n속성별 승자")
for prop, cands in candidates.items():
    key, value, selector = max(cands)
    computed[prop] = value
    print(f"  {prop:<13} = {value:<6} ← {selector:<13} (후보 {len(cands)}개)")

def box(width, padding, border, sizing):             # 테두리까지 포함한 폭과 내용 폭
    extra = 2 * padding + 2 * border
    return (width + extra, width) if sizing == "content-box" else (width, width - extra)

px = {p: int(v[:-2]) for p, v in computed.items() if v.endswith("px")}
print("\nbox-sizing     테두리 포함 폭  내용 폭")
for sizing in ("content-box", "border-box"):
    total, content = box(px["width"], px["padding"], px["border-width"], sizing)
    print(f"{sizing:<14} {total:>6}px       {content:>4}px")

assert specificity("nav a.btn") == (0, 1, 2) and specificity("#buy") == (1, 0, 0)
assert computed == {"color": "red", "width": "200px", "padding": "12px", "border-width": "2px"}
assert box(200, 12, 2, "content-box") == (228, 200) and box(200, 12, 2, "border-box") == (200, 172)
print("PASS color 는 #buy 의 red, border-width 는 !important 의 2px, 폭은 content-box 228px / border-box 200px")
