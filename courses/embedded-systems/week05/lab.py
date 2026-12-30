# 5주차: 버튼 바운싱과 카운터 방식 디바운스 필터 (1 ms 마다 핀을 읽는다고 본다)
# 1 ms 간격으로 읽은 핀 값.  누를 때 7 ms, 뗄 때 7 ms 동안 튄다
RAW = "0000" + "1100101" + "1" * 12 + "0011010" + "0" * 10
N_STABLE = 5               # 같은 값이 연속 5번 읽혀야 상태를 바꾼다


def edges(wave):
    return sum(1 for a, b in zip(wave, wave[1:]) if a != b)


def debounce(raw, n):
    """확정 상태와 다른 값이 n 번 연속 읽히면 상태를 바꾼다.  (확정 파형, 상태가 바뀐 시각들)"""
    state, count, out, changes = raw[0], 0, "", []
    for t, sample in enumerate(raw):
        if sample != state:
            count += 1
            if count >= n:
                state, count = sample, 0
                changes.append(t)
        else:
            count = 0                              # 튀어서 되돌아오면 처음부터 다시 센다
        out += state
    return out, changes


clean, changes = debounce(RAW, N_STABLE)
print("시각(ms) ", "".join(str(t % 10) for t in range(len(RAW))))
print("원시 입력", RAW, f" 에지 {edges(RAW)}개")
print("디바운스 ", clean, f" 에지 {edges(clean)}개")
press_raw, release_raw = RAW.index("1"), RAW.index("0", 23)
print(f"누름: 첫 접촉 {press_raw} ms → 확정 {changes[0]} ms (지연 {changes[0] - press_raw} ms)")
print(f"뗌  : 첫 분리 {release_raw} ms → 확정 {changes[1]} ms (지연 {changes[1] - release_raw} ms)")
print("N   확정 에지 수")
table = {}
for n in (1, 2, 3, 5, 8):
    table[n] = edges(debounce(RAW, n)[0])
    print(f"{n:<4}{table[n]}")
rising_raw = sum(1 for a, b in zip(RAW, RAW[1:]) if (a, b) == ("0", "1"))
print(f"디바운스 없이 상승 에지를 세면 버튼 한 번이 {rising_raw}번으로 세어진다")

assert edges(RAW) == 10 and edges(clean) == 2
assert changes == [14, 33] and (press_raw, release_raw) == (4, 23)
assert table == {1: 10, 2: 6, 3: 2, 5: 2, 8: 2} and rising_raw == 5
print("PASS 원시 에지 10개가 N = 5 필터를 거쳐 2개가 된다 (누름 확정 14 ms, 뗌 확정 33 ms)")
