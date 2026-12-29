# 4주차 · 기본 키·외래 키·유일 제약이 있는 테이블 모형과 조인·집계 (공연별 남은 좌석 수)
class IntegrityError(Exception):
    pass


class Table:
    def __init__(self, name, columns, unique=(), foreign_keys=None):
        self.name, self.columns, self.unique = name, columns, unique
        self.foreign_keys, self.rows = foreign_keys or {}, []

    def insert(self, **row):
        if set(row) != set(self.columns):
            raise IntegrityError(f"{self.name}: 컬럼이 맞지 않는다")
        for col in ("id",) + tuple(self.unique):              # 기본 키와 UNIQUE 는 중복을 막는다
            if any(r[col] == row[col] for r in self.rows):
                raise IntegrityError(f"{self.name}.{col} 중복 값 {row[col]}")
        for col, parent in self.foreign_keys.items():         # 외래 키는 부모 행이 있어야 한다
            if not any(p["id"] == row[col] for p in parent.rows):
                raise IntegrityError(f"{self.name}.{col}={row[col]} 가 가리키는 {parent.name} 행이 없다")
        self.rows.append(row)


shows = Table("shows", ("id", "title"))
seats = Table("seats", ("id", "show_id", "label"), foreign_keys={"show_id": shows})
reservations = Table("reservations", ("id", "seat_id", "user_name"), unique=("seat_id",),
                     foreign_keys={"seat_id": seats})

shows.insert(id=1, title="레미제라블")
shows.insert(id=2, title="햄릿")
for seat_id, (show_id, label) in enumerate([(1, "A1"), (1, "A2"), (1, "A3"), (1, "A4"), (2, "B1"), (2, "B2")], 1):
    seats.insert(id=seat_id, show_id=show_id, label=label)
for res_id, (seat_id, user) in enumerate([(1, "kim"), (2, "lee"), (5, "park")], 1):
    reservations.insert(id=res_id, seat_id=seat_id, user_name=user)

BAD = [(reservations, dict(id=4, seat_id=1, user_name="choi")),    # 이미 예매된 좌석
       (reservations, dict(id=4, seat_id=99, user_name="choi")),   # 없는 좌석
       (shows, dict(id=1, title="캣츠"))]                      # 기본 키 중복
rejected = 0
for table, row in BAD:
    try:
        table.insert(**row)
    except IntegrityError as exc:
        rejected += 1
        print("거부:", exc)

# SELECT s.id, s.title, COUNT(seat.id) AS total, COUNT(r.id) AS reserved
# FROM shows s JOIN seats seat ON seat.show_id = s.id
# LEFT JOIN reservations r ON r.seat_id = seat.id GROUP BY s.id, s.title
joined = []
for s in shows.rows:
    for seat in seats.rows:
        if seat["show_id"] == s["id"]:                        # JOIN 조건
            match = [r for r in reservations.rows if r["seat_id"] == seat["id"]] or [None]
            joined += [(s, seat, r) for r in match]           # LEFT JOIN: 짝이 없으면 NULL
print("\n조인 결과 (공연, 좌석, 예매자)")
for s, seat, r in joined:
    print(f"  {s['title']:<6} {seat['label']}  {r['user_name'] if r else 'NULL'}")

groups = {}
for s, seat, r in joined:                                     # GROUP BY s.id 후 COUNT
    g = groups.setdefault(s["id"], {"title": s["title"], "total": 0, "reserved": 0})
    g["total"] += 1
    g["reserved"] += r is not None                            # COUNT(r.id) 는 NULL 을 세지 않는다
print("\n공연       전체 예매 남음")
for g in groups.values():
    print(f"{g['title']:<8} {g['total']:>3} {g['reserved']:>4} {g['total'] - g['reserved']:>4}")

assert rejected == 3 and len(reservations.rows) == 3 and len(joined) == 6
assert {k: g["total"] - g["reserved"] for k, g in groups.items()} == {1: 2, 2: 1}
print("PASS 제약 위반 3건을 거부했고 남은 좌석은 레미제라블 2, 햄릿 1")
