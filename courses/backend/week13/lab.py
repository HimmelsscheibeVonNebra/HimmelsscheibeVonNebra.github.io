# 13주차 · SQL 인젝션(문자열 조합 대 바인딩), CORS 판정, 로그인 시도 제한(고정 창 카운터)
RESERVATIONS = [{"owner": "kim", "code": "K-1001", "seat": "A1"},
                {"owner": "lee", "code": "L-2002", "seat": "A2"},
                {"owner": "park", "code": "P-3003", "seat": "B7"}]

def term(token, row, params):                        # 'literal' | ? | 컬럼 이름
    token = token.strip()
    if token == "?":
        return params.pop(0)                         # 바인딩된 값은 끝까지 "값"으로만 쓰인다
    return token[1:-1] if token.startswith("'") else row[token]

def select(sql, params=()):                          # WHERE 의 = , AND, OR, -- 주석만 아는 작은 SQL 실행기
    where = sql.split("--")[0].split(" WHERE ", 1)[1]
    found = []
    for row in RESERVATIONS:
        p = list(params)
        groups = [[term(a, row, p) == term(b, row, p) for a, b in (c.split(" = ") for c in g.split(" AND "))]
                  for g in where.split(" OR ")]      # AND 가 OR 보다 먼저 묶인다
        if any(all(g) for g in groups):
            found.append(row["code"])
    return found

def lookup_unsafe(owner, code):                      # 입력을 SQL 문자열에 그대로 끼워 넣는다
    return select(f"SELECT * FROM reservations WHERE owner = '{owner}' AND code = '{code}'")

def lookup_safe(owner, code):                        # SQL 구조를 먼저 정하고 값은 따로 보낸다
    return select("SELECT * FROM reservations WHERE owner = ? AND code = ?", (owner, code))

INPUTS = [("정상 조회", "kim", "K-1001"), ("틀린 예매 번호", "kim", "X-0000"),
          ("OR 조건 주입", "kim", "' OR '1' = '1"), ("주석으로 뒤를 지움", "lee' --", "아무거나")]
print("입력                 문자열 조합                      바인딩")
table = {}
for label, owner, code in INPUTS:
    table[label] = (lookup_unsafe(owner, code), lookup_safe(owner, code))
    print(f"{label:<12} {str(table[label][0]):<34} {table[label][1]}")

# CORS: 서버는 허용한 출처에만 허용 헤더를 붙이고, 브라우저는 헤더가 없으면 응답을 스크립트에 주지 않는다
ALLOWED_ORIGINS = ["https://ticket.example.com"]
def cors_headers(origin):
    return {"access-control-allow-origin": origin} if origin in ALLOWED_ORIGINS else {}
def browser_exposes(origin):
    return cors_headers(origin).get("access-control-allow-origin") == origin
cors = {o: browser_exposes(o) for o in ("https://ticket.example.com", "https://evil.example.net")}
print("\nCORS:", cors)

# 로그인 시도 제한: 첫 시도에 창을 열고(INCR + EXPIRE), 창 안에서 LIMIT 번을 넘으면 429
LIMIT, WINDOW = 5, 60
counters = {}                                        # 키 -> [횟수, 만료 시각]
def login_attempt(key, now):
    if key not in counters or now >= counters[key][1]:
        counters[key] = [0, now + WINDOW]
    counters[key][0] += 1
    return 429 if counters[key][0] > LIMIT else 401  # 401: 비밀번호가 틀렸다고 가정
times = [0, 5, 10, 15, 20, 25, 30, 59, 60, 61]
codes = [login_attempt("login:kim", t) for t in times]
print("\n시각 ", times)
print("응답 ", codes)

assert table["정상 조회"] == (["K-1001"], ["K-1001"]) and table["틀린 예매 번호"] == ([], [])
assert table["OR 조건 주입"] == (["K-1001", "L-2002", "P-3003"], [])
assert table["주석으로 뒤를 지움"] == (["L-2002"], [])
assert list(cors.values()) == [True, False]
assert codes == [401] * 5 + [429] * 3 + [401] * 2
print("PASS 주입 2건이 문자열 조합에서만 통하고, 6~8번째 시도는 429, 60초 뒤 창이 새로 열린다")
