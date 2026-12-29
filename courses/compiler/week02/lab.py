# 2주차 · 커서 하나로 원문을 읽는 렉서: 토큰 경계와 시작 위치(행:열)
KEYWORDS = {"int", "void", "if", "else", "while", "return"}
TWO = ("<=", ">=", "==", "!=")
ONE = "(){};,=+-*/%<>!"

SOURCE_A = "x<=12"
SOURCE_B = "a = 8 / 2; // half\n/* two\n lines */ return a;"
SOURCE_C = "return 1; /* open"


class LexError(Exception):
    pass


def lex(src):
    i, line, col, out = 0, 1, 1, []
    while i < len(src):
        c, kind = src[i], None
        if c in " \t\r\n":
            text = c
        elif src.startswith("//", i):                 # 줄 주석: 줄 끝 앞까지
            end = src.find("\n", i)
            text = src[i:] if end < 0 else src[i:end]
        elif src.startswith("/*", i):                 # 블록 주석: */ 까지
            end = src.find("*/", i + 2)
            if end < 0:
                raise LexError(f"lex:{line}:{col}: unclosed comment")
            text = src[i:end + 2]
        elif c.isascii() and (c.isalpha() or c == "_"):
            j = i
            while j < len(src) and src[j].isascii() and (src[j].isalnum() or src[j] == "_"):
                j += 1
            text = src[i:j]
            kind = text if text in KEYWORDS else "id"  # 단어를 다 읽은 뒤에 분류
        elif c.isdigit():
            j = i
            while j < len(src) and src[j].isdigit():
                j += 1
            text, kind = src[i:j], "num"
        elif src[i:i + 2] in TWO:                     # 긴 것 먼저
            text = kind = src[i:i + 2]
        elif c in ONE:
            text = kind = c
        else:
            raise LexError(f"lex:{line}:{col}: unexpected character {c!r}")
        if kind:
            out.append((line, col, kind, text))        # 위치는 소비하기 전의 값
        for ch in text:                               # 소비한 만큼 커서와 좌표를 옮긴다
            line, col = (line + 1, 1) if ch == "\n" else (line, col + 1)
        i += len(text)
    out.append((line, col, "eof", ""))
    return out


for name, src in (("A", SOURCE_A), ("B", SOURCE_B)):
    print(f"[{name}] {src!r}")
    for line, col, kind, text in lex(src):
        print(f"  {line}:{col:<3} {kind:<7} {text}")

a, b = lex(SOURCE_A), lex(SOURCE_B)
assert [t[2] for t in a] == ["id", "<=", "num", "eof"] and a[-1][:2] == (1, 6)
assert (1, 7, "/", "/") in b and len(b) == 10
assert (3, 11, "return", "return") in b and b[-1][:2] == (3, 20)
try:
    lex(SOURCE_C)
    raise AssertionError("닫지 않은 주석을 받아들였다")
except LexError as e:
    print("[C]", repr(SOURCE_C), "->", e)
    assert str(e) == "lex:1:11: unclosed comment"
print("PASS x<=12 는 토큰 3개와 1:6 의 eof, 주석 뒤 return 은 3:11, 닫지 않은 주석은 1:11")
