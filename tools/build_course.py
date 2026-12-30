#!/usr/bin/env python3
"""과목 원고(Markdown) → courses/<slug>/ 의 HTML.

    python tools/build_course.py --all                 # tools/courses.json 의 모든 과목
    python tools/build_course.py <slug> [<slug> …]     # 목록에 있는 과목 몇 개
    python tools/build_course.py <원고 폴더> <slug>    # 목록에 없는 과목 (로고 글자는 slug 앞 두 자)

원고 폴더:  README.md (강의계획서) + weekNN/{session1_theory.md, session2_lab.md, lab.py}
형식은 tools/AUTHORING.md 에 있다. 주차 폴더의 다른 .py·.c 파일은 같은 가상 머신의 예제가 되고,
같은 이름의 .md(experiment-01.md ↔ experiment-01.py)는 그 예제의 안내가 된다.

페이지의 디자인은 "인공지능 개론"(introduction-of-artificial-intelligence)과 같다: courses/_site/css/style.css.
실습 페이지는 같은 도메인의 실습실(/python-language/, /c-language/)의 v86 게스트를 부팅해
그 주차의 파일을 ~/weekNN 에 넣는다: courses/_site/js/course-lab.js.

필요한 것: pip install markdown.  예제의 "실행 결과"는 이 스크립트가 실제로 실행해 얻는다.
tools/.build/manifest.json 에 주차별 머신·파일·명령을 남긴다 (tools/guest_test.mjs 가 읽는다).
"""
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent.parent
LECTURES = ROOT.parent
ORG = "HimmelsscheibeVonNebra"
PORTAL = "컴퓨터공학 강의·실습 안내"

# 실습 페이지가 부팅하는 게스트.  같은 도메인에 공개된 실습실의 이미지를 그대로 쓴다.
MACHINES = {
    "python": {
        "root": "/python-language/", "ready": "Lab -- ", "prompt": r"student@python-lab:[^\n]*\$ $",
        "termBar": "student@python-lab", "bootSeconds": "5–15",
        "about": 'Python Lab의 Linux 게스트(Python 3.14, <code>nano</code>)',
    },
    "c": {
        "root": "/c-language/", "ready": "C Lab -- ", "prompt": r"student@c-lab:[^\n]*\$ $",
        "termBar": "student@c-lab", "bootSeconds": "5–15",
        "about": 'C Lab의 Linux 게스트(GCC, <code>nano</code>)',
    },
}

esc = html.escape


# ------------------------------------------------------------------ Markdown

def md_inline(text):
    out = markdown.markdown(text.strip(), extensions=["sane_lists"])
    return re.sub(r"^<p>(.*)</p>$", r"\1", out.strip(), flags=re.S)


def fix_links(body, week_page):
    """원고의 .md 링크를 생성되는 페이지 주소로 바꾼다."""
    def repl(m):
        href = m.group(1)
        if re.match(r"[a-z]+:|#", href):
            return m.group(0)
        path, _, frag = href.partition("#")
        frag = "#" + frag if frag else ""
        if week_page and path == "README.md":
            return 'href="session2_lab.html#lab-guide"'
        if path.endswith("README.md"):
            return f'href="{path[:-len("README.md")] or "./"}{frag}"'
        m2 = re.fullmatch(r"((?:\.\./week\d\d/)?)(experiment-\d+|[\w-]+)\.md", path)
        if m2 and week_page and not m2.group(2).startswith("session"):
            return f'href="{m2.group(1)}session2_lab.html#ex={m2.group(2)}"'
        if path.endswith(".md"):
            return f'href="{path[:-3]}.html{frag}"'
        return m.group(0)
    return re.sub(r'href="([^"]+)"', repl, body)


def md_to_html(text, week_page=True):
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    return fix_links(body, week_page)


def title_of(text, where):
    m = re.search(r"^# (.+)$", text, re.M)
    if not m:
        raise SystemExit(f"{where}: 제목(# …)이 없다")
    return m.group(1).strip()


def split_doc(text):
    """(제목, 첫 ## 앞의 문단들, [(절 제목, 본문 Markdown)…])"""
    text = re.sub(r"\A\s*<!--.*?-->\s*", "", text, flags=re.S)
    lines = text.splitlines()
    title, intro, sections, cur, fence = None, [], [], None, False
    for line in lines:
        if line.startswith("```"):
            fence = not fence
        if not fence and title is None and line.startswith("# "):
            title = line[2:].strip()
            continue
        if not fence and line.startswith("## "):
            cur = [line[3:].strip(), []]
            sections.append(cur)
            continue
        (cur[1] if cur else intro).append(line)
    paras = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(intro)) if p.strip()]
    return title, paras, [(t, "\n".join(b).strip()) for t, b in sections]


LINK = r"\[[^\]]*\]\([^)]*\)"


