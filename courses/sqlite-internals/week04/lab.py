# 4주차 실습: 토크나이저 모형 (src/tokenize.c 의 sqlite3GetToken 을 줄인 것)
# 문자 하나를 분류표로 종류(CC_*)로 바꾸고, 종류별 갈래에서 토큰 길이와 종류를 정한다.
SQL = "SELECT b FROM t WHERE a = 2;"
KEYWORDS = {"SELECT", "FROM", "WHERE", "AND", "OR", "NOT", "NULL", "AS"}   # 실제는 147개

CLASS = {c: "CC_SPACE" for c in " \t\n\r"}
CLASS.update({c: "CC_DIGIT" for c in "0123456789"})
CLASS.update({c: "CC_KYWD" for c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"})
CLASS.update({"'": "CC_QUOTE", "-": "CC_MINUS", "<": "CC_LT", ">": "CC_GT", "=": "CC_EQ", "!": "CC_BANG",
              "(": "CC_LP", ")": "CC_RP", ";": "CC_SEMI", "+": "CC_PLUS", "*": "CC_STAR", ",": "CC_COMMA"})
SINGLE = {"CC_LP": "TK_LP", "CC_RP": "TK_RP", "CC_SEMI": "TK_SEMI", "CC_PLUS": "TK_PLUS",
          "CC_STAR": "TK_STAR", "CC_COMMA": "TK_COMMA"}


def get_token(z, i):
    """z[i:] 의 첫 토큰의 (길이, 종류)를 돌려준다. 글자를 복사하지 않는다."""
    cc = CLASS.get(z[i], "CC_ILLEGAL")
    j = i + 1
    if cc == "CC_SPACE":
        while j < len(z) and CLASS.get(z[j]) == "CC_SPACE":
            j += 1
        return j - i, "TK_SPACE"
    if cc == "CC_MINUS":
        if z[j:j + 1] == "-":                      # -- 부터 줄 끝까지 주석
            while j < len(z) and z[j] != "\n":
                j += 1
            return j - i, "TK_COMMENT"
        return 1, "TK_MINUS"
    if cc in SINGLE:
        return 1, SINGLE[cc]
    if cc == "CC_EQ":
        return (2 if z[j:j + 1] == "=" else 1), "TK_EQ"
    if cc == "CC_LT":
        nxt = z[j:j + 1]
        return (2, "TK_LE") if nxt == "=" else (2, "TK_NE") if nxt == ">" else (1, "TK_LT")
    if cc == "CC_GT":
        return (2, "TK_GE") if z[j:j + 1] == "=" else (1, "TK_GT")
    if cc == "CC_BANG":
        return (2, "TK_NE") if z[j:j + 1] == "=" else (1, "TK_ILLEGAL")
    if cc == "CC_QUOTE":                           # '' 는 따옴표 한 글자
        while j < len(z):
            if z[j] == "'":
                if z[j + 1:j + 2] != "'":
                    return j + 1 - i, "TK_STRING"
                j += 1
            j += 1
        return j - i, "TK_ILLEGAL"                 # 닫는 따옴표가 없다
    if cc == "CC_DIGIT":
        while j < len(z) and CLASS.get(z[j]) == "CC_DIGIT":
            j += 1
        return j - i, "TK_INTEGER"
    if cc == "CC_KYWD":
        while j < len(z) and CLASS.get(z[j]) in ("CC_KYWD", "CC_DIGIT"):
            j += 1
        word = z[i:j].upper()
        return j - i, ("TK_" + word if word in KEYWORDS else "TK_ID")
    return 1, "TK_ILLEGAL"


def tokenize(z, keep_space=False):
    out, i = [], 0
    while i < len(z):
        n, tk = get_token(z, i)
        if keep_space or tk not in ("TK_SPACE", "TK_COMMENT"):
            out.append((tk, z[i:i + n]))
        i += n
    return out


print(f"{'위치':>3} {'길이':>3}  {'종류':<11} 글자")
i = 0
while i < len(SQL):
    n, tk = get_token(SQL, i)
    print(f"{i:>4} {n:>4}  {tk:<11} {SQL[i:i + n]!r}")
    i += n

assert [t for t, _ in tokenize(SQL)] == ["TK_SELECT", "TK_ID", "TK_FROM", "TK_ID", "TK_WHERE", "TK_ID",
                                         "TK_EQ", "TK_INTEGER", "TK_SEMI"]
assert len(tokenize(SQL, keep_space=True)) == 16
assert tokenize("select") == [("TK_SELECT", "select")] and tokenize("selects") == [("TK_ID", "selects")]
assert tokenize("a<>'it''s' -- 끝") == [("TK_ID", "a"), ("TK_NE", "<>"), ("TK_STRING", "'it''s'")]
assert tokenize("a<=10")[1:] == [("TK_LE", "<="), ("TK_INTEGER", "10")]
assert tokenize("'열린")[0][0] == "TK_ILLEGAL" and tokenize("a ? b")[1][0] == "TK_ILLEGAL"
print(f"PASS {len(SQL)}글자에서 토큰 16개(공백 7개 포함), 파서에 넘어가는 것은 9개")
