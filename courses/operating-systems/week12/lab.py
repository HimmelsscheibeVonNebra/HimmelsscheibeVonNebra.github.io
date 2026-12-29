# 12주차 실습: 페이지 교체 알고리즘의 폴트 횟수 (FIFO, LRU, Clock, OPT)
REFERENCES = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
FRAMES = 3
BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


def simulate(policy, refs, frames, verbose=False):
    memory, faults = [], 0                    # memory: 프레임에 올라온 페이지 (FIFO·Clock 은 적재 순서)
    used = {}                                 # LRU: 마지막 사용 시각, Clock: 참조 비트
    hand = 0
    for t, page in enumerate(refs):
        hit = page in memory
        if not hit:
            faults += 1
            if len(memory) < frames:
                memory.append(page)
            elif policy == "FIFO":
                memory.pop(0)
                memory.append(page)
            elif policy == "LRU":
                memory[memory.index(min(memory, key=lambda p: used[p]))] = page
            elif policy == "OPT":             # 앞으로 가장 오래 쓰이지 않을 페이지
                future = refs[t + 1:]
                victim = max(memory, key=lambda p: future.index(p) if p in future else len(future) + 1)
                memory[memory.index(victim)] = page
            elif policy == "Clock":
                while used[memory[hand]]:     # 참조 비트가 1 이면 0 으로 내리고 지나간다
                    used[memory[hand]] = 0
                    hand = (hand + 1) % frames
                memory[hand] = page
                hand = (hand + 1) % frames
        used[page] = 1 if policy == "Clock" else t
        if verbose:
            print(f"  {t:2} 참조 {page} {'적중' if hit else '폴트'} 프레임 {memory}")
    return faults


print("LRU 추적 (프레임 3개)")
simulate("LRU", REFERENCES, FRAMES, verbose=True)
faults = {p: simulate(p, REFERENCES, FRAMES) for p in ("FIFO", "LRU", "Clock", "OPT")}
print("폴트 횟수:", faults)
belady = [simulate("FIFO", BELADY, n) for n in (3, 4)]
print("FIFO, 프레임 3개와 4개:", belady, "| LRU:", [simulate("LRU", BELADY, n) for n in (3, 4)])
assert faults["FIFO"] == 15 and faults["LRU"] == 12 and faults["OPT"] == 9
assert faults["OPT"] <= faults["Clock"] <= faults["FIFO"]
assert belady == [9, 10]                      # 프레임이 늘었는데 폴트도 늘었다
print(f"PASS FIFO 15, LRU 12, Clock {faults['Clock']}, OPT 9, 벨레이디 이상 9 → 10")