def is_nav(para):
    """링크와 화살표·가운뎃점뿐인 문단 (이전·다음 주차, 강의계획서)."""
    return "[" in para and not re.sub(LINK, "", para).strip(" ·←→|-\n")


def is_session_line(para):
    return bool(re.fullmatch(rf"(이론|실습) \d시간 · {LINK}", para))


def drop_nav(body):
    paras = re.split(r"\n\s*\n", body.strip())
    while paras and is_nav(paras[-1].strip()):
        paras.pop()
    return "\n\n".join(paras)


def short_title(title):
    """'3주차 실습 · 주제' → '주제'"""
    return re.sub(r"^\d+주차(\s*(실습|실험))?\s*[·:]\s*", "", title).strip()


# ------------------------------------------------------------------ 공통 조각

def icon(logo):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='7' fill='#2b2870'/>"
           f"<text x='16' y='22' text-anchor='middle' font-family='monospace' font-size='15' font-weight='700' fill='#ffb547'>{logo}</text></svg>")
    return "data:image/svg+xml," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


def head(course, root, title, extra=""):
    return f"""<!DOCTYPE html>
<html lang="ko" data-lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(course['title'])} — {len(course['weeks'])}주 교안과 브라우저 가상 머신(v86) 실습.">
  <link rel="icon" href="{icon(course['logo'])}">
  <link rel="stylesheet" href="{root}../_site/css/style.css">{extra}
</head>"""


def topbar(course, root, week=None, kind=None):
    menu = ""
    for w in course["weeks"]:
        cur = ' aria-current="page"' if w is week else ""
        menu += (f'          <li><a href="{root}{w["dir"]}/session1_theory.html"{cur}>'
                 f'<span class="toc-num">{w["n"]:02d}</span><span>{esc(w["title"])}</span></a></li>\n')
    if week:
        summary = f'<span class="toc-num">{week["n"]:02d}</span><span>{esc(week["title"])}</span>'
        nav = (f'        <a href="session1_theory.html"{" aria-current=\"page\"" if kind == "theory" else ""}>교안</a>\n'
               f'        <a href="session2_lab.html"{" aria-current=\"page\"" if kind == "lab" else ""}>실습</a>\n'
               f'        <a href="{root}#weeks">전체 주차</a>\n')
    else:
        summary = "<span>목차</span>"
        nav = ('        <a href="#syllabus">강의계획</a>\n'
               '        <a href="#weeks">주차별 강의</a>\n')
    return f"""  <div class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="{root or './'}"><span class="logo" aria-hidden="true">{esc(course['logo'])}</span><span>{esc(course['title'])}</span></a>
      <details class="toc">
        <summary>{summary}<span class="toc-caret" aria-hidden="true">▾</span></summary>
        <ol class="toc-menu">
{menu}        </ol>
      </details>
      <nav class="chapnav" aria-label="바로가기">
{nav}      </nav>
      <a class="portal-link" href="/#courses">전체 과목</a>
    </div>
  </div>"""


def footer(course):
    return f"""  <footer class="site-foot">
    {esc(course['title'])} · <a href="/">{PORTAL}</a> · <a href="https://github.com/{ORG}">GitHub</a>
  </footer>"""


def pager(course, week, page):
    i = course["weeks"].index(week)
    prev = course["weeks"][i - 1] if i else None
    nxt = course["weeks"][i + 1] if i + 1 < len(course["weeks"]) else None
    a = f'<a href="../{prev["dir"]}/{page}" title="{esc(prev["title"])}">← {prev["n"]}주차</a>' if prev else ""
    b = f'<a href="../{nxt["dir"]}/{page}" title="{esc(nxt["title"])}">{nxt["n"]}주차 →</a>' if nxt else ""
    return f'<nav class="pager" aria-label="이전·다음 주차">{a}{b}</nav>'


def code_block(src):
    lines = src.replace("\r", "").rstrip("\n").split("\n")
    return '<pre class="code"><code>' + "\n".join(f'<span class="ln">{esc(l, quote=False) or " "}</span>' for l in lines) + "</code></pre>"


def wrap_tables(body):
    return body.replace("<table>", '<div class="table-wrap" tabindex="0" role="region" aria-label="표"><table>').replace("</table>", "</table></div>")


def number_headings(body, items):
    """h2·h3 에 id 를 주고 목차 항목을 모은다."""
    count, seen = [0], set()

    def repl(m):
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        hid = base = slugify_unicode(text, "-") or "sec"      # 원고의 #판서-예제 같은 링크가 맞도록 제목에서 만든다
        while hid in seen:
            count[0] += 1
            hid = f"{base}-{count[0]}"
        seen.add(hid)
        items.append((m.group(1), hid, text))
        return f'<{m.group(1)} id="{hid}">{m.group(2)}</{m.group(1)}>'
    return re.sub(r"<(h[23])>(.*?)</\1>", repl, body, flags=re.S)


