#!/usr/bin/env python3
"""과목 페이지의 그림 — 인공지능 개론의 그림 도구(tools/notefig.py)로 그린다.

build_course.py 가 주차마다 week_figures() 를 부른다.  주차 폴더에 들어가는 그림 네 가지:

  fig-concept.png  개념 흐름   원고 첫 줄 <!-- concept: 라벨 = 값 | … :: 설명 --> 의 세 칸
  fig-plan.png     수업 지도   이론 1교시 → 이론 2교시 → 판서 예제 → 실습 (원고의 ## 절 제목)
  fig-code.png     호출 그래프 lab.py(또는 첫 예제)의 함수와 함수 사이의 호출 관계
  fig-run.png      실행 결과   그 예제를 실제로 실행한 출력 (표 · 키: 값 · 추적 로그)

그림에 든 글자와 숫자는 원고·코드·실제 출력에서 온 것만 쓴다.  모든 그림은 그린 뒤 notefig 의 검사
(글자 겹침, 상자를 넘치는 글자, 작은 글자)를 받고 문제를 build_course.py 에 돌려준다.
완성된 그림은 tools/.build/figcache/<입력 해시>.png 에 두었다가 주차 폴더에 복사하므로
바뀌지 않은 주차는 다시 그리지 않는다.  FIGCHECK=1 이면 그리지 않고 검사만 한다.

    python3 tools/figures.py <slug> […]     과목의 모든 주차를 검사만 한다 (FIGCHECK 과 같음)
"""
import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import notefig as nf  # noqa: E402
import storyfig as sf  # noqa: E402

import logging  # noqa: E402
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # 없는 글꼴은 MONO 의 다음 글꼴로 넘어간다
sf.use_language("ko")
import matplotlib  # noqa: E402
# 글꼴을 이름으로 직접 늘어놓아야 없는 글자(₂ ᵀ ↵ ⟕ …)가 다음 글꼴로 넘어간다 (sans-serif 묶음으로는 넘어가지 않는다)
matplotlib.rcParams["font.family"] = sf.FONTS["ko"] + ["Noto Sans Math"]
matplotlib.rcParams["text.parse_math"] = False   # 출력의 $ 를 수식으로 읽지 않는다
CACHE = HERE / ".build" / "figcache"
CHECK = os.environ.get("FIGCHECK") == "1"
DPI = 110
UNIT = 5.76          # 캔버스 1 칸의 길이(pt): 8 인치 폭 = 100 칸
LINE = 1.25          # 줄 높이 = 1.25 × 글자 크기
MONO = ["DejaVu Sans Mono", "Gulim", "Malgun Gothic", "NanumGothic", "DejaVu Sans", "Noto Sans Math"]   # 영문은 고정폭, 한글은 뒤 글꼴로 넘어간다 (matplotlib 은 gulim.ttc 의 GulimChe 를 못 찾는다)


def dw(s):
    """글자가 화면에서 차지하는 폭(한글·전각 1, 그 밖 0.55)."""
    return sum(1.0 if unicodedata.east_asian_width(c) in "WF" else 0.55 for c in s)


BREAK_AFTER = " ·,;:)]"


def wrap(s, maxw, maxlines=2, breaks=BREAK_AFTER):
    """maxw(dw) 안에서 줄을 바꾼다. 끊는 자리는 공백·breaks 글자 뒤, 없으면 글자 단위로 자른다.
    maxlines 를 넘으면 마지막 줄을 … 로 맺는다."""
    s = re.sub(r"\s+", " ", s).strip()
    if dw(s) <= maxw:
        return [s]
    lines, cur = [], ""
    for ch in s:
        if dw(cur + ch) > maxw and cur:
            cut = max((cur.rfind(b) for b in breaks), default=-1)
            if cut >= len(cur) * 0.4:
                lines.append(cur[:cut + 1].strip())
                cur = cur[cut + 1:] + ch
            else:
                lines.append(cur.strip())
                cur = ch
        else:
            cur += ch
    if cur.strip():
        lines.append(cur.strip())
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        last = lines[-1]
        while dw(last + "…") > maxw and last:
            last = last[:-1]
        lines[-1] = last.rstrip() + "…"
    return lines


def clip(s, maxw):
    s = str(s)
    if dw(s) <= maxw:
        return s
    out = ""
    for ch in s:
        if dw(out + ch + "…") > maxw:
            break
        out += ch
    return out.rstrip() + "…"


