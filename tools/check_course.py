#!/usr/bin/env python3
"""과목 원고 검사:  python tools/check_course.py <원고 폴더>

구조, concept 줄, 강의계획서 표의 링크를 확인하고 모든 lab.py 를 실행한다.
lab.py 는 실습 페이지의 가상 머신(v86, Python Lab 게스트)에서 표준 라이브러리만으로 돌아야 하므로
쓸 수 없는 모듈을 막는다.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

BANNED = {"sqlite3", "ssl", "lzma", "socket", "subprocess", "multiprocessing", "threading", "asyncio", "tkinter",
          "curses", "select", "selectors", "signal", "ctypes", "urllib", "http", "venv", "pip", "concurrent"}
problems = []
src = Path(sys.argv[1]).resolve()
readme = src / "README.md"
if not readme.exists():
    sys.exit("README.md 가 없다")
text = readme.read_text(encoding="utf-8")
weeks = sorted(p for p in src.glob("week[0-9][0-9]") if p.is_dir())
if not weeks:
    problems.append("weekNN 폴더가 없다")
if [w.name for w in weeks] != [f"week{i:02d}" for i in range(1, len(weeks) + 1)]:
    problems.append("주차 폴더 번호가 1부터 연속이 아니다")
for w in weeks:
    for name in ("session1_theory.md", "session2_lab.md", "lab.py"):
        if not (w / name).exists():
            problems.append(f"{w.name}/{name} 없음")
    for link in (f"{w.name}/session1_theory.md", f"{w.name}/session2_lab.md"):
        if f"]({link})" not in text:
            problems.append(f"README.md 표에 {link} 링크가 없다")
    t = w / "session1_theory.md"
    if t.exists():
        s = t.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--\s*concept:(.*)\s::(.*?)-->", s, re.S)
        if not m:
            problems.append(f"{t.relative_to(src)}: 첫 줄에 <!-- concept: … :: … --> 가 없다")
        else:
            items = [p.split("=", 1) for p in m.group(1).split("|")]
            if len(items) != 3 or any(not i[0].strip() for i in items):
                problems.append(f"{t.relative_to(src)}: concept 은 '라벨 = 값' 3개여야 한다")
            for a, b in (i for i in items if len(i) == 2):
                if len(a.strip()) > 12 or len(b.strip()) > 26:
                    problems.append(f"{t.relative_to(src)}: concept 글자가 길다 (라벨 12자, 값 26자 이내): {a.strip()} = {b.strip()}")
        for h in ("## 학습 목표", "## 이론 1교시", "## 이론 2교시", "## 판서 예제"):
            if h not in s:
                problems.append(f"{t.relative_to(src)}: '{h}' 절이 없다")
    l = w / "session2_lab.md"
    if l.exists():
        s = l.read_text(encoding="utf-8")
        for h in ("## 따라 하기", "## 개인 과제", "## 풀이와 정리", "## 제출물"):
            if h not in s:
                problems.append(f"{l.relative_to(src)}: '{h}' 절이 없다")
    py = w / "lab.py"
    if py.exists():
        code = py.read_text(encoding="utf-8")
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            problems.append(f"{py.relative_to(src)}: 문법 오류 {e}")
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods = [node.module.split(".")[0]]
            for mod in mods:
                if mod in BANNED or mod not in sys.stdlib_module_names:
                    problems.append(f"{py.relative_to(src)}: 가상 머신에서 쓸 수 없는 모듈 {mod}")
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") in ("input", "open", "exit", "quit"):
                problems.append(f"{py.relative_to(src)}: {node.func.id}() 는 쓰지 않는다")
        try:
            r = subprocess.run([sys.executable, "-I", str(py)], capture_output=True, text=True, timeout=15, cwd="/tmp")
            if r.returncode != 0:
                problems.append(f"{py.relative_to(src)}: 실행 실패\n{(r.stderr or r.stdout)[-500:]}")
            elif not any(line.startswith("PASS") for line in r.stdout.splitlines()[-1:]):
                problems.append(f"{py.relative_to(src)}: 마지막 출력 줄이 PASS 로 시작하지 않는다")
            elif len(r.stdout.splitlines()) < 4:
                problems.append(f"{py.relative_to(src)}: 출력이 너무 적다 — 중간 과정을 표로 보여 줄 것")
            if r.stderr.strip():
                problems.append(f"{py.relative_to(src)}: stderr 출력이 있다\n{r.stderr[-300:]}")
        except subprocess.TimeoutExpired:
            problems.append(f"{py.relative_to(src)}: 15초 안에 끝나지 않는다")
print(f"{len(weeks)}주 검사:", "문제 없음" if not problems else f"문제 {len(problems)}건")
for p in problems:
    print("-", p)
sys.exit(1 if problems else 0)