def toc_card(items, extra=""):
    out, sub = "", ""
    tops = []
    for tag, hid, text in items:
        if tag == "h3" and tops:
            tops[-1][2].append((hid, text))
        else:
            tops.append((hid, text, []))
    for hid, text, subs in tops:
        sub = "<ul>" + "".join(f'<li><a href="#{h}">{esc(t)}</a></li>' for h, t in subs) + "</ul>" if subs else ""
        out += f'<li><a href="#{hid}">{esc(text)}</a>{sub}</li>'
    return f"""
      <section class="card chapter-toc">
        <h2>이 주차의 목차</h2>
        <nav aria-label="목차"><ul>{out}{extra}</ul></nav>
      </section>"""


# ------------------------------------------------------------------ 예제 실행

def run_example(path):
    """원본 예제를 실제로 실행한 출력 (실패하면 None)."""
    try:
        if path.suffix == ".py":
            r = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True, timeout=30, cwd=tempfile.gettempdir())
        elif path.suffix == ".c":
            with tempfile.TemporaryDirectory() as d:
                exe = Path(d) / "a.out"
                c = subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", str(path), "-o", str(exe), "-lm"], capture_output=True, text=True, timeout=60)
                if c.returncode:
                    return None
                r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=30, cwd=d)
        else:
            return None
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0 or not r.stdout.strip():
        print(f"  경고: {path} 실행 실패 (종료 상태 {r.returncode}) — 실행 결과를 싣지 않는다", file=sys.stderr)
        return None
    return r.stdout


