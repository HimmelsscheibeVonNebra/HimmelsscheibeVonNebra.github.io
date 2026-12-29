#!/usr/bin/env python3
"""과목 원고(Markdown) → courses/<slug>/ 의 HTML.

    python tools/build_course.py <원고 폴더> <slug>

원고 폴더:  README.md (강의계획서) + weekNN/{session1_theory.md, session2_lab.md, lab.py}
session1_theory.md 첫 줄에 개념 그림을 적는다:
    <!-- concept: 라벨 = 값 | 라벨 = 값 | 라벨 = 값 :: 그림 설명 한 문장 -->
필요한 것: pip install markdown pillow, 한글 글꼴(나눔고딕 또는 맑은 고딕)
"""
import html
import re
import shutil
import sys
from pathlib import Path

import markdown
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ORG = "HimmelsscheibeVonNebra"
FONTS = [
    (Path.home() / ".local/share/fonts/NanumGothic-Bold.ttf", Path.home() / ".local/share/fonts/NanumGothic-Regular.ttf"),
    (Path("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"), Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf")),
    (Path("/usr/share/fonts/hamonikr-system/malgunbd.ttf"), Path("/usr/share/fonts/hamonikr-system/malgun.ttf")),
]


def md_to_html(text):
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    body = re.sub(r'href="([^"#:]*?)README\.md"', lambda m: f'href="{m.group(1) or "./"}"', body)
    body = re.sub(r'href="([^":]+?)\.md(#[^"]*)?"', lambda m: f'href="{m.group(1)}.html{m.group(2) or ""}"', body)
    body = body.replace("<table>", '<div class="table-wrap" tabindex="0" role="region" aria-label="표"><table>').replace("</table>", "</table></div>")
    return body


def title_of(text):
    m = re.search(r"^# (.+)$", text, re.M)
    if not m:
        raise SystemExit("제목(# …)이 없는 원고가 있다")
    return m.group(1).strip()


def page(title, nav, body):
    links = "".join(nav)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {ORG}</title>
<link rel="stylesheet" href="/courses/course.css">
</head>
<body>
<header class="site-header"><nav aria-label="과목 탐색"><a href="/#courses">과목 목록</a>{links}</nav></header>
<main>
{body}
</main>
</body>
</html>
"""


def before_first_h2(body, insert):
    i = body.find("<h2")
    return body + insert if i < 0 else body[:i] + insert + body[i:]


def fit(draw, text, fonts, width):
    for f in fonts:
        if draw.textlength(text, font=f) <= width:
            return f
    return fonts[-1]


def draw_concept(items, out):
    bold, regular = next(((b, r) for b, r in FONTS if b.exists() and r.exists()), (None, None))
    if not bold:
        raise SystemExit("한글 글꼴을 찾지 못했다 (FONTS 목록을 고칠 것)")
    scale = 2
    W, H = 960 * scale, 264 * scale
    img = Image.new("RGB", (W, H), "#edf1fb")
    d = ImageDraw.Draw(img)
    n = len(items)
    gap, margin = 76 * scale, 28 * scale
    bw = (W - 2 * margin - (n - 1) * gap) // n
    top, bottom = 56 * scale, 208 * scale
    ink = "#3b4a7a"
    heads = [ImageFont.truetype(str(bold), s * scale) for s in (27, 23, 20, 17)]
    vals = [ImageFont.truetype(str(regular), s * scale) for s in (22, 19, 16, 14, 12)]
    for k, (label, value) in enumerate(items):
        # 나눔고딕에 없는 수학 빼기 기호(U+2212)는 그림에서만 하이픈으로 그린다
        label, value = label.replace("−", "-"), value.replace("−", "-")
        x = margin + k * (bw + gap)
        d.rounded_rectangle([x, top, x + bw, bottom], radius=22 * scale, fill="#ffffff", outline="#bcc7e6", width=2 * scale)
        f = fit(d, label, heads, bw - 36 * scale)
        d.text((x + bw / 2, top + 50 * scale), label, font=f, fill=ink, anchor="mm")
        f = fit(d, value, vals, bw - 32 * scale)
        d.text((x + bw / 2, top + 102 * scale), value, font=f, fill=ink, anchor="mm")
        if k < n - 1:
            y = (top + bottom) // 2
            x0, x1 = x + bw + 14 * scale, x + bw + gap - 14 * scale
            d.line([x0, y, x1 - 8 * scale, y], fill=ink, width=4 * scale)
            d.polygon([(x1, y), (x1 - 14 * scale, y - 8 * scale), (x1 - 14 * scale, y + 8 * scale)], fill=ink)
    img.resize((960, 264), Image.LANCZOS).save(out, optimize=True)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, slug = Path(sys.argv[1]).resolve(), sys.argv[2]
    out = ROOT / "courses" / slug
    readme = (src / "README.md").read_text(encoding="utf-8")
    course = title_of(readme)
    weeks = sorted(p for p in src.glob("week[0-9][0-9]") if p.is_dir())
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    body = md_to_html(readme)
    body = body.replace('aria-label="표"', 'aria-label="주차별 강의 자료"')
    def add_run(m):
        n = int(m.group(1))
        return (f'<a href="week{m.group(1)}/session2_lab.html" aria-label="{n}주차 실습">{m.group(2)}</a>'
                f' · <a href="week{m.group(1)}/session2_lab.html#run-lab" aria-label="{n}주차 실습 실행">실행</a>')
    body = re.sub(r'<a href="week(\d\d)/session2_lab\.html">(.*?)</a>', add_run, body)
    (out / "index.html").write_text(page(course, [], body), encoding="utf-8")

    course_link = f'<a href="../">{html.escape(course)}</a>'
    for w in weeks:
        o = out / w.name
        o.mkdir()
        theory = (w / "session1_theory.md").read_text(encoding="utf-8")
        figure = ""
        m = re.match(r"\s*<!--\s*concept:(.*?)::(.*?)-->\s*", theory, re.S)
        if m:
            items = [tuple(s.strip() for s in part.split("=", 1)) for part in m.group(1).split("|")]
            if not (2 <= len(items) <= 4) or any(len(i) != 2 for i in items):
                raise SystemExit(f"{w.name}: concept 줄 형식 오류")
            caption = m.group(2).strip()
            draw_concept(items, o / "concept.png")
            alt = " · ".join(f"{a} — {b}" for a, b in items)
            figure = (f'<figure class="concept"><img src="concept.png" width="960" height="264" alt="{html.escape(alt)}">'
                      f"<figcaption>{html.escape(caption)}</figcaption></figure>\n")
            theory = theory[m.end():]
        tb = before_first_h2(md_to_html(theory), figure)
        (o / "session1_theory.html").write_text(
            page(title_of(theory), [course_link, '<a href="session2_lab.html">이 주차 실습</a>'], tb), encoding="utf-8")

        lab = (w / "session2_lab.md").read_text(encoding="utf-8")
        shutil.copy(w / "lab.py", o / "lab.py")
        console = """<section class="lab-console" id="run-lab" aria-labelledby="lab-console-title" data-lab-source="lab.py" data-runner="python">
<h2 id="lab-console-title">브라우저 실습</h2>
<p>브라우저의 Python에서 이 주차 예제를 실행합니다.</p>
<div class="lab-controls">
<button type="button" data-run>▶ 실습 실행</button>
<button type="button" data-stop disabled>중지</button>
<span role="status">실행 대기</span>
</div>
<pre tabindex="0" aria-label="실습 실행 결과"></pre>
<noscript><p>브라우저에서 코드를 실행하려면 JavaScript를 켜야 합니다.</p></noscript>
</section>
<script type="module" src="/courses/lab-runner.js?v=2"></script>

"""
        lb = before_first_h2(md_to_html(lab), console)
        lb = lb.replace('<pre><code class="language-sh">', '<p class="local-run">로컬에서 다시 실행하는 명령</p>\n<pre><code class="language-sh">')
        nav = [course_link, '<a href="session1_theory.html">이 주차 교안</a>',
               '<a class="download" href="lab.py" download>실습 코드 다운로드 (lab.py)</a>']
        (o / "session2_lab.html").write_text(page(title_of(lab), nav, lb), encoding="utf-8")
    print(f"{course}: {len(weeks)}주 → {out}")


if __name__ == "__main__":
    main()