def lh(fs):
    """글자 크기 fs 의 한 줄 높이(칸)."""
    return LINE * fs / UNIT


# ------------------------------------------------------------------ 상자와 캔버스

def two_box(ax, x, y, w, h, title, sub="", fc=nf.INDIGO_SOFT, ec=nf.INDIGO, tfs=11, sfs=9.5,
            tlines=1, tmax=None, tx=0.0, breaks=BREAK_AFTER, sub_breaks=BREAK_AFTER):
    """상자 하나: 위에서부터 제목(굷게, tlines 줄까지)과 설명(두 줄까지)을 차례로 쌓는다.
    두 글자 블록이 서로 겹치지 않고 상자 안에 들어가게 자리를 계산한다. tx 는 제목의 가로 밀림."""
    nf.box(ax, x, y, w, h, "", fc=fc, ec=ec)
    tw = tmax or (w - 2.4)
    t_wrap = wrap(title, tw * UNIT / tfs, tlines, breaks) if title else []
    s_wrap = wrap(sub, (w - 2.5) * UNIT / sfs, 2, sub_breaks) if sub else []
    th, sh_ = lh(tfs) * len(t_wrap), lh(sfs) * len(s_wrap)
    gap = 1.0 if t_wrap and s_wrap else 0
    # 쌓을 높이가 상자보다 크면 글자 크기를 줄인다 (검사의 최소 8.5 까지)
    while 1.4 + th + gap + sh_ + 1.4 > h and (tfs > 8.6 or sfs > 8.6):
        if tfs > 8.6:
            tfs = max(8.5, tfs - 0.5)
        elif sfs > 8.6:
            sfs = max(8.5, sfs - 0.5)
        t_wrap = wrap(title, tw * UNIT / tfs, tlines, breaks) if title else []
        s_wrap = wrap(sub, (w - 2.5) * UNIT / sfs, 2, sub_breaks) if sub else []
        th, sh_ = lh(tfs) * len(t_wrap), lh(sfs) * len(s_wrap)
    top = y + h / 2 - 1.4
    if t_wrap:
        t = nf.text(ax, x + tx, top - th / 2, "\n".join(t_wrap), fs=tfs, bold=True)
        nf._fit(ax, t, tw, th + 0.5)
    if s_wrap:
        s = nf.text(ax, x, y - h / 2 + 1.4 + sh_ / 2, "\n".join(s_wrap), fs=sfs, color=nf.MUTED)
        nf._fit(ax, s, w - 2.4, sh_ + 0.5)


def heading(ax, s, top):
    nf.text(ax, 3, top - 2.5, s, fs=9, color=nf.MUTED, ha="left", va="center")


def canvas(units, width_in=8.0):
    """캔버스 폭 100 칸, 높이 `units` 칸."""
    fig, ax = nf._new_figure(dict(name="x", size=(width_in, width_in * units / 100), kind="canvas", panels=None, widths=None))
    return fig, ax, float(units)


def emit(fig, key, out_dir, name, warnings, where):
    problems = list(dict.fromkeys(nf._lint(fig, "ko")))
    for p in problems:
        warnings.append(f"{where} fig-{name}: {p}")
    try:
        if CHECK:
            return f"fig-{name}.png"           # 검사만: 파일은 쓰지 않는다
        if problems and os.environ.get("FIGSTRICT") == "1":
            raise SystemExit(f"{where} fig-{name}: {problems[0]}")
        CACHE.mkdir(parents=True, exist_ok=True)
        path = CACHE / f"{key}.png"
        nf._save(fig, path, DPI)
        shutil.copy(path, out_dir / f"fig-{name}.png")
        return f"fig-{name}.png"
    finally:
        import matplotlib.pyplot as plt
        plt.close(fig)


def cached(key, out_dir, name):
    p = CACHE / f"{key}.png"
    if CHECK or not p.exists():
        return False
    shutil.copy(p, out_dir / f"fig-{name}.png")
    return True