def head_comment(path):
    """소스 맨 앞의 주석 → 예제 설명."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if path.suffix == ".py" and s.startswith("#"):
            out.append(s.lstrip("#").strip())
        elif path.suffix == ".c" and s.startswith("//"):
            out.append(s.lstrip("/").strip())
        else:
            break
    out = [x for x in out if x]
    if not out:
        return ""
    first = out[0] if out[0].endswith((".", "다", ":")) or len(out) == 1 else out[0] + "."
    return " ".join([first] + out[1:])


def default_steps(name, output):
    if name.endswith(".c"):
        exe = name[:-2]
        return [
            {"cmd": f"gcc -std=c11 -Wall -Wextra {name} -o {exe} && ./{exe}", "note": "컴파일하고 실행한다. 출력을 예측과 비교한다."},
            {"cmd": f"nano {name}", "note": "값을 바꾼다. 저장은 Ctrl+O, Enter, 나가기는 Ctrl+X. 그다음 위의 ▶ 로 다시 실행한다."},
            {"cmd": f"cp /mnt/host/{name} .", "note": "원본 코드로 되돌린다."},
        ]
    passed = bool(output) and output.rstrip().splitlines()[-1].startswith("PASS")
    first = ("예제를 실행한다. 마지막 줄이 PASS 로 시작하면 모든 검사(assert)를 통과한 것이다."
             if passed else "예제를 실행하고 출력을 예측과 비교한다.")
    return [
        {"cmd": f"python3 {name}", "note": first},
        {"cmd": f"nano {name}", "note": "값을 바꾼다. 저장은 Ctrl+O, Enter, 나가기는 Ctrl+X. 그다음 위의 ▶ 로 다시 실행한다."},
        {"cmd": f"cp /mnt/host/{name} .", "note": "원본 코드로 되돌린다."},
    ]


# ------------------------------------------------------------------ 원고 읽기

def load_course(src, slug, logo, overrides):
    readme = (src / "README.md").read_text(encoding="utf-8")
    course = {"slug": slug, "logo": logo, "src": src, "title": title_of(readme, src / "README.md"), "readme": readme, "weeks": []}
    dirs = sorted(p for p in src.glob("week[0-9][0-9]") if p.is_dir())
    if not dirs:
        raise SystemExit(f"{src}: weekNN 폴더가 없다")
    for d in dirs:
        n = int(d.name[4:])
        theory = (d / "session1_theory.md").read_text(encoding="utf-8")
        lab = (d / "session2_lab.md").read_text(encoding="utf-8")
        w = {"n": n, "dir": d.name, "path": d, "theory": theory, "lab": lab,
             "title": short_title(title_of(theory, d / "session1_theory.md")),
             "lab_title": short_title(title_of(lab, d / "session2_lab.md"))}
        m = re.match(r"\s*<!--\s*concept:(.*)\s::(.*?)-->", theory, re.S)
        w["concept"] = None
        if m:
            items = [tuple(s.strip() for s in (part.split("=", 1) + [""])[:2]) for part in m.group(1).split("|")]
            if not (2 <= len(items) <= 4) or any(not i[0] for i in items):
                raise SystemExit(f"{d.name}: concept 줄 형식 오류")
            w["concept"] = (items, m.group(2).strip())

        over = (overrides or {}).get(d.name, {})
        over_ex = {e["file"]: e for e in over.get("examples", [])}
        files = sorted((p for p in d.iterdir() if p.suffix in (".py", ".c")), key=lambda p: (p.name not in over_ex, p.name != "lab.py", p.name))  # courses.json 에 적은 예제가 먼저
        w["examples"] = []
        for p in files:
            o = over_ex.get(p.name, {})
            output = run_example(p) if o.get("output", True) else None
            guide = d / (p.stem + ".md")
            ex = {"name": p.stem, "file": p.name, "source": p.read_text(encoding="utf-8"), "output": output,
                  "summary": head_comment(p), "steps": o.get("steps") or default_steps(p.name, output), "guide": None}
            if guide.exists() and not guide.name.startswith(("session", "README")):
                gt, gp, gs = split_doc(guide.read_text(encoding="utf-8"))
                ex["guide"] = (short_title(gt or p.stem), gp, [(t, drop_nav(b)) for t, b in gs if t not in ("실행 코드", "기본 출력")])
            w["examples"].append(ex)
        w["machine"] = "c" if any(e["file"].endswith(".c") for e in w["examples"]) else "python"
        w["extras"] = sorted(p for p in d.glob("*.md") if not p.name.startswith("session") and not (d / (p.stem + ".py")).exists())
        w["assets"] = sorted(p for p in d.iterdir() if p.is_file() and p.suffix != ".md")
        course["weeks"].append(w)
    if [w["n"] for w in course["weeks"]] != list(range(1, len(dirs) + 1)):
        raise SystemExit(f"{src}: 주차 폴더 번호가 1부터 연속이 아니다")
    return course


def syllabus_parts(course):
    """README → (첫 문단, 표 앞 Markdown, {주차: [(머리글, 칸)…]}, 표 뒤 Markdown)."""
    lines = re.sub(r"^# .+\n", "", course["readme"], count=1, flags=re.M).splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"\|\s*주차\s*\|", l)), None)
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    rows = {}
    if start is None:
        return "\n".join(lines), rows, ""
    header = cells(lines[start])
    end = start + 2
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        c = cells(lines[end])
        if c and c[0].isdigit():
            rows[int(c[0])] = list(zip(header[2:], c[2:]))
        end += 1
    return "\n".join(lines[:start]).strip(), rows, "\n".join(lines[end:]).strip()


# ------------------------------------------------------------------ 과목 첫 화면

def home_page(course):
    before, rows, after = syllabus_parts(course)
    weeks = course["weeks"]
    examples = sum(len(w["examples"]) for w in weeks)
    lead = ""
    m = re.search(r"^## .+\n+((?:(?!\n\n|^#).+\n?)+)", before, re.M)
    if m:
        lead = md_inline(m.group(1))
        lead = re.sub(r"<a [^>]*>(.*?)</a>", r"\1", lead)

    first = weeks[0]
    term = ""
    ex0 = next((e for w in weeks for e in w["examples"] if e["output"] and e["file"].endswith(".py")), None)
    if ex0:
        w0 = next(w for w in weeks if ex0 in w["examples"])
        out = [l if len(l) <= 62 else l[:61] + "…" for l in ex0["output"].rstrip().splitlines()]
        if len(out) > 9:
            out = out[:3] + ["…"] + out[-5:]
        term = f"""
    <div class="hero-term" aria-hidden="true">
      <div class="term-bar"><span class="dots"><i></i><i></i><i></i></span><span>student@python-lab: ~/{w0['dir']}</span></div>
      <pre><span class="p">$</span> python3 {esc(ex0['file'])}
{esc(chr(10).join(out), quote=False)}
<span class="p">$</span> <span class="cursor"> </span></pre>
    </div>"""

    cards = ""
    for w in weeks:
        cells = rows.get(w["n"], [])
        summary = f'<p class="ch-sum">{fix_links(md_inline(cells[0][1]), False)}</p>' if cells else ""
        topics = "".join(f"<li><strong>{esc(h)}</strong> — {fix_links(md_inline(c), False)}</li>" for h, c in cells[1:] if c)
        cards += f"""      <article class="chapter-card" id="w{w['n']:02d}">
        <a class="chapter-card-head" href="{w['dir']}/session1_theory.html">
          <span class="ch-num">{w['n']:02d}</span>
          <span class="ch-name"><span>{esc(w['title'])}</span><small>{w['n']}주차 · 교안 · 실습 {len(w['examples'])}개</small></span>
          <span class="ch-go" aria-hidden="true">→</span>
        </a>
        {summary}
        <ul class="ch-topics">{topics}</ul>
        <p class="ch-foot"><span><a href="{w['dir']}/session1_theory.html">교안</a> · <a href="{w['dir']}/session2_lab.html">실습 교안</a> · <a href="{w['dir']}/session2_lab.html#run-lab" aria-label="{w['n']}주차 실습 실행">▶ 가상 머신</a></span><span class="badge ready">v86</span></p>
      </article>
