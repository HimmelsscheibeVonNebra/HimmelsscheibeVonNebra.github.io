# 16주차 · 재실행, 취소, 체크포인트, 백업으로 하는 복구 연습
BACKUP = {"A": (10, 0), "B": (5, 0), "C": (1, 0)}       # 백업 시점의 페이지 -> (값, 페이지 LSN)
LOG = [                             # 안정 저장소에 남은 로그: (LSN, 트랜잭션, 페이지, 이전 값, 새 값)
    (1, "T1", "A", 10, 20),
    (2, "T2", "B", 5, 7),
    (3, "T1", "확정", None, None),
    (4, None, "체크포인트", None, ("T2",)),             # 이때 활동 중인 트랜잭션은 T2
    (5, "T3", "C", 1, 2),
    (6, "T2", "A", 20, 30),
    (7, "T3", "확정", None, None),
]
DISK = {"A": (20, 1), "B": (7, 2), "C": (1, 0)}         # 장애 직후의 데이터 페이지
CONTROL = ("확정", "체크포인트")


def recover(disk, log, redo_from=1, show=False):
    disk = dict(disk)
    committed = {r[1] for r in log if r[2] == "확정"}
    losers = {r[1] for r in log if r[1]} - committed
    for lsn, tx, page, old, new in log:                 # 재실행: 로그 순서대로
        if lsn < redo_from or page in CONTROL:
            continue
        if disk[page][1] < lsn:                         # 페이지 LSN 이 작을 때만 적용한다
            disk[page] = (new, lsn)
            note = "재실행"
        else:
            note = "이미 반영됨"
        if show:
            print(f"  LSN {lsn} {tx} {page}: {old} -> {new}  {note}")
    undone = 0
    for lsn, tx, page, old, new in reversed(log):       # 취소: 미완료 작업을 거꾸로
        if tx in losers and page not in CONTROL:
            undone += 1
            disk[page] = (old, len(log) + undone)       # 되돌린 것도 새 변경이므로 LSN 을 올린다
            if show:
                print(f"  LSN {lsn} {tx} {page}: {new} -> {old}  취소")
    return disk, sorted(committed), sorted(losers)


print("장애 직후 디스크:", DISK)
disk, committed, losers = recover(DISK, LOG, show=True)
print("확정:", committed, " 미완료:", losers)
print("복구 결과:", {p: v for p, (v, _) in disk.items()})
assert {p: v for p, (v, _) in disk.items()} == {"A": 20, "B": 5, "C": 2}
assert (committed, losers) == (["T1", "T3"], ["T2"])

# 체크포인트(LSN 4) 때 그 전의 변경이 모두 디스크에 있었다고 가정하면 재실행은 5번부터면 된다
checkpoint = max(r[0] for r in LOG if r[2] == "체크포인트")
from_cp, _, _ = recover(DISK, LOG, redo_from=checkpoint + 1)
print(f"체크포인트 LSN {checkpoint}: 재실행 대상 로그 {len(LOG) - checkpoint}개, 취소는 그 앞의 LSN 2 까지 거슬러 간다")
assert from_cp == disk

# 같은 로그로 한 번 더 재실행해도 값이 변하지 않는다 (복구 도중 다시 장애가 나는 경우)
again = dict(disk)
for lsn, tx, page, old, new in LOG:
    if page not in CONTROL and again[page][1] < lsn:
        again[page] = (new, lsn)
assert again == disk
print("재실행을 반복해도 결과가 같다:", again == disk)

# 저장 장치가 손상되면 백업을 복원한 뒤 로그 전체로 복구한다
from_backup, _, _ = recover(BACKUP, LOG)
print("백업 + 로그 복구:", {p: v for p, (v, _) in from_backup.items()})
assert {p: v for p, (v, _) in from_backup.items()} == {"A": 20, "B": 5, "C": 2}
print("PASS 확정된 T1·T3 재실행, 미완료 T2 취소, 체크포인트와 백업 복구")