def hkey(*parts):
    return hashlib.sha1(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()


def row_of_boxes(ax, items, y, h, gap, build):
    """가로로 늘어놓은 상자들과 그 사이 화살표. items 는 build(i, x, w) 로 그린다. 상자 Shape 들을 돌려준다."""
    n = len(items)
    w = (94 - (n - 1) * gap) / n
    shapes = []
    for i, it in enumerate(items):
        x = 3 + w / 2 + i * (w + gap)
        build(i, it, x, w)
        shapes.append(nf.Shape(x, y, w, h))
    for a, b in zip(shapes, shapes[1:]):
        nf.arrow(ax, a, b, lw=1.8)
    return w, shapes


# ------------------------------------------------------------------ 개념 흐름

def fig_concept(out_dir, where, concept, warnings):
    items, caption = concept
    key = hkey("concept", items, caption)
    if cached(key, out_dir, "concept"):
        return "fig-concept.png"
    n = len(items)
    fig, ax, top = canvas(31)
    heading(ax, "개념 흐름 · 입력 → 처리 → 결과", top)

    def build(i, it, x, w):
        first, last = i == 0, i == n - 1
        two_box(ax, x, 15.5, w, 17, clip(it[0], (w - 2.4) * UNIT / 11), it[1],
                fc=nf.BLUE_SOFT if first else (nf.GREEN_SOFT if last else nf.INDIGO_SOFT),
                ec=nf.BLUE if first else (nf.GREEN if last else nf.INDIGO))
    row_of_boxes(ax, items, 15.5, 17, 4.5 if n <= 3 else 2.0, build)
    if caption:
        nf.note(ax, 50, 3.5, "\n".join(wrap(caption, 94 * UNIT / 9.5, 2)), fs=9.5)
    return emit(fig, key, out_dir, "concept", warnings, where)


# ------------------------------------------------------------------ 수업 지도

def sections_of(md):
    out, cur, fence = [], None, False
    for line in md.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("## "):
            cur = [line[3:].strip(), []]
            out.append(cur)
            continue
        if cur:
            cur[1].append(line)
    return [(t, "\n".join(b)) for t, b in out]


def stages_of(theory, lab_title, n_ex):
    """수업 지도의 단계: 이론 1교시, 이론 2교시, 판서 예제, 실습. 절 제목이 다른 옛 원고도 맞춘다."""
    secs = [(t, b) for t, b in sections_of(theory) if t != "학습 목표"]
    stages = []
    for t, b in secs[:2]:
        m = re.match(r"(이론 \d교시)\s*[·:]\s*(.+)", t)
        stages.append((m.group(1) if m else "이론", m.group(2) if m else t))
    board = next(((t, b) for t, b in secs if "판서" in t), None)
    if board:
        k = len(re.findall(r"^\s*\d+\.\s+", board[1], re.M))
        stages.append(("판서 예제", f"{k}개 · 손으로 풀기" if k else "손으로 풀어 보기"))
    stages.append(("실습 2시간", f"{lab_title} · 예제 {n_ex}개" if n_ex != 1 else lab_title))
    return stages


def fig_plan(out_dir, where, theory, lab_title, n_ex, warnings):
    stages = stages_of(theory, lab_title, n_ex)
    key = hkey("plan", stages)
    if cached(key, out_dir, "plan"):
        return "fig-plan.png"
    n = len(stages)
    fig, ax, top = canvas(31)
    heading(ax, "수업 지도 · 이론 2시간 + 실습 2시간", top)

    def build(i, it, x, w):
        label, title = it
        last = i == n - 1
        two_box(ax, x, 15.5, w, 17, title, label, fc=nf.GREEN_SOFT if last else nf.INDIGO_SOFT,
                ec=nf.GREEN if last else nf.INDIGO, tfs=9.5, sfs=9, tlines=3, tmax=w - 9.5, tx=2.6)
        nf.badge(ax, x - w / 2 + 2.3, 15.5 + 8.5 - 1.7, i + 1, r=2.0, fs=8.5)
    row_of_boxes(ax, stages, 15.5, 17, 4.5, build)
    nf.note(ax, 50, 3.5, "위 순서대로 진행한다. 판서 예제의 값을 먼저 손으로 구한 뒤 실습 페이지에서 실행해 비교한다.", fs=9.5)
    return emit(fig, key, out_dir, "plan", warnings, where)


# ------------------------------------------------------------------ 호출 그래프

def py_graph(src):
    tree = ast.parse(src)
    defs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    names = [f.name for f in defs]
    name_set = set(names)

    def called(func, self_name):
        # 데코레이터(@app.get("/")) 는 함수가 부르는 것이 아니므로 본문만 본다
        return sorted({c.func.id for stmt in func.body for c in ast.walk(stmt) if isinstance(c, ast.Call)
                       and isinstance(c.func, ast.Name) and c.func.id in name_set and c.func.id != self_name})

    edges = {f.name: called(f, f.name) for f in defs}
    rest = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    root_calls = sorted({c.func.id for n in rest for c in ast.walk(n) if isinstance(c, ast.Call)
                         and isinstance(c.func, ast.Name) and c.func.id in name_set})
    consts = [n for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
              and n.targets[0].id.isupper()]
    consts_txt = [clip(f"{n.targets[0].id} = {ast.unparse(n.value)}", 15) for n in consts[:3]]
    loops = sum(isinstance(n, (ast.For, ast.While)) for n in ast.walk(tree))
    ifs = sum(isinstance(n, ast.If) for n in ast.walk(tree))
    prints = sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print" for n in ast.walk(tree))
    return names, edges, root_calls, consts_txt, len(defs), loops, ifs, prints


C_KW = {"if", "for", "while", "switch", "return", "sizeof", "else", "case", "do"}


def c_graph(src):
    body_of = {}
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\([^;{)]*\)\s*\{", src):
        if m.group(1) in C_KW or m.group(1) in body_of:
            continue
        i, depth = m.end(), 1
        while i < len(src) and depth:
            depth += src[i] == "{"
            depth -= src[i] == "}"
            i += 1
        body_of[m.group(1)] = src[m.end():i]
    names = list(body_of)
    edges = {n: sorted({c for c in re.findall(r"\b([A-Za-z_]\w*)\s*\(", b) if c in body_of and c != n})
             for n, b in body_of.items()}
    consts = [clip(l.strip().rstrip(";"), 15) for l in src.splitlines() if re.match(r"\s*#define\s+\w+", l)][:3]
    return (names, edges, ["main"] if "main" in names else [], consts, len(names),
            len(re.findall(r"\b(?:for|while)\s*\(", src)), len(re.findall(r"\bif\s*\(", src)),
            len(re.findall(r"\bprintf\s*\(", src)))


def common_prefix(names):
    p = names[0]
    for n in names[1:]:
        while not n.startswith(p):
            p = p[:-1]
    return p if len(p) >= 3 and sum(n.startswith(p) for n in names) >= 2 else ""


def fig_code(out_dir, where, ex, warnings):
    try:
        g = py_graph(ex["source"]) if ex["file"].endswith(".py") else c_graph(ex["source"])
    except SyntaxError:
        return None
    names, edges, root_calls, consts, n_def, loops, ifs, prints = g
    key = hkey("code", ex["file"], *g)
    if cached(key, out_dir, "code"):
        return "fig-code.png"
    if len(names) >= 2:
        depth = {n: 0 for n in names}
        for _ in range(len(names)):
            for a, bs in edges.items():
                for b in bs:
                    depth[b] = max(depth[b], depth[a] + 1)
        prefix = common_prefix(names)
        # 층마다 6개, 모두 9개까지: 상자가 좁아져 이름이 잘리지 않게
        layers, count = {}, 0
        for n in names:
            d = min(depth[n], 4)
            if len(layers.get(d, [])) < 6 and count < 9:
                layers.setdefault(d, []).append(n)
                count += 1
        shown = [n for fns in layers.values() for n in fns]
        hidden = len(names) - len(shown)
        vs, bh = 15.5, 11.0
        shown_pos = []
        fig, ax, top = canvas(27 + vs * (len(layers) - 1))
        heading(ax, f"{ex['file']} 의 함수 호출 관계 (위의 함수가 아래 함수를 부른다)", top)
        pos = {}
        for li, (d, fns) in enumerate(sorted(layers.items())):
            if li:                                   # 부르는 쪽의 평균 위치 아래에 둔다 (화살표가 덜 교차한다)
                fns = sorted(fns, key=lambda fn: [pos[a].x for a in shown_pos if fn in edges[a]] or [fns.index(fn) * 20])
                fns = sorted(fns, key=lambda fn: sum(pos[a].x for a in edges if fn in edges[a] and a in pos) /
                             max(1, sum(1 for a in edges if fn in edges[a] and a in pos)))
            m = len(fns)
            bw = min(30.0, (94 - 3 * (m - 1)) / m)
            y = top - 12 - li * vs
            for j, fn in enumerate(fns):
                x = 50 if m == 1 else 3 + bw / 2 + j * (94 - bw) / (m - 1)
                entry = fn in root_calls
                two_box(ax, x, y, bw, bh, fn[len(prefix):] or fn,
                        f"{'재귀 · ' if fn in edges[fn] else ''}{len(edges[fn])}개 호출",
                        fc=nf.BLUE_SOFT if entry else nf.INDIGO_SOFT, ec=nf.BLUE if entry else nf.INDIGO,
                        tfs=10, sfs=8.5, tlines=2, breaks="_")
                pos[fn] = nf.Shape(x, y, bw, bh)
                shown_pos.append(fn)
        for a in shown:
            for b in edges[a]:
                if b in pos and b != a and pos[b].y != pos[a].y:
                    nf.arrow(ax, pos[a], pos[b], lw=1.4)
        notes = "파란 상자는 스크립트 맨 위에서 부르는 함수다."
        if prefix:
            notes += f" 이름에서 공통 접두사 {prefix} 는 뺐다."
        if hidden > 0:
            notes += f" 외 {hidden}개 함수는 그림에서 뺐다."
        nf.note(ax, 50, 4, notes, fs=9)
        return emit(fig, key, out_dir, "code", warnings, where)
    fig, ax, top = canvas(31)
    heading(ax, f"{ex['file']} 의 생김새 (함수 {n_def}개)", top)

    def build(i, it, x, w):
        two_box(ax, x, 15.5, w, 17, it[0], it[1], fc=it[2], ec=it[3])
    row_of_boxes(ax, [
        ("입력", "\n".join(consts) if consts else "코드 안의 리터럴", nf.BLUE_SOFT, nf.BLUE),
        ("처리", f"반복 {loops}개 · 조건 {ifs}개 · 함수 {n_def}개", nf.INDIGO_SOFT, nf.INDIGO),
        ("출력", f"print {prints}회" + (" · PASS 검사" if "PASS" in ex["source"] else ""), nf.GREEN_SOFT, nf.GREEN),
    ], 15.5, 17, 4.5, build)
    nf.note(ax, 50, 3.5, "위의 상수를 바꾸어 다시 실행해 본다.", fs=9.5)
    return emit(fig, key, out_dir, "code", warnings, where)


# ------------------------------------------------------------------ 실행 결과

def table_of(lines):
    """출력 줄이 표이면 (머리글 또는 None, 행들, 열 수), 아니면 None."""
    rows = [[c.strip() for c in re.split(r"\t| {2,}", l.rstrip())] for l in lines]
    if any(len(r) < 2 for r in rows):
        return None
    ncol = max(len(r) for r in rows)
    if ncol > 8 or sum(len(r) == ncol for r in rows) < 0.7 * len(rows):
        return None
    rows = [(r + [""] * ncol)[:ncol] for r in rows]
    header = rows[0] if len(rows) > 1 and not any(re.match(r"\s*[-+]?\d", c) for c in rows[0]) else None
    return header, rows[1:] if header else rows, ncol


def kv_of(lines):
    kv = []
    for l in lines:
        m = re.match(r"^(.{1,16}?)\s*[:=]\s?(.+)$", l.strip())
        if not m:
            return None
        kv.append([m.group(1), m.group(2)])
    return kv if len(kv) >= 2 else None


def fig_run(out_dir, where, ex, cmd, warnings):
    out = (ex.get("output") or "").rstrip("\n")
    if not out.strip():
        return None
    lines = out.split("\n")
    key = hkey("run", ex["file"], lines, cmd)
    if cached(key, out_dir, "run"):
        return "fig-run.png"
    title = f"실행 결과 · {cmd}"
    table = table_of(lines) if len(lines) >= 2 else None
    kv = kv_of(lines) if table is None and len(lines) >= 2 else None
    if table:
        header, rows, ncol = table
        cols = list(range(min(ncol, 6)))
        if ncol > 6:
            cols[-1] = ncol - 1
        pick = lambda r: [clip(r[c], 11.5) for c in cols]
        rows = rows[:9]
        values = ([pick(header)] if header else []) + [pick(r) for r in rows]
        cw = min(19.0, 96.0 / len(cols))
        ch = 6.5
        fig, ax, top = canvas(8 + ch * len(values) + 4)
        heading(ax, title + "  (표)", top)
        bold = {(0, j) for j in range(len(cols))} if header else set()
        last_row = len(values) - 1

        def colors(i, j, v):
            if header and i == 0:
                return nf.AMBER_SOFT
            if header and i == last_row and str(v).startswith("PASS"):
                return nf.GREEN_SOFT
            return None
        nf.grid(ax, 50 - cw * len(cols) / 2, top - 6, values, cell=cw, cell_h=ch, fs=9.5, bold=bold, colors=colors)
        omitted = len(table[1]) - len(rows)
        if omitted > 0 or ncol > 6:
            nf.note(ax, 50, 3.5, f"앞의 {len(rows)}줄" + (f" · {ncol - 5}개 열은 생략" if ncol > 6 else "")
                    + "만 그렸다. 전체는 실습 페이지의 실행 결과.", fs=8.5)
        return emit(fig, key, out_dir, "run", warnings, where)
    if kv and len(kv) <= 10:
        kv = [[clip(k, 11), clip(v, 40)] for k, v in kv[:10]]
        ch = 6.5
        fig, ax, top = canvas(8 + ch * len(kv) + 4)
        heading(ax, title + "  (키: 값)", top)
        ambers = {(i, 0): nf.AMBER_SOFT for i in range(len(kv))}
        nf.grid(ax, 3, top - 6, [[k] for k, _ in kv], cell=16, cell_h=ch, fs=9.5, bold={(i, 0) for i in range(len(kv))}, colors=ambers)
        nf.grid(ax, 19, top - 6, [[v] for _, v in kv], cell=78, cell_h=ch, fs=9.5)
        return emit(fig, key, out_dir, "run", warnings, where)
    shown = lines if len(lines) <= 12 else lines[:8] + ["…"] + lines[-3:]
    shown = [clip(l.rstrip(), 52) for l in shown]
    lh_ = 4.6
    fig, ax, top = canvas(10 + lh_ * len(shown) + 2)
    heading(ax, title + "  (실제 출력)", top)
    card_h = lh_ * len(shown) + 2
    nf.box(ax, 50, top - 6 - card_h / 2, 94, card_h, "", fc=nf.WHITE, ec=nf.LINE, lw=1)
    y0 = top - 7 - lh_ / 2
    for i, l in enumerate(shown):
        last = i == len(shown) - 1 and l.startswith("PASS")
        t = ax.text(5, y0 - i * lh_, l, family=MONO, fontsize=9, ha="left", va="center",
                    color=nf.GREEN if last else nf.INK, fontweight="bold" if last else "normal", zorder=5)
        nf._fit(ax, t, 90, lh_ - 0.6)
    omitted = len(lines) - len(shown)
    if omitted > 0:
        nf.note(ax, 50, 3.5, f"가운데 {omitted}줄은 그림에서 뺐다. 전체는 실습 페이지의 실행 결과.", fs=8.5)
    return emit(fig, key, out_dir, "run", warnings, where)


# ------------------------------------------------------------------ 주차

def week_figures(course, w, out_dir):
    """주차 폴더에 그림을 넣고 ({이름: 파일명}, 경고 목록) 를 돌려준다. 없는 그림은 뺀다."""
    warnings = []
    where = f"{course['slug']}/{w['dir']}"
    figs = {}
    if w.get("concept"):
        p = fig_concept(out_dir, where, w["concept"], warnings)
        if p:
            figs["concept"] = p
    p = fig_plan(out_dir, where, w["theory"], w["lab_title"], len(w["examples"]), warnings)
    if p:
        figs["plan"] = p
    exs = [e for e in w["examples"] if e["file"].endswith((".py", ".c"))]
    if exs:
        p = fig_code(out_dir, where, exs[0], warnings)
        if p:
            figs["code"] = p
        for e in exs:
            p = fig_run(out_dir, where, e, e["steps"][0]["cmd"] if e["steps"] else e["file"], warnings)
            if p:
                figs["run"] = p
                break
    return figs, warnings


if __name__ == "__main__":
    CHECK = True
    import warnings as _w
    _w.filterwarnings("ignore")
    import build_course
    reg = {c["slug"]: c for c in json.loads((HERE / "courses.json").read_text(encoding="utf-8"))["courses"]}
    total_w = total_f = 0
    for slug in (sys.argv[1:] or list(reg)):
        c = reg[slug]
        src = Path(c["src"])
        src = src if src.is_absolute() else HERE.parent.parent / src
        course = build_course.load_course(src, slug, c.get("logo") or slug[:2].upper(), c.get("weeks"))
        with tempfile.TemporaryDirectory() as d:
            for w in course["weeks"]:
                figs, warns = week_figures(course, w, Path(d))
                total_f += len(figs)
                total_w += len(warns)
                for x in warns:
                    print(x)
        print(f"{slug}: checked", file=sys.stderr)
    print(f"{total_f} figures checked, {total_w} warnings")
