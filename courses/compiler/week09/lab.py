# 9주차 · 렉서 구현: 정규식 하나로 "커서에서 한 번 일치 -> 분류 -> 전진" 을 반복한다
import re

KEYWORDS = {"int", "void", "if", "else", "while", "return"}
HEAD = r"(?P<space>[ \t\r\n]+)|(?P<line>//[^\n]*)|(?P<block>/\*)|(?P<word>[A-Za-z_][A-Za-z_0-9]*)|(?P<num>[0-9]+)|"
GOOD = re.compile(HEAD + r"(?P<op>==|!=|<=|>=|[(){};,=+*/%<>!\-])|(?P<bad>.)")     # 두 글자 연산자가 먼저
WRONG = re.compile(HEAD + r"(?P<op>[(){};,=+*/%<>!\-]|==|!=|<=|>=)|(?P<bad>.)")    # 대안의 순서만 바꾼 것
CASES = ["if2 == 0", "4 /* gap */ >= 4", "a<=b", "n = 2147483647;"]
REJECT = ["x = 007;", "x = 2147483648;", "a = b $ c;", "1 /* open"]

class LexError(Exception): pass

def lex(source, pattern=GOOD):
    i, line, col, tokens = 0, 1, 1, []
    while i < len(source):
        m = pattern.match(source, i)             # 탐색이 아니라 커서 i 에서만 맞춘다
        kind, text = m.lastgroup, m.group()
        if kind == "block":
            end = source.find("*/", i + 2)
            if end < 0: raise LexError(f"lex:{line}:{col}: unclosed comment")
            text = source[i:end + 2]
        if kind == "bad": raise LexError(f"lex:{line}:{col}: unexpected character {text!r}")
        if kind == "num" and ((len(text) > 1 and text[0] == "0") or len(text) > 10 or int(text) > 2147483647):
            raise LexError(f"lex:{line}:{col}: expected decimal int in 0..2147483647 without leading zeros")
        if kind == "word": kind = text if text in KEYWORDS else "id"   # 다 읽은 뒤에 예약어인지 본다
        if kind == "op": kind = text
        if kind not in ("space", "line", "block"):
            tokens.append((kind, text, line, col))                     # 위치는 소비 전의 값
        assert len(text) > 0, "한 번 돌 때마다 적어도 한 글자를 소비해야 한다"
        i += len(text)
        if "\n" in text:
            line, col = line + text.count("\n"), 1 + len(text.rsplit("\n", 1)[1])
        else:
            col += len(text)
    tokens.append(("eof", "", line, col))        # 루프 밖에서 꼭 한 번
    return tokens

def brief(tokens):
    return " ".join(f"{kind}@{line}:{col}" for kind, _, line, col in tokens)

for source in CASES:
    print(f"{source!r:<22} {brief(lex(source))}")
assert brief(lex("if2 == 0")) == "id@1:1 ==@1:5 num@1:8 eof@1:9"
assert [t[0] for t in lex("4 /* gap */ >= 4")] == ["num", ">=", "num", "eof"]
assert all(sum(t[0] == "eof" for t in lex(s)) == 1 for s in CASES + [""])

good, wrong = lex("a<=b"), lex("a<=b", WRONG)
print("대안 순서 실험 a<=b :", [t[1] for t in good[:-1]], "vs", [t[1] for t in wrong[:-1]])
assert len(good) == 4 and [t[0] for t in wrong] == ["id", "<", "=", "id", "eof"]

errors = []
for source in REJECT:
    try:
        lex(source)
        raise AssertionError(f"{source!r} 를 받아들였다")
    except LexError as e:
        errors.append(str(e).split(": ")[0])
        print(f"{source!r:<22} {e}")
assert errors == ["lex:1:5", "lex:1:5", "lex:1:7", "lex:1:3"]
print("PASS if2 는 id 하나, <= 는 긴 대안이 먼저, eof 는 한 번, 오류 네 건은 첫 위치에서 거절")
