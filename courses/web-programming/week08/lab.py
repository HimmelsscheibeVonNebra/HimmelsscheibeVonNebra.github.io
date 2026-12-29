# 8주차 · 중간고사 복습 — 1~7주의 계산 문제 7개를 모형으로 풀고 내 답을 채점한다
import re

MY_ANSWERS = {1: None, 2: None, 3: None, 4: None, 5: None, 6: None, 7: None}   # 손으로 푼 답을 여기에 적는다

def q1_resolve(base, ref):                           # 1주: 상대 주소 해석
    host, path = re.fullmatch(r"(https://[^/]+)(/.*)", base).groups()
    out = path.split("/")[1:-1]
    for seg in ref.split("/"):
        out.pop() if seg == ".." else out.append(seg)
    return host + "/" + "/".join(out)

def q2_specificity(selector):                        # 3주: 명시도 (id, 클래스·의사 클래스, 태그)
    return (len(re.findall(r"#[\w-]+", selector)), len(re.findall(r"[.:][\w-]+", selector)),
            len(re.findall(r"(?:^|\s)[a-z]+", selector)))

def q3_cascade(rules):                               # 3주: 명시도가 같으면 나중에 나온 선언
    return max((q2_specificity(sel), order, value) for order, (sel, value) in enumerate(rules))[2]

def q4_content_width(width, padding, border):        # 3주: border-box 의 내용 폭
    return width - 2 * padding - 2 * border

def q5_flex(container, items):                       # 4주: 남는 공간을 grow 비율로
    free = container - sum(b for b, _ in items)
    return [b + free * g // sum(g for _, g in items) for b, g in items]

def q6_event_order(path, listeners):                 # 6주: path 는 루트 → 타깃, listeners 는 (노드, capture)
    down = [f"{n} 캡처" for n in path[:-1] if (n, True) in listeners]
    target = [path[-1]] if any(n == path[-1] for n, _ in listeners) else []
    return down + target + [f"{n} 버블" for n in reversed(path[:-1]) if (n, False) in listeners]

def q7_loop_order(script):                           # 7주: (종류, 출력) 목록 → 출력 순서
    return ([out for kind, out in script if kind == "sync"] + [out for kind, out in script if kind == "micro"]
            + [out for kind, out in script if kind == "timeout"])

PROBLEMS = {
    1: ("https://ex.com/docs/guide/intro.html 에서 ../api/list.html", lambda: q1_resolve("https://ex.com/docs/guide/intro.html", "../api/list.html")),
    2: ("ul#menu li.item:hover a 의 명시도", lambda: q2_specificity("ul#menu li.item:hover a")),
    3: (".card p{red} / article p{blue} / p.note{green} 의 승자", lambda: q3_cascade([(".card p", "red"), ("article p", "blue"), ("p.note", "green")])),
    4: ("border-box, width 300, padding 20, border 5 의 내용 폭", lambda: q4_content_width(300, 20, 5)),
    5: ("flex 컨테이너 500, (basis 100, grow 3), (100, 1)", lambda: q5_flex(500, [(100, 3), (100, 1)])),
    6: ("ul(캡처)·ul·li·a 리스너, a 클릭", lambda: q6_event_order(["ul", "li", "a"], {("ul", True), ("ul", False), ("li", False), ("a", False)})),
    7: ("log 1; setTimeout 2; then 3; log 4", lambda: q7_loop_order([("sync", 1), ("timeout", 2), ("micro", 3), ("sync", 4)])),
}
KEY = {1: "https://ex.com/docs/api/list.html", 2: (1, 2, 3), 3: "green", 4: 250, 5: [325, 175],
       6: ["ul 캡처", "a", "li 버블", "ul 버블"], 7: [1, 4, 3, 2]}

score, answered = 0, 0
print("문항  채점  문제 → 모형이 계산한 답")
for number, (text, solve) in PROBLEMS.items():
    computed, mine = solve(), MY_ANSWERS[number]
    mark = "미입력" if mine is None else ("O" if mine == computed else "X")
    answered += mine is not None
    score += mine == computed
    print(f" {number}    {mark:<4} {text} → {computed}")
    assert computed == KEY[number], f"{number}번 모형이 틀렸다"
print(f"내 점수: {score}/{len(PROBLEMS)} (입력한 답 {answered}개)")
print(f"PASS 모형이 계산한 7문항의 답이 정답표와 일치")
