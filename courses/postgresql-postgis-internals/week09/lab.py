# 9주차: 클록 스윕 버퍼 교체 + WAL 선행 기록 + 체크포인트 + 크래시 뒤 재실행(redo)
NBUFFERS, BM_MAX_USAGE_COUNT = 3, 5
disk = {p: {"val": 0, "lsn": 0} for p in "ABCDE"}       # 디스크의 페이지: 값과 페이지 LSN
wal, flushed_lsn, redo_ptr = [], 0, 1                     # WAL 레코드 (lsn, 페이지, 더한 값)
buffers, hand, trace = [None] * NBUFFERS, 0, []

def flush(buf):                                           # WAL 이 먼저: 페이지 LSN 까지 WAL 을 내린 뒤 쓴다
    global flushed_lsn
    flushed_lsn = max(flushed_lsn, buf["lsn"])
    disk[buf["page"]] = {"val": buf["val"], "lsn": buf["lsn"]}
    buf["dirty"] = False

def read_buffer(page):
    global hand
    for buf in buffers:
        if buf and buf["page"] == page:                   # 적중: usage_count 를 상한까지 올린다
            buf["usage"] = min(buf["usage"] + 1, BM_MAX_USAGE_COUNT)
            return buf, "hit"
    while True:                                           # 클록 스윕: 핀이 없고 usage_count 가 0 인 버퍼
        i, hand = hand, (hand + 1) % NBUFFERS
        buf = buffers[i]
        if buf is None or (buf["pin"] == 0 and buf["usage"] == 0):
            break
        if buf["pin"] == 0:
            buf["usage"] -= 1
    note = "miss" if buf is None else f"miss, {buf['page']} 축출" + ("(기록)" if buf["dirty"] else "")
    if buf and buf["dirty"]:
        flush(buf)
    buffers[i] = dict(page=page, usage=1, pin=0, dirty=False, **disk[page])
    return buffers[i], note

def update(page, delta, pin=False):                       # 변경: WAL 레코드를 먼저 만들고 버퍼를 고친다
    buf, note = read_buffer(page)
    wal.append((len(wal) + 1, page, delta))
    buf.update(val=buf["val"] + delta, lsn=len(wal), dirty=True, pin=int(pin))
    state = " ".join(f"{b['page']}{b['usage']}" + ("*" if b["dirty"] else "") + ("p" if b["pin"] else "")
                     if b else "--" for b in buffers)
    print(f"lsn {len(wal):2d}  {page}+={delta:<3d} {note:18s} [{state}]  시계 바늘 {hand}")
    trace.append(note)

def checkpoint():                                         # 더티 버퍼를 모두 쓰고 redo 시작점을 옮긴다
    global redo_ptr
    for buf in buffers:
        if buf and buf["dirty"]:
            flush(buf)
    redo_ptr = len(wal) + 1
    print(f"-- 체크포인트: redo 시작점 = lsn {redo_ptr}")

for page, delta, pin in [("A", 10, False), ("B", 20, True), ("C", 30, False), ("A", 1, False),
                         ("D", 40, False)]:
    update(page, delta, pin)
checkpoint()
for page, delta, pin in [("E", 50, False), ("A", 2, False), ("C", 3, False), ("D", 4, False)]:
    update(page, delta, pin)
flushed_lsn = len(wal)                                    # 커밋: WAL 을 끝까지 디스크로 내린다
before = {p: d["val"] for p, d in disk.items()}
buffers = [None] * NBUFFERS                               # 크래시: 버퍼 풀이 사라진다
print("크래시 직후 디스크:", before)
replayed = skipped = 0
for lsn, page, delta in wal[redo_ptr - 1:flushed_lsn]:    # 복구: redo 시작점부터 순서대로
    if disk[page]["lsn"] >= lsn:                          # 이미 반영된 페이지는 건너뛴다
        skipped += 1
        continue
    disk[page] = {"val": disk[page]["val"] + delta, "lsn": lsn}
    replayed += 1
after = {p: d["val"] for p, d in disk.items()}
print("복구 뒤 디스크    :", after, f"· 재실행 {replayed}건, 건너뜀 {skipped}건")
assert trace[4] == "miss, C 축출(기록)"                   # 핀이 있는 B 는 건너뛰고 C 가 희생된다
assert after == {"A": 13, "B": 20, "C": 33, "D": 44, "E": 50}
assert before != after and (redo_ptr, replayed, skipped) == (6, 2, 2)
print("PASS 핀 걸린 B 는 축출되지 않음 · lsn 6 부터 재실행 2건·건너뜀 2건으로 모든 변경 복원")