"""
    after_html = f"""
  <section class="part" id="more">
    <article class="notes">{wrap_tables(md_to_html(after, False))}</article>
  </section>""" if after else ""

    return f"""{head(course, "", course['title'])}
<body>
{topbar(course, "")}
  <div class="page">
  <header class="hero">
    <div class="hero-text">
      <p class="eyebrow">컴퓨터공학 강의 · {len(weeks)}주 · 이론 2시간 + 실습 2시간</p>
      <h1>{esc(course['title'])}</h1>
      <p class="lead">{lead}</p>
      <div class="hero-actions">
        <a class="btn primary" href="{first['dir']}/session1_theory.html">1주차부터 시작하기</a>
        <a class="btn" href="#weeks">주차 보기</a>
        <a class="btn" href="#syllabus">강의계획</a>
      </div>
      <p class="hero-stats">{len(weeks)}주 · 교안 {len(weeks) * 2}편 · 실습 예제 {examples}개 · 브라우저 안 Linux 가상 머신(v86)에서 실행</p>
    </div>{term}
  </header>

  <section class="howto" aria-label="사용법">
    <ol>
      <li><span class="n">1</span><div><strong>교안 읽기</strong><p>주차마다 학습 목표, 두 교시 분량의 이론, 구체적인 값이 들어간 판서 예제가 있습니다.</p></div></li>
      <li><span class="n">2</span><div><strong>가상 머신에서 실행하기</strong><p>실습 페이지를 열면 브라우저 안에서 Linux가 부팅됩니다. ▶ 버튼을 누르면 그 주차의 예제가 터미널에서 실행됩니다.</p></div></li>
      <li><span class="n">3</span><div><strong>값을 바꿔 확인하기</strong><p>터미널의 <code>nano</code>로 코드를 고쳐 다시 실행하고, 손으로 계산한 값과 비교해 과제를 풉니다.</p></div></li>
    </ol>
    <p class="tip">설치할 것이 없습니다. 가상 머신의 상태는 브라우저 메모리에만 있어서 새로고침하면 처음으로 돌아갑니다. 고친 파일은 <code>cp 파일 /mnt/host/</code> 뒤 "받기"로 내려받을 수 있습니다.</p>
  </section>

  <section class="part" id="syllabus">
    <div class="part-head"><span class="part-num">강의계획서</span><h2>{esc(course['title'])}</h2></div>
    <article class="notes">{wrap_tables(md_to_html(before, False))}</article>
  </section>

  <main class="list">
  <section class="part" id="weeks">
    <div class="part-head"><span class="part-num">{len(weeks)}주</span><h2>주차별 강의</h2></div>
    <p class="lead">카드의 제목은 그 주의 이론 교안으로, "▶ 가상 머신"은 실습 페이지의 터미널로 갑니다.</p>
    <div class="chapter-grid">
{cards}    </div>
  </section>
  </main>{after_html}
{footer(course)}
  </div>
