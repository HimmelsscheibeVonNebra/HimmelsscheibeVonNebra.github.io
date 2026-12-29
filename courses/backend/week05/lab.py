# 5주차 · ORM 모형: 세션의 저장 시점, 지연 로딩이 만드는 N+1 쿼리, 마이그레이션 적용과 되돌리기
LOG = []                                             # 실행된 SQL 을 순서대로 기록한다 (echo=True 의 역할)
TABLES = {"shows": [{"id": 1, "title": "레미제라블"}, {"id": 2, "title": "햄릿"}, {"id": 3, "title": "캣츠"}],
          "seats": [{"id": i + 1, "show_id": i // 2 + 1, "label": f"A{i % 2 + 1}"} for i in range(6)]}

def execute(sql, rows=None):
    LOG.append(sql)
    return rows

class Show:
    def __init__(self, title, id=None):
        self.id, self.title, self._seats = id, title, None

    @property
    def seats(self):                                 # 지연 로딩: 처음 읽는 순간 SELECT 가 한 번 나간다
        if self._seats is None:
            self._seats = execute(f"SELECT * FROM seats WHERE show_id = {self.id}",
                                  [s for s in TABLES["seats"] if s["show_id"] == self.id])
        return self._seats

class Session:
    def __init__(self):
        self.pending = []

    def add(self, obj):                              # 메모리에만 올린다. SQL 은 아직 없다
        self.pending.append(obj)

    def commit(self):                                # 이때 INSERT 가 나가고 id 가 정해진다
        for obj in self.pending:
            obj.id = max(r["id"] for r in TABLES["shows"]) + 1
            execute(f"INSERT INTO shows (title) VALUES ('{obj.title}')")
            TABLES["shows"].append({"id": obj.id, "title": obj.title})
        self.pending = []

    def all_shows(self, eager=False):
        shows = [Show(r["title"], r["id"]) for r in execute("SELECT * FROM shows", TABLES["shows"])]
        if eager:                                    # selectinload: 좌석을 IN 조건 한 번으로 가져온다
            ids = tuple(s.id for s in shows)
            rows = execute(f"SELECT * FROM seats WHERE show_id IN {ids}", TABLES["seats"])
            for s in shows:
                s._seats = [r for r in rows if r["show_id"] == s.id]
        return shows

session = Session()
counts = {}
for name, eager in (("지연 로딩", False), ("함께 불러오기", True)):
    LOG.clear()
    summary = {s.title: len(s.seats) for s in session.all_shows(eager=eager)}
    counts[name] = len(LOG)
    print(f"[{name}] 쿼리 {len(LOG)}개, 결과 {summary}")
    for sql in LOG:
        print("   ", sql)

LOG.clear()
opera = Show("오페라의 유령")
session.add(opera)
after_add = (opera.id, len(LOG))
session.commit()
print(f"\nadd 직후 id={after_add[0]}, SQL {after_add[1]}개 / commit 후 id={opera.id}, SQL {len(LOG)}개")

MIGRATIONS = [("0001_add_seat_grade",                 # (이름, 적용, 되돌리기)
               lambda t: [r.update(grade="R") for r in t["seats"]],
               lambda t: [r.pop("grade") for r in t["seats"]])]
version = 0
columns = lambda: list(TABLES["seats"][0])
print("\n버전", version, columns())
MIGRATIONS[version][1](TABLES); version += 1          # alembic upgrade head
print("버전", version, columns())
upgraded = columns()
version -= 1; MIGRATIONS[version][2](TABLES)          # alembic downgrade -1
print("버전", version, columns())

assert counts == {"지연 로딩": 4, "함께 불러오기": 2}     # 1 + N(=3) 대 2
assert after_add == (None, 0) and opera.id == 4
assert upgraded == ["id", "show_id", "label", "grade"] and columns() == ["id", "show_id", "label"]
print("PASS 공연 3건 조회가 지연 로딩 4쿼리, 함께 불러오기 2쿼리이고 마이그레이션은 왕복한다")
