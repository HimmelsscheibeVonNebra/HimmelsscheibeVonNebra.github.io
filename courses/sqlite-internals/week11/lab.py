# 11주차 실습: 롤백 저널과 WAL 의 커밋·복구, 체크포인트와 읽기 스냅샷(mxFrame) 모형
OLD = {1: "A0", 2: "B0", 3: "C0"}              # 페이지 번호 -> 내용
CHANGE = {2: "B1", 3: "C1"}                    # 한 트랜잭션이 바꾸는 페이지
STEPS = ["저널에 원본 기록", "저널 sync", "DB 파일에 새 내용 기록", "DB sync", "저널 삭제(커밋 시점)"]


def journal_commit(crash_after):
    """저널 모드 커밋을 crash_after 단계까지만 진행한 뒤 전원이 꺼졌다고 보고 복구한 DB 를 돌려준다."""
    db, journal, synced = dict(OLD), None, False
    if crash_after >= 1:
        journal = {p: db[p] for p in CHANGE}
    if crash_after >= 2:
        synced = True
    if crash_after >= 3:
        db.update(CHANGE)
    if crash_after >= 3 and crash_after < 4:
        db[3] = "C?"                           # sync 전의 쓰기는 일부만 디스크에 닿았을 수 있다
    if crash_after >= 5:
        journal = None
    if journal is not None and synced:         # 핫 저널: 원본을 되돌려 쓴다 (pager_playback)
        db.update(journal)
    return db


print("크래시 시점                      복구 뒤 DB")
for k in range(len(STEPS) + 1):
    after = journal_commit(k)
    print(f"{k} {'(시작 전)' if k == 0 else STEPS[k - 1]:<24} {after}")
    assert after == (OLD if k < 5 else {**OLD, **CHANGE})


class Wal:
    def __init__(self, db):
        self.db, self.frames, self.mx_frame, self.n_backfill = dict(db), [], 0, 0

    def commit(self, pages, crash_before_commit_frame=False):
        items = list(pages.items())
        for i, (pgno, data) in enumerate(items):
            last = i == len(items) - 1
            if last and crash_before_commit_frame:
                return                          # 커밋 표시가 붙은 프레임을 쓰기 전에 죽었다
            self.frames.append((pgno, data, len(self.db) if last else 0))   # 커밋 프레임만 DB 크기를 적는다
        self.mx_frame = len(self.frames)

    def recover(self):
        """WAL 을 처음부터 읽어 마지막 커밋 프레임까지만 유효로 본다."""
        self.mx_frame = max([i + 1 for i, f in enumerate(self.frames) if f[2]], default=0)
        self.frames = self.frames[:self.mx_frame]

    def read(self, pgno, snapshot):
        for p, data, _ in reversed(self.frames[:snapshot]):   # 스냅샷 안에서 가장 나중 프레임
            if p == pgno:
                return data
        return self.db[pgno]

    def checkpoint(self, reader_marks):
        safe = max(self.n_backfill, min([self.mx_frame] + reader_marks))   # 가장 오래된 읽기 스냅샷까지만
        for pgno, data, _ in self.frames[self.n_backfill:safe]:
            self.db[pgno] = data
        self.n_backfill = safe
        return safe


wal = Wal(OLD)
wal.commit({2: "B1", 3: "C1"})
reader = wal.mx_frame                                         # 읽기 트랜잭션 시작: mxFrame 을 적어 둔다
wal.commit({2: "B2"})
print(f"\nWAL 프레임 {wal.frames}, mxFrame={wal.mx_frame}, 읽는 쪽 스냅샷={reader}")
print("오래된 읽기:", wal.read(2, reader), " 새 읽기:", wal.read(2, wal.mx_frame), " 파일의 2번:", wal.db[2])
assert (wal.read(2, reader), wal.read(2, wal.mx_frame), wal.db[2]) == ("B1", "B2", "B0")
moved = wal.checkpoint([reader])
print(f"읽는 쪽이 있을 때 체크포인트: {moved}프레임까지, 파일 {wal.db}")
assert moved == 2 and wal.db == {1: "A0", 2: "B1", 3: "C1"} and wal.read(2, wal.mx_frame) == "B2"
wal.commit({1: "A9", 3: "C9"}, crash_before_commit_frame=True)
print(f"커밋 프레임 없이 크래시: 프레임 {len(wal.frames)}개 중", end=" ")
wal.recover()
print(f"복구 뒤 유효 {wal.mx_frame}개")
assert wal.mx_frame == 3 and wal.read(1, wal.mx_frame) == "A0"
assert wal.checkpoint([]) == 3 and wal.db == {1: "A0", 2: "B2", 3: "C1"}
print("PASS 저널: 5단계 전의 크래시는 모두 원래대로 / WAL: 스냅샷 2 는 B1, 체크포인트는 2프레임에서 멈췄다가 3까지")