</body>
</html>
"""


# ------------------------------------------------------------------ 이론 교안

def concept_figure(concept):
    if not concept:
        return ""
    items, caption = concept
    boxes = '<span class="flow-arrow" aria-hidden="true">→</span>'.join(
        f'<div class="flow-box"><strong>{esc(a)}</strong>{f"<span>{esc(b)}</span>" if b else ""}</div>' for a, b in items)
    return f"""
    <figure class="note-figure concept-flow">
      <div class="flow">{boxes}</div>
      {f"<figcaption>{esc(caption)}</figcaption>" if caption else ""}
    </figure>"""


FIG_TEXT = {
    "plan": ("수업 지도", "이 주차의 진행 순서입니다. 이론 두 교시와 판서 예제를 마친 뒤 실습 페이지에서 같은 값을 실행해 확인합니다."),
    "code": ("호출 그래프", "{file} 의 함수와 함수 사이의 호출 관계입니다. 화살표는 부르는 쪽에서 불리는 쪽으로 갑니다."),
    "run": ("실행 결과", "{file} 원본을 그대로 실행한 출력입니다. 값을 바꿔 다시 실행한 결과와 비교합니다."),
}


def week_figure(w, name):
    """주차 폴더의 fig-<name>.png 를 싣는 <figure>. 그림이 없으면 빈 문자열."""
    f = (w.get("figs") or {}).get(name)
    if not f:
        return ""
    if name == "concept":
        items, caption = w["concept"]
        alt = " → ".join(f"{a} — {b}" if b else a for a, b in items)
    else:
        label, caption = FIG_TEXT[name]
        file = next((e["file"] for e in w["examples"] if e["file"].endswith((".py", ".c"))), "lab.py")
        caption = caption.format(file=file)
        alt = f"{label}: {w['title'] if name == 'plan' else file}"
    return f"""
    <figure class="note-figure fig-{name}">
      <img src="{esc(f)}" alt="{esc(alt)}" loading="lazy">
      {f"<figcaption>{esc(caption)}</figcaption>" if caption else ""}
    </figure>"""


def theory_page(course, w):
    _, paras, sections = split_doc(w["theory"])
    lead = "".join(f"<p>{md_inline(p)}</p>" for p in paras if not is_session_line(p) and not is_nav(p))
    lead = fix_links(lead, True)
    objectives = ""
    body_md = []
    for t, b in sections:
        if t == "학습 목표" and re.match(r"\s*[-*\d]", b):
            lis = "\n        ".join(f"<li>{md_inline(x)}</li>" for x in re.findall(r"^\s*(?:[-*]|\d+\.)\s+(.+)$", b, re.M))
            objectives = f"""
    <section class="objectives" aria-label="학습 목표">
      <h2 class="section-title">이 주차를 마치면 할 수 있는 것</h2>
      <ol>
        {lis}
      </ol>
    </section>"""
        else:
            body_md.append(f"## {t}\n\n{b}")
    items = []
    notes = number_headings(wrap_tables(md_to_html(drop_nav("\n\n".join(body_md)))), items)
    n_ex = len(w["examples"])
    downloads = " · ".join(f'<a href="{esc(e["file"])}" download>{esc(e["file"])}</a>' for e in w["examples"])
    side = f"""
      <section class="card">
        <h2>실습</h2>
        <a class="btn primary" href="session2_lab.html#run-lab">▶ 가상 머신에서 실습하기</a>
        <a class="btn" href="session2_lab.html#lab-notes">실습 교안 보기</a>
        <p>실습 페이지는 브라우저 안에서 Linux를 부팅하고 이 주차의 예제 {n_ex}개를 터미널에 넣어 줍니다. 판서 예제의 값을 먼저 손으로 구한 뒤 실행해 비교하세요.</p>
        {f'<p>실습 코드 받기: {downloads}</p>' if downloads else ''}
      </section>{toc_card(items)}"""
    title = f"{w['n']}주차 · {w['title']} · {course['title']}"
    pg = pager(course, w, "session1_theory.html")
    return f"""{head(course, "../", title)}
<body>
{topbar(course, "../", w, "theory")}
  <div class="page">
  <header class="page-head">
    <div class="page-head-top">
      <p class="eyebrow">{w['n']}주차 · 이론 2시간</p>
      {pg}
    </div>
    <h1>{esc(w['title'])}</h1>
    <div class="lead">{lead}</div>
  </header>
  <div class="chapter-layout">
    <div class="chapter-main">{objectives}
    <article class="notes">{week_figure(w, 'concept') or concept_figure(w['concept'])}{week_figure(w, 'plan')}
{notes}
    </article>
    </div>
    <aside class="chapter-side">{side}
    </aside>
  </div>
  <div class="page-head-top" style="margin-top:32px"><a class="btn primary" href="session2_lab.html#run-lab">이 주차 실습으로 →</a>{pg}</div>
{footer(course)}
  </div>
