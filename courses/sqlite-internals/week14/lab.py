# 14주차 실습: 프리리스트·VACUUM 회계와 불변식 검사 — "테스트는 사양서다"
# 모형 DB: 페이지 수, 쓰는 페이지 집합, 프리리스트(트렁크 -> 리프들). 무작위 연산마다 불변식을 검사한다.
import random

TRUNK_CAP = 3            # 모형: 트렁크 하나가 가리킬 수 있는 리프 수 (실제는 페이지 크기로 정해진다)
SEED, N_OPS = 2026, 300


class Db:
    def __init__(self):
        self.n_page, self.used, self.trunks = 1, {1}, []        # 1번 페이지는 항상 쓰인다

    def header(self):
        """파일 머리의 오프셋 28, 32, 36 에 해당하는 값: (전체 페이지 수, 첫 트렁크, 프리 페이지 수)."""
        return self.n_page, (self.trunks[0][0] if self.trunks else 0), sum(1 + len(t[1]) for t in self.trunks)

    def allocate(self):
        if not self.trunks:                                     # 프리리스트가 비었으면 파일을 늘린다
            self.n_page += 1
            pgno = self.n_page
        elif self.trunks[0][1]:                                 # 첫 트렁크의 리프 하나를 꺼낸다
            pgno = self.trunks[0][1].pop(0)
        else:                                                   # 리프가 없는 트렁크는 자신이 재사용된다
            pgno = self.trunks.pop(0)[0]
        self.used.add(pgno)
        return pgno

    def free(self, pgno):
        self.used.discard(pgno)
        if self.trunks and len(self.trunks[0][1]) < TRUNK_CAP:  # 첫 트렁크에 자리가 있으면 리프로 건다
            self.trunks[0][1].append(pgno)
        else:                                                   # 없으면 이 페이지가 새 첫 트렁크가 된다
            self.trunks.insert(0, [pgno, []])

    def vacuum(self):
        """쓰는 페이지만 새 파일에 차례로 옮겨 담는다."""
        self.n_page, self.used, self.trunks = len(self.used), set(range(1, len(self.used) + 1)), []


def integrity_check(db):
    """모든 페이지 1..N 이 '쓰는 중' 또는 프리리스트에 정확히 한 번 나와야 한다."""
    refs = {p: 0 for p in range(1, db.n_page + 1)}
    problems = []
    for p in list(db.used) + [q for t in db.trunks for q in [t[0]] + t[1]]:
        if p not in refs:
            problems.append(f"Page {p}: 범위 밖")
        else:
            refs[p] += 1
    problems += [f"Page {p}: 참조 {n}회" for p, n in refs.items() if n != 1]
    if any(len(t[1]) > TRUNK_CAP for t in db.trunks):
        problems.append("트렁크 리프 수 초과")
    return problems


rng = random.Random(SEED)
db, peak = Db(), 1
print(f"{'연산 수':>6} {'페이지':>6} {'사용':>5} {'프리':>5} {'첫 트렁크':>8}")
for i in range(1, N_OPS + 1):
    if len(db.used) > 1 and rng.random() < 0.45:
        db.free(rng.choice(sorted(db.used - {1})))
    else:
        db.allocate()
    assert integrity_check(db) == [], (i, integrity_check(db))
    assert db.header()[0] == len(db.used) + db.header()[2]      # 전체 = 사용 + 프리
    peak = max(peak, db.n_page)
    if i % 60 == 0:
        n, first, n_free = db.header()
        print(f"{i:>8} {n:>7} {len(db.used):>6} {n_free:>6} {first:>9}")

before = db.header()
live = len(db.used)
broken = Db()
broken.n_page, broken.used, broken.trunks = 5, {1, 2, 3}, [[4, [3]]]      # 일부러 만든 결함: 3번 이중 참조, 5번 누락
print("결함 DB 검사:", integrity_check(broken))
assert integrity_check(broken) == ["Page 3: 참조 2회", "Page 5: 참조 0회"]
db.vacuum()
print(f"VACUUM 전 (페이지, 첫 트렁크, 프리) = {before}  ->  후 = {db.header()}")
assert db.header() == (live, 0, 0) and integrity_check(db) == [] and before[0] == peak
assert db.allocate() == live + 1                                # 프리리스트가 비었으니 파일이 늘어난다
print(f"PASS 무작위 연산 {N_OPS}회 동안 불변식 유지, 파일은 {before[0]}쪽에서 VACUUM 뒤 {live}쪽으로 줄었다")
