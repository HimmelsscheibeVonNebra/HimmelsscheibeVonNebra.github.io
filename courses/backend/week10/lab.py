# 10주차 · 롤백, 두 요청의 실행 순서 6가지에서 생기는 중복 예매, 락·유일 제약·버전, 멱등 키
from itertools import permutations

STEPS = [("A", "read"), ("A", "write"), ("B", "read"), ("B", "write")]

# 1) 트랜잭션: 좌석 상태 변경 + 예매 기록 추가는 전부 되거나 전부 안 된다
def reserve_in_transaction(db, user, fail_between=False):
    snapshot = (dict(db["seats"]), list(db["reservations"]))        # BEGIN
    try:
        db["seats"][7] = "reserved"
        if fail_between:
            raise RuntimeError("두 쓰기 사이에서 서버 오류")
        db["reservations"].append((7, user))                         # COMMIT
        return "commit"
    except RuntimeError:
        db["seats"], db["reservations"] = snapshot                   # ROLLBACK
        return "rollback"

db = {"seats": {7: "available"}, "reservations": []}
print("중간 실패:", reserve_in_transaction(db, "kim", fail_between=True), db)
after_rollback = (db["seats"][7], len(db["reservations"]))
print("정상 실행:", reserve_in_transaction(db, "kim"), db)

# 2) 경쟁 조건: 각 요청은 read(좌석 확인) 뒤 write(예매 기록)를 한다. 둘을 섞는 순서는 6가지
def run(order, strategy):
    seat = {"status": "available", "version": 1, "rows": [], "lock": None}
    seen, result, waiting = {}, {}, []
    def step(who, op):
        if op == "read":
            if strategy == "lock":                                   # SELECT ... FOR UPDATE
                if seat["lock"] not in (None, who):
                    return waiting.append((who, op))                 # 락이 풀릴 때까지 기다린다
                seat["lock"] = who
            return seen.update({who: (seat["status"], seat["version"])})
        if who not in seen:
            return waiting.append((who, op))                         # 읽기가 아직 대기 중
        stale = strategy == "version" and seen[who][1] != seat["version"]   # UPDATE ... WHERE version = ?
        duplicate = strategy == "unique" and seat["rows"]            # UNIQUE(seat_id) 위반
        if seen[who][0] != "available" or stale or duplicate:
            result[who] = 409
        else:
            seat.update(status="reserved", version=seat["version"] + 1)
            seat["rows"].append(who)
            result[who] = 201
        if seat["lock"] == who:                                      # 커밋하면서 락을 놓는다
            seat["lock"] = None
            for item in [waiting.pop(0) for _ in waiting[:]]:       # 기다리던 단계를 이어서 실행
                step(*item)
    for who, op in order:
        step(who, op)
    return seat["rows"], result

orders = [o for o in permutations(STEPS)                             # 각자 read 가 write 보다 먼저인 순서만
          if o.index(STEPS[0]) < o.index(STEPS[1]) and o.index(STEPS[2]) < o.index(STEPS[3])]
double = {}
print("\n실행 순서                 보호 없음  행 잠금  유일 제약  버전 컬럼   (예매 기록 수)")
for order in orders:
    counts = {s: len(run(order, s)[0]) for s in ("none", "lock", "unique", "version")}
    for s, n in counts.items():
        double[s] = double.get(s, 0) + (n > 1)
    print(f"{' '.join(who + op[0].upper() for who, op in order):<24} {counts['none']:^9} {counts['lock']:^8} {counts['unique']:^9} {counts['version']:^9}")
print("중복 예매가 생긴 순서 수:", double)

# 3) 멱등 키: 같은 키로 다시 오면 저장해 둔 응답을 그대로 돌려준다
saved, rows = {}, []
def reserve_once(key, user):
    if key not in saved:
        rows.append((7, user))
        saved[key] = (201, {"reservation_id": len(rows)})
    return saved[key]
replies = [reserve_once("key-123", "kim"), reserve_once("key-123", "kim")]
print("\n같은 멱등 키 두 번:", replies, "예매 기록", len(rows), "건")

assert after_rollback == ("available", 0) and db["reservations"] == [(7, "kim")] and len(rows) == 1
assert len(orders) == 6 and double == {"none": 4, "lock": 0, "unique": 0, "version": 0}
assert all(sorted(run(o, s)[1].values()) == [201, 409] for o in orders for s in ("lock", "unique", "version"))
assert replies[0] == replies[1] == (201, {"reservation_id": 1})
print("PASS 6가지 순서 중 4가지에서 중복 예매가 생기고, 세 방법은 모두 0건으로 막는다")