</body>
</html>
"""


# ------------------------------------------------------------------ 실습 페이지

def lab_page(course, w):
    mach = MACHINES[w["machine"]]
    _, paras, sections = split_doc(w["lab"])
    lead = "".join(f"<p>{md_inline(p)}</p>" for p in paras if not is_session_line(p))
    lead = fix_links(lead, True)
    items = []
    notes = number_headings(wrap_tables(md_to_html(drop_nav("\n\n".join(f"## {t}\n\n{b}" for t, b in sections)))), items)
    notes = notes.replace('<pre><code class="language-sh">', '<p class="local-run">내 컴퓨터에서 실행할 때의 명령</p>\n<pre><code class="language-sh">')
    guide = ""
    for p in w["extras"]:
        gt, gp, gs = split_doc(p.read_text(encoding="utf-8"))
        gbody = "\n\n".join(gp + [f"## {t}\n\n{b}" for t, b in gs])
        guide += f"""
    <article class="notes" id="lab-guide">
      <h2 class="notes-title">{esc(short_title(gt or '실습 안내'))}</h2>
{wrap_tables(md_to_html(drop_nav(gbody)))}
    </article>"""

    exs = w["examples"]
    picker = ""
    if len(exs) > 1:
        buttons = "".join(f'<button type="button" data-pick="{esc(e["name"])}" aria-pressed="{str(i == 0).lower()}">{esc(e["name"])}</button>'
                          for i, e in enumerate(exs))
        picker = f"""
      <nav class="ex-picker" aria-label="예제">
        <h2>예제</h2>
        <div class="ex-group"><div class="ex-buttons">{buttons}</div></div>
      </nav>"""
    panels, sources = "", ""
    for i, e in enumerate(exs):
        steps = ""
        for s in e["steps"]:
            cmd = esc(s["cmd"])
            steps += f"""
          <li>
            <div class="cmd"><button type="button" data-cmd="{cmd}" title="터미널에서 실행" aria-label="실행: {cmd}">▶</button><code>{cmd}</code></div>
            <p>{md_inline(s.get('note', ''))}</p>
          </li>"""
        about = f"<p>{esc(e['summary'])}</p>" if e["summary"] else ""
        if e["guide"]:
            gt, gp, gs = e["guide"]
            about = f"<p><strong>{esc(gt)}</strong></p>" + "".join(f"<p>{md_inline(p)}</p>" for p in gp)
            about += "".join(f"<h3>{esc(t)}</h3>{fix_links(md_to_html(b), True)}" for t, b in gs if b)
        hidden = "" if i == 0 else " hidden"
        panels += f"""
      <section class="ex-panel" data-ex="{esc(e['name'])}"{hidden}>
        <h2>{esc(e['file'])} <span class="muted">~/{w['dir']}</span></h2>
        {about}
        <h3>실행 순서</h3>
        <ol class="steps">{steps}
        </ol>
      </section>"""
        n = len(e["source"].rstrip("\n").split("\n"))
        out = f"""
      <details class="source output" open>
        <summary>실행 결과 <span class="muted">원본 코드 · {esc(e['steps'][0]['cmd'])}</span></summary>
        <pre class="output">{esc(e['output'].rstrip(chr(10)), quote=False)}</pre>
      </details>""" if e["output"] else ""
        sources += f"""
    <div class="ex-sources" data-ex="{esc(e['name'])}"{hidden}>
      <details class="source" open data-file="{esc(e['file'])}">
        <summary>{esc(e['file'])} <span class="muted src-lines">{n}줄</span><span class="src-edited" hidden>터미널에서 수정됨</span> <a class="src-download" href="{esc(e['file'])}" download>받기</a></summary>
        {code_block(e['source'])}
      </details>{out}
    </div>"""

    vm = {k: mach[k] for k in ("root", "ready", "prompt", "bootSeconds")}
    vm.update(dir=w["dir"], files=[e["file"] for e in exs])
    root = mach["root"]
    extra = f"""
  <link rel="stylesheet" href="{root}vendor/xterm/xterm.css">
  <script src="{root}vendor/xterm/xterm.js"></script>
  <script src="{root}build/libv86.js"></script>"""
    toc_extra = '<li><a href="#run-lab">가상 머신</a></li><li><a href="#sources">소스와 실행 결과</a></li>'
    lab_toc = "".join(f'<a href="#{hid}">{esc(t)}</a>' for tag, hid, t in items if tag == "h2")
    title = f"{w['n']}주차 실습 · {w['lab_title']} · {course['title']}"
    pg = pager(course, w, "session2_lab.html")
    return f"""{head(course, "../", title, extra)}
<body data-vm="{esc(json.dumps(vm, ensure_ascii=False))}">
{topbar(course, "../", w, "lab")}
  <div class="page">
  <header class="page-head">
    <div class="page-head-top">
      <p class="eyebrow">{w['n']}주차 · 실습 2시간 · 예제 {len(exs)}개</p>
      {pg}
    </div>
    <h1>{esc(w['lab_title'])}</h1>
    <div class="lead">{lead}<p><a href="session1_theory.html">← 이론 교안</a> <span class="muted">·</span> <a href="#sources">소스와 실행 결과 ↓</a> <span class="muted">·</span> <a href="#lab-notes">실습 교안 ↓</a></p></div>
  </header>
  <main id="run-lab">
    <section class="machine">
      <div class="toolbar">
        <button id="reset" type="button">재부팅</button>
        <label class="upload">파일 올리기<input id="upload" type="file" multiple hidden></label>
        <form id="download-form" class="download">
          <input id="download-name" type="text" placeholder="/mnt/host/파일 이름" aria-label="받을 파일 이름 (/mnt/host 안)" spellcheck="false" autocomplete="off">
          <button type="submit">받기</button>
        </form>
        <span id="status" role="status" data-state="booting">준비 중…</span>
      </div>
      <div class="term-window">
        <div class="term-bar" aria-hidden="true"><span class="dots"><i></i><i></i><i></i></span><span>{mach['termBar']}: ~/{w['dir']}</span></div>
        <div class="terminal-wrap"><div id="terminal"></div></div>
      </div>
      <div class="hint">이 페이지는 {mach['about']}를 브라우저 안의 v86 에뮬레이터로 부팅하고, 이 주차의 실습 파일을 <code>~/{w['dir']}</code>에 넣습니다. 원본은 <code>/mnt/host</code>에 남아 있습니다. 처음 열 때 이미지를 내려받느라 시간이 걸릴 수 있습니다.</div>
      <div class="hint">터미널에서 고친 파일은 아래 "소스"에 바로 반영됩니다. 새로고침하거나 재부팅하면 처음 상태로 돌아갑니다. 에뮬레이터는 실제 PC보다 느리고, 탭이 가려지면 멈춥니다.</div>
      <noscript><p class="callout">가상 머신을 쓰려면 JavaScript를 켜야 합니다. 아래 소스를 내려받아 실행할 수도 있습니다.</p></noscript>
    </section>
    <aside class="guide">{picker}{panels}
    </aside>
  </main>
  <section class="sources" id="sources">
    <h2>소스와 실행 결과</h2>{sources}
  </section>
  <article class="notes" id="lab-notes">
    <h2 class="notes-title">실습 교안</h2>
    <p class="lab-toc">{lab_toc}</p>{week_figure(w, 'code')}{week_figure(w, 'run')}
{notes}
  </article>{guide}
  <div class="page-head-top" style="margin-top:32px"><a class="btn" href="session1_theory.html">← 이론 교안</a>{pg}</div>
{footer(course)}
  </div>
  <script src="../../_site/js/course-lab.js"></script>
