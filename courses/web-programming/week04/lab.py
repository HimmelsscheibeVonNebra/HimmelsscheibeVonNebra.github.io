# 4주차 · flexbox 주축 크기, grid 의 fr 트랙, 미디어 쿼리 — 배치 계산을 손으로 따라가는 모형
import re

def flex_sizes(container, items, gap=0):             # items: (flex-basis, flex-grow, flex-shrink)
    free = container - sum(b for b, _, _ in items) - gap * (len(items) - 1)
    if free >= 0:                                    # 남는 공간을 grow 비율로 나눠 준다
        total = sum(g for _, g, _ in items)
        return [b + (free * g / total if total else 0) for b, g, _ in items], free
    total = sum(b * s for b, _, s in items)          # 모자란 공간을 (basis × shrink) 비율로 덜어 낸다
    return [b + free * b * s / total for b, _, s in items], free

def grid_tracks(container, template, gap=0):         # "200px 1fr 2fr" → 트랙별 폭
    tracks = template.split()
    fixed = sum(int(t[:-2]) for t in tracks if t.endswith("px"))
    fr_total = sum(float(t[:-2]) for t in tracks if t.endswith("fr"))
    one_fr = (container - fixed - gap * (len(tracks) - 1)) / fr_total if fr_total else 0
    return [int(t[:-2]) if t.endswith("px") else float(t[:-2]) * one_fr for t in tracks]

def media_matches(query, width, height):             # 쉼표는 '또는', and 는 '그리고'
    def feature(text):
        name, value = re.fullmatch(r"\(\s*([a-z-]+)\s*:\s*(\w+)\s*\)", text.strip()).groups()
        if name == "min-width":
            return width >= int(value[:-2])
        if name == "max-width":
            return width <= int(value[:-2])
        if name == "orientation":
            return value == ("landscape" if width > height else "portrait")
        raise ValueError(name)
    return any(all(feature(f) for f in part.split(" and ")) for part in query.split(","))

print("flexbox: 컨테이너 640px, gap 20px, 항목 (basis, grow, shrink)")
ITEMS = [(100, 1, 1), (200, 2, 1), (100, 1, 1)]
grown, free = flex_sizes(640, ITEMS, gap=20)
print(f"  남는 공간 {free:+}px → 폭 {grown}")
shrunk, lack = flex_sizes(340, ITEMS, gap=20)
print(f"  컨테이너 340px: {lack:+}px → 폭 {shrunk}")
fixed, _ = flex_sizes(640, [(100, 0, 1), (200, 1, 1), (100, 0, 1)], gap=20)
print(f"  가운데만 grow 1 → 폭 {fixed}")

tracks = grid_tracks(840, "200px 1fr 2fr", gap=20)
print(f"\ngrid: 컨테이너 840px, 200px 1fr 2fr, gap 20px → 트랙 {tracks}")

# 모바일 우선: 기본 1열, 넓어질수록 뒤의 규칙이 앞의 값을 덮어쓴다
RULES = [("(min-width: 600px)", 2), ("(min-width: 900px) and (orientation: landscape)", 3)]
VIEWPORTS = [("휴대폰 세로", 360, 800), ("태블릿 세로", 768, 1024), ("태블릿 가로", 1024, 768), ("노트북", 1280, 720)]
print(f"\n{'화면':<8} {'크기':<10} 일치한 쿼리 수  열 수  카드 폭")
layout = {}
for name, w, h in VIEWPORTS:
    hits = [cols for query, cols in RULES if media_matches(query, w, h)]
    columns = hits[-1] if hits else 1
    card = grid_tracks(w, " ".join(["1fr"] * columns), gap=16)[0]
    layout[name] = (columns, card)
    print(f"{name:<7} {w}x{h:<6} {len(hits):^13} {columns:^6} {card:.0f}px")

assert grown == [150, 300, 150] and shrunk == [75, 150, 75] and fixed == [100, 400, 100]
assert tracks == [200, 200, 400]
assert [layout[n][0] for n, _, _ in VIEWPORTS] == [1, 2, 3, 3] and layout["노트북"][1] == 416
assert media_matches("(max-width: 599px), (orientation: landscape)", 1024, 768)
print("PASS flex 150/300/150 과 75/150/75, grid 200/200/400, 화면 네 종류의 열 수 1·2·3·3")
