# 10주차: xmin/xmax 와 스냅샷으로 가시성을 판정하고, VACUUM 이 죽은 튜플을 거두고 오래된 xid 를 동결한다
FROZEN_XID, FREEZE_MIN_AGE = 2, 4          # 동결 나이는 모형용으로 작게 잡았다
clog = {}                                  # xid → "C"(커밋) / "A"(중단). 없으면 진행 중
heap = []                                  # 튜플: {"xmin", "xmax", "val"}  (xmax 0 = 삭제되지 않음)
next_xid = 100

def begin():
    global next_xid
    next_xid += 1
    return next_xid - 1

def snapshot():                            # xmin: 진행 중인 가장 작은 xid, xmax: 다음에 배정될 xid
    xip = [x for x in range(100, next_xid) if x not in clog]
    return {"xmin": min(xip, default=next_xid), "xmax": next_xid, "xip": xip}

def xid_visible(xid, snap):                # 스냅샷 시점에 이미 커밋되어 있었는가
    if xid == FROZEN_XID:
        return True
    if xid >= snap["xmax"] or xid in snap["xip"]:
        return False
    return clog.get(xid) == "C"

def visible(t, snap):                      # 넣은 트랜잭션은 보이고, 지운 트랜잭션은 보이지 않아야 한다
    return xid_visible(t["xmin"], snap) and not (t["xmax"] and xid_visible(t["xmax"], snap))

def scan(snap):
    return [t["val"] for t in heap if visible(t, snap)]

def vacuum(oldest_xmin):                   # 어떤 스냅샷도 볼 수 없는 튜플만 지운다
    global heap
    dead = [t for t in heap if clog.get(t["xmin"]) == "A"
            or (t["xmax"] and clog.get(t["xmax"]) == "C" and t["xmax"] < oldest_xmin)]
    heap = [t for t in heap if t not in dead]
    frozen = 0
    for t in heap:                         # 충분히 오래된 xmin 은 동결해 xid 비교에서 뺀다
        if t["xmin"] != FROZEN_XID and clog.get(t["xmin"]) == "C" and next_xid - t["xmin"] > FREEZE_MIN_AGE:
            t["xmin"], frozen = FROZEN_XID, frozen + 1
    return len(dead), frozen

t100 = begin(); heap.append({"xmin": t100, "xmax": 0, "val": "v1"}); clog[t100] = "C"
t101 = begin()                             # v1 → v2 갱신: 옛 튜플에 xmax, 새 튜플에 xmin
heap[0]["xmax"] = t101; heap.append({"xmin": t101, "xmax": 0, "val": "v2"})
t102 = begin(); s_old = snapshot()         # t101 이 아직 진행 중일 때 찍은 스냅샷
clog[t101] = "C"
t103 = begin(); heap.append({"xmin": t103, "xmax": 0, "val": "bad"}); clog[t103] = "A"
s_new = snapshot()
print("xmin xmax 값    옛 스냅샷  새 스냅샷")
for t in heap:
    print(f"{t['xmin']:4d} {t['xmax']:4d} {t['val']:5s} {str(visible(t, s_old)):9s} {visible(t, s_new)}")
print("옛 스냅샷", s_old, "→", scan(s_old))
print("새 스냅샷", s_new, "→", scan(s_new))
assert s_old == {"xmin": 101, "xmax": 103, "xip": [101, 102]}
assert scan(s_old) == ["v1"] and scan(s_new) == ["v2"]

first = vacuum(oldest_xmin=s_old["xmin"])  # 옛 스냅샷이 살아 있는 동안: v1 은 못 지운다
clog[t102] = "C"                           # 옛 스냅샷을 쥔 트랜잭션 종료
for _ in range(3):
    clog[begin()] = "C"
second = vacuum(oldest_xmin=snapshot()["xmin"])
print(f"VACUUM 1차(지평선 {s_old['xmin']}): 제거 {first[0]}·동결 {first[1]} / 2차(지평선 {next_xid}): 제거 {second[0]}·동결 {second[1]}")
print("남은 튜플:", heap, "· 가장 오래된 xmin 의 나이", next_xid - 101)
assert first == (1, 0) and second == (1, 1)
assert heap == [{"xmin": FROZEN_XID, "xmax": 0, "val": "v2"}] and scan(snapshot()) == ["v2"]
print("PASS 옛 스냅샷은 v1, 새 스냅샷은 v2 · VACUUM 1차는 중단된 튜플만, 2차에 v1 제거와 v2 동결")