</body>
</html>
"""


def redirect_page(course, target, label):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="refresh" content="0; url={esc(target)}">
  <link rel="canonical" href="{esc(target)}">
  <title>{esc(label)} · {esc(course['title'])}</title>
</head>
<body><p><a href="{esc(target)}">{esc(label)}</a></p></body>
</html>
"""


# ------------------------------------------------------------------ 쓰기

def build(src, slug, logo, overrides=None):
    import figures
    course = load_course(src, slug, logo, overrides)
    out = ROOT / "courses" / slug
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "index.html").write_text(home_page(course), encoding="utf-8")
    manifest = []
    for w in course["weeks"]:
        o = out / w["dir"]
        o.mkdir()
        for p in w["assets"]:
            shutil.copy(p, o / p.name)
        w["figs"], fig_warnings = figures.week_figures(course, w, o)
        for msg in fig_warnings:
            print(f"그림 경고: {msg}", file=sys.stderr)
        (o / "session1_theory.html").write_text(theory_page(course, w), encoding="utf-8")
        (o / "session2_lab.html").write_text(lab_page(course, w), encoding="utf-8")
        for e in w["examples"]:
            if e["guide"]:
                (o / f"{e['name']}.html").write_text(
                    redirect_page(course, f"session2_lab.html#ex={e['name']}", e["guide"][0]), encoding="utf-8")
        for p in w["extras"]:
            (o / f"{p.stem}.html").write_text(redirect_page(course, "session2_lab.html#lab-guide", "실습 안내"), encoding="utf-8")
        manifest.append({"course": slug, "week": w["dir"], "machine": w["machine"], "dir": str(w["path"]),
                         "files": [e["file"] for e in w["examples"]],
                         "examples": [{"file": e["file"], "expect": e["output"],
                                       "cmds": [s["cmd"] for s in e["steps"] if not s["cmd"].startswith(("nano ", "cp /mnt/host/"))]}
                                      for e in w["examples"]]})
    n = sum(len(w["examples"]) for w in course["weeks"])
    print(f"{course['title']}: {len(course['weeks'])}주, 예제 {n}개 → {out.relative_to(ROOT)}")
    return manifest


def main():
    args = sys.argv[1:]
    registry = json.loads((ROOT / "tools" / "courses.json").read_text(encoding="utf-8"))["courses"]
    by_slug = {c["slug"]: c for c in registry}
    if not args:
        raise SystemExit(__doc__)
    if len(args) == 2 and Path(args[0]).is_dir():
        jobs = [{"slug": args[1], "src": str(Path(args[0]).resolve()), **{k: v for k, v in by_slug.get(args[1], {}).items() if k != "src"}}]
    else:
        slugs = [c["slug"] for c in registry] if args == ["--all"] else args
        unknown = [s for s in slugs if s not in by_slug]
        if unknown:
            raise SystemExit(f"tools/courses.json 에 없는 과목: {', '.join(unknown)}")
        jobs = [by_slug[s] for s in slugs]
    manifest_path = ROOT / "tools" / ".build" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    for job in jobs:
        src = Path(job["src"])
        src = src if src.is_absolute() else LECTURES / src
        if not (src / "README.md").exists():
            print(f"건너뜀: {job['slug']} — 원고가 없다 ({src})", file=sys.stderr)
            continue
        built = build(src, job["slug"], job.get("logo") or job["slug"][:2].upper(), job.get("weeks"))
        manifest = [m for m in manifest if m["course"] != job["slug"]] + built
    manifest_path.parent.mkdir(exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
