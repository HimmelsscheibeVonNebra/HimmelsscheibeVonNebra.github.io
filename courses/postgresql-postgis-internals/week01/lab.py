# 1주차: SQL 한 줄이 지나는 네 단계(파서 → 분석 → 플래너 → 실행기)의 가장 작은 모형
import re

TABLES = {"parcels": {"cols": ["id", "name", "area"],
                      "rows": [(1, "가", 120), (2, "나", 450), (3, "다", 300), (4, "라", 980)]}}
SQL = "SELECT name FROM parcels WHERE area > 300"
OPS = {">": lambda a, b: a > b, "<": lambda a, b: a < b, "=": lambda a, b: a == b}


def parse(sql):                       # src/backend/parser: 문자열 → 원시 파스 트리
    tok = re.findall(r"[A-Za-z_]+|\d+|[<>=]", sql)
    assert [t.upper() for t in (tok[0], tok[2], tok[4])] == ["SELECT", "FROM", "WHERE"]
    return {"target": tok[1], "rel": tok[3], "where": (tok[5], tok[6], int(tok[7]))}


def analyze(tree):                    # parser/analyze.c: 이름 → 카탈로그의 열 번호(1부터)
    cols = TABLES[tree["rel"]]["cols"]
    col, op, const = tree["where"]
    return {"rel": tree["rel"], "target": cols.index(tree["target"]) + 1,
            "qual": (cols.index(col) + 1, op, const)}


def plan(query):                      # src/backend/optimizer: 이 모형의 경로는 SeqScan 하나뿐
    pages = 1
    cost = pages * 1.0 + len(TABLES[query["rel"]]["rows"]) * (0.01 + 0.0025)
    return {"node": "SeqScan", "rel": query["rel"], "qual": query["qual"],
            "target": query["target"], "cost": cost}


def execute(p):                       # src/backend/executor: 튜플을 하나씩 끌어온다
    attno, op, const = p["qual"]
    for row in TABLES[p["rel"]]["rows"]:
        if OPS[op](row[attno - 1], const):
            yield (row[p["target"] - 1],)


raw = parse(SQL)
query = analyze(raw)
planned = plan(query)
result = list(execute(planned))
print("단계      디렉터리               산출물")
print(f"파서      src/backend/parser     {raw}")
print(f"분석      parser/analyze.c       {query}")
print(f"플래너    src/backend/optimizer  {planned}")
print(f"실행기    src/backend/executor   {result}")

assert query["target"] == 2 and query["qual"] == (3, ">", 300)
assert abs(planned["cost"] - 1.05) < 1e-9
assert result == [("나",), ("라",)]
print("PASS 파서→분석→플래너→실행기: 열 번호 (2, 3), 비용 1.05, 결과 2행")
