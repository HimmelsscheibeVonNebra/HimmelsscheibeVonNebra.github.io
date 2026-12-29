# 13주차 실습: 경계 검사 없는 복사의 스택 모형, 문자열 이어 붙이기와 매개변수 바인딩
import re

USERS = [{"name": "alice", "pw": "wonderland"}, {"name": "bob", "pw": "builder"}, {"name": "o'neil", "pw": "clover"}]
CRAFTED = "x' OR 'a' = 'a"       # 따옴표로 문자열을 끝내고 조건을 덧붙이는 입력
TOKEN = re.compile(r"\s*(?:'([^']*)'|(\w+)|(=)|(\?))")


def copy_into_frame(data, size=8, checked=False):
    """스택 프레임 모형: 버퍼 8칸 바로 뒤에 카나리와 복귀 주소가 놓인다."""
    frame = ["."] * size + ["CANARY", "RET:main+5"]
    if checked:
        data = data[:size]                      # 경계 검사: 버퍼 크기까지만 복사
    for i, ch in enumerate(data):
        frame[i] = ch
    return frame


def tokenize(text):
    tokens, pos = [], 0
    while pos < len(text.rstrip()):
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError("문법 오류: 닫히지 않은 따옴표")
        string, word, _, _ = m.groups()
        kind = "문자열" if string is not None else "자리" if m.group(4) else "=" if m.group(3) else \
            "연산" if word.upper() in ("AND", "OR") else "열"
        tokens.append((kind, string if string is not None else m.group(m.lastindex)))
        pos = m.end()
    return tokens


def parse(text):
    """조건식 -> OR 로 나뉜 묶음들. 묶음 안의 비교 (왼쪽, 오른쪽) 는 AND 로 이어진다."""
    tokens, groups = tokenize(text), [[]]
    for i in range(0, len(tokens), 4):
        left, eq, right = tokens[i:i + 3]
        assert eq[0] == "="
        groups[-1].append((left, right))
        if tokens[i + 3:i + 4] and tokens[i + 3][1].upper() == "OR":
            groups.append([])
    return groups


def run(groups, params=()):
    params = iter(params)
    bound = [[tuple(("문자열", next(params)) if t[0] == "자리" else t for t in cmp) for cmp in g] for g in groups]
    value = lambda t, row: row[t[1]] if t[0] == "열" else t[1]
    return [row["name"] for row in USERS if any(all(value(a, row) == value(b, row) for a, b in g) for g in bound)]


def shape(groups):
    return f"OR 묶음 {len(groups)}개, 비교 {sum(len(g) for g in groups)}개"


print("입력 길이  검사   프레임(버퍼 8칸 | 카나리 | 복귀 주소)        판정")
for data, checked in (("hello", False), ("AAAAAAAAAA", False), ("AAAAAAAAAA", True)):
    frame = copy_into_frame(data, checked=checked)
    intact = frame[8:] == ["CANARY", "RET:main+5"]
    print(f"{len(data):>6}   {'있음' if checked else '없음'}   {''.join(frame[:8])} | {frame[8]} | {frame[9]}   {'정상' if intact else '카나리 훼손 -> 중단'}")
assert copy_into_frame("AAAAAAAAAA")[8:] == ["A", "A"] and copy_into_frame("AAAAAAAAAA", checked=True)[8] == "CANARY"

print("\n입력(name, pw)                  방식    조건식의 모양            결과")
results = {}
for name, pw in (("alice", "wonderland"), ("alice", "wrong"), ("alice", CRAFTED), ("o'neil", "clover")):
    for label, text, params in (("이어붙임", f"name = '{name}' AND pw = '{pw}'", ()), ("바인딩", "name = ? AND pw = ?", (name, pw))):
        try:
            tree = parse(text)
            results[name, pw, label] = run(tree, params)
            print(f"{name + ', ' + pw:<28} {label}  {shape(tree)}  {results[name, pw, label]}")
        except ValueError as e:
            results[name, pw, label] = "오류"
            print(f"{name + ', ' + pw:<28} {label}  {e}")
assert results["alice", "wonderland", "이어붙임"] == results["alice", "wonderland", "바인딩"] == ["alice"]
assert results["alice", CRAFTED, "이어붙임"] == ["alice", "bob", "o'neil"]      # 입력이 조건식의 구조를 바꿨다
assert results["alice", CRAFTED, "바인딩"] == []                               # 입력은 끝까지 값으로만 쓰인다
assert results["o'neil", "clover", "이어붙임"] == "오류" and results["o'neil", "clover", "바인딩"] == ["o'neil"]
print("PASS 경계 검사가 프레임을 지키고, 바인딩은 조건식을 'OR 묶음 1개, 비교 2개'로 고정한다")
