# 15주차 실습: 충돌 일관성 — 저널 없이 쓸 때와 저널을 재생할 때
from itertools import combinations

OLD = {"bitmap": 0, "inode": None, "data": "쓰레기"}        # 파일에 블록이 없던 상태
NEW = {"bitmap": 1, "inode": 5, "data": "hello"}            # 5번 블록을 덧붙인 상태
BLOCKS = ["bitmap", "inode", "data"]


def fsck(disk):
    if (disk["inode"] is not None) != bool(disk["bitmap"]):
        return "불일치"                         # 아이노드와 비트맵이 서로 다른 말을 한다
    if disk["inode"] is not None and disk["data"] != NEW["data"]:
        return "쓰레기 데이터"                  # 메타데이터는 맞지만 내용이 틀리다
    return "일관"


def crash_without_journal():
    counts = {}
    for k in range(len(BLOCKS) + 1):
        for written in combinations(BLOCKS, k):             # 충돌 전에 디스크에 닿은 쓰기
            disk = {b: (NEW if b in written else OLD)[b] for b in BLOCKS}
            verdict = fsck(disk)
            counts[verdict] = counts.get(verdict, 0) + 1
            print(f"  닿은 쓰기 {','.join(written) or '없음':18} → {verdict}")
    return counts


JOURNAL_WRITES = (["TxB"] + [("log", b) for b in BLOCKS] + ["TxE"]         # 저널 기록과 커밋
                  + [("home", b) for b in BLOCKS] + ["free"])              # 체크포인트와 저널 비우기


def crash_with_journal(k):                    # 쓰기 k 개가 끝난 뒤 충돌하고 복구한다
    disk, journal = dict(OLD), []
    for write in JOURNAL_WRITES[:k]:
        if write == "free":
            journal = []
        elif isinstance(write, tuple) and write[0] == "home":
            disk[write[1]] = NEW[write[1]]
        else:
            journal.append(write)
    replayed = "TxB" in journal and "TxE" in journal           # 커밋된 트랜잭션만 재생
    if replayed:
        for _, block in (w for w in journal if isinstance(w, tuple)):
            disk[block] = NEW[block]
    return disk, replayed


print("저널 없음: 쓰기 3개의 부분 집합 8가지")
counts = crash_without_journal()
print("  합계:", counts)
print("저널 있음: 쓰기 k 개 뒤 충돌 → 복구 결과")
outcomes = []
for k in range(len(JOURNAL_WRITES) + 1):
    disk, replayed = crash_with_journal(k)
    outcomes.append("새 상태" if disk == NEW else "옛 상태")
    assert disk in (OLD, NEW) and fsck(disk) == "일관"
    print(f"  k={k} {'재생' if replayed else '재생 없음':6} → {outcomes[-1]}")
assert counts == {"일관": 3, "불일치": 4, "쓰레기 데이터": 1}
assert outcomes == ["옛 상태"] * 5 + ["새 상태"] * 5        # 커밋(TxE) 이 경계
print("PASS 저널 없음 8가지 중 불일치 4·쓰레기 1, 저널 있음 10가지 모두 옛 상태 아니면 새 상태")
