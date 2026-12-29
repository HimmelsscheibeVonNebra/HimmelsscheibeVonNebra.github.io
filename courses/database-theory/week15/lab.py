# 15주차 · ARIES 방식 회복의 세 단계: 분석, 재실행, 취소(보상 로그 레코드)
LOG = [  # (LSN, 트랜잭션, 종류, 페이지, 이전 값, 새 값, 같은 트랜잭션의 직전 LSN)
    (1, "T1", "갱신", "P1", 10, 20, None),
    (2, "T2", "갱신", "P2", 5, 7, None),
    (3, "T1", "커밋", None, None, None, 1),
    (4, None, "체크포인트", None, {"T2": 2}, {"P2": 2}, None),   # 활동 트랜잭션 표, 더티 페이지 표
    (5, "T3", "갱신", "P3", 1, 2, None),
    (6, "T2", "갱신", "P1", 20, 30, 2),
    (7, "T3", "커밋", None, None, None, 5),
    (8, "T4", "갱신", "P3", 2, 3, None),
]
DISK = {"P1": (20, 1), "P2": (5, 0), "P3": (2, 5)}        # 장애 직후 디스크의 (값, pageLSN)


def recover(disk, log, crash_after_clrs=None, show=False):
    disk, log = dict(disk), list(log)
    say = print if show else (lambda *a: None)
    # 1. 분석: 마지막 체크포인트의 두 표에서 시작해 로그 끝까지 읽으며 표를 고친다
    cp = max(i for i, r in enumerate(log) if r[2] == "체크포인트")
    att, dpt = dict(log[cp][4]), dict(log[cp][5])         # 트랜잭션 -> lastLSN, 페이지 -> recLSN
    for lsn, txn, kind, page, *_ in log[cp + 1:]:
        if kind in ("갱신", "보상"):
            att[txn] = lsn
            dpt.setdefault(page, lsn)
        else:
            att.pop(txn, None)                            # 커밋, 종료
    say(f"분석: 미완료 {att}, 더티 페이지 {dpt}")
    # 2. 재실행: 가장 작은 recLSN 부터, 승자·패자를 가리지 않고 역사를 되풀이한다
    for lsn, txn, kind, page, old, new, _ in log:
        if kind in ("갱신", "보상") and lsn >= min(dpt.values()):
            redo = page in dpt and dpt[page] <= lsn and disk[page][1] < lsn
            if redo:
                disk[page] = (new, lsn)
            say(f"재실행: LSN {lsn} {txn} {page} ← {new}  {'적용' if redo else '건너뜀(pageLSN ≥ LSN)'}")
    # 3. 취소: 미완료 트랜잭션의 갱신을 LSN 이 큰 것부터 되돌리며 보상 레코드를 쓴다
    by_lsn, clrs = {r[0]: r for r in log}, 0
    while att:
        txn = max(att, key=att.get)
        lsn, _, kind, page, old, new, prev = by_lsn[att[txn]]
        if kind == "갱신":
            clr = (len(log) + 1, txn, "보상", page, new, old, prev)   # 마지막 칸 = undoNextLSN
            log.append(clr)
            by_lsn[clr[0]] = clr
            disk[page] = (old, clr[0])
            clrs += 1
            say(f"취소: LSN {lsn} {txn} {page} {new} → {old}, 보상 레코드 LSN {clr[0]} (다음 취소 {prev})")
        if prev is None:                                  # 더 되돌릴 것이 없다: 종료 레코드
            log.append((len(log) + 1, txn, "종료", None, None, None, None))
            del att[txn]
        else:
            att[txn] = prev
        if clrs == crash_after_clrs:
            return disk, log                              # 취소 도중 다시 장애가 났다
    return disk, log


disk, log = recover(DISK, LOG, show=True)
values = {p: v for p, (v, _) in disk.items()}
print("회복 결과:", values, " 로그 길이", len(LOG), "→", len(log))
assert values == {"P1": 20, "P2": 5, "P3": 2} and len(log) == 13
assert [r[0] for r in log if r[2] == "보상"] == [9, 11, 12]

# 취소 도중 보상 레코드 둘을 쓴 뒤 다시 장애: 로그는 남고 디스크는 처음 장애 때 그대로라고 본다
_, partial = recover(DISK, LOG, crash_after_clrs=2)
disk2, log2 = recover(DISK, partial)
n_clr = sum(r[2] == "보상" for r in log2)
print(f"두 번째 장애 뒤 다시 회복: {({p: v for p, (v, _) in disk2.items()})}, 보상 레코드 모두 {n_clr}개")
assert {p: v for p, (v, _) in disk2.items()} == values and n_clr == 3   # 같은 갱신을 두 번 취소하지 않는다
print("PASS 재실행 3건·건너뜀 1건, 미완료 T2·T4 취소, 보상 레코드 3개")
