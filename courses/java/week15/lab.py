# 15주차 모형: 스레드 끼어들기를 모두 나열해 경쟁 조건을 찾는다 (진짜 스레드는 쓰지 않는다)
# 스레드는 "한 번에 실행되는 단계"의 목록이다. 탐색기가 가능한 실행 순서를 전부 만들어 결과를 센다.
THREADS = 2
INCREMENTS = 2

def read(shared, local):
    local["tmp"] = shared["count"]

def add(shared, local):
    local["tmp"] += 1

def write(shared, local):
    shared["count"] = local["tmp"]

def lock(shared, local):               # synchronized 블록에 들어간다
    shared["owner"] = local["id"]

def unlock(shared, local):
    shared["owner"] = None

def check(shared, local):              # if (!book.onLoan)
    local["free"] = not shared["onLoan"]

def approve(shared, local):            # { book.onLoan = true; approved++; }
    if local["free"]:
        shared["onLoan"], shared["approved"] = True, shared["approved"] + 1

def explore(programs, shared, key):
    """모든 끼어들기 순서를 깊이 우선으로 따라가 최종 값의 분포를 돌려준다."""
    outcomes = {}

    def step(shared, locals_, pcs):
        runnable = [i for i, p in enumerate(programs) if pcs[i] < len(p)
                    and not (p[pcs[i]] is lock and shared.get("owner") is not None)]   # 잠금 대기 중이면 못 간다
        if not runnable:
            outcomes[shared[key]] = outcomes.get(shared[key], 0) + 1
            return
        for i in runnable:
            s, ls = dict(shared), [dict(l) for l in locals_]
            programs[i][pcs[i]](s, ls[i])
            step(s, ls, pcs[:i] + [pcs[i] + 1] + pcs[i + 1:])

    step(dict(shared), [{"id": i} for i in range(len(programs))], [0] * len(programs))
    return dict(sorted(outcomes.items()))

print("프로그램                      실행 순서 수  최종 값: 순서 수")
rows = []
for label, body, n in (("count++ 1회씩", [read, add, write], 1), (f"count++ {INCREMENTS}회씩", [read, add, write], INCREMENTS),
                       (f"synchronized {INCREMENTS}회씩", [lock, read, add, write, unlock], INCREMENTS)):
    rows.append(explore([body * n] * THREADS, {"count": 0, "owner": None}, "count"))
    print(f"{label:<24}  {sum(rows[-1].values()):>10}  {rows[-1]}")
once, many, synced = rows
loans = explore([[check, approve]] * 2, {"onLoan": False, "approved": 0}, "approved")
fixed = explore([[lock, check, approve, unlock]] * 2, {"onLoan": False, "approved": 0, "owner": None}, "approved")
print(f"{'대출: 확인 후 변경':<20}  {sum(loans.values()):>10}  승인 건수 {loans}")
print(f"{'대출: 동기화':<22}  {sum(fixed.values()):>10}  승인 건수 {fixed}")

total, lost = sum(once.values()), sum(v for k, v in once.items() if k < THREADS)
assert (total, lost) == (20, 18) or THREADS != 2             # 스레드 둘: 20가지 중 2가지만 정답
assert many == {2: 702, 3: 216, 4: 6} or (THREADS, INCREMENTS) != (2, 2)
assert set(synced) == {THREADS * INCREMENTS}                 # 동기화하면 어떤 순서로도 정확하다
assert loans == {1: 2, 2: 4} and fixed == {1: 2}
print(f"PASS 보호 없는 count++ 는 {total}가지 중 {lost}가지가 갱신 손실, synchronized 는 항상 {THREADS * INCREMENTS}, 중복 승인 4/6")
