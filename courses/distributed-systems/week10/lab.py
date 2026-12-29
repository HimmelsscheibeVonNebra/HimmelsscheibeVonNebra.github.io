# 10주차 · Raft 로그 복제: AppendEntries 의 일치 검사, 충돌 항목 덮어쓰기, 커밋 인덱스
TERM = 3                                                 # 지금 임기. L 이 리더다
# 로그 항목은 (임기, 명령). 인덱스는 1부터 센다. 임기 3이 시작될 때의 상태
LOGS = {
    "L": [(1, "x=1"), (1, "y=2"), (2, "x=3")],
    "A": [(1, "x=1"), (1, "y=2")],
    "B": [(1, "x=1"), (1, "y=2"), (2, "x=3"), (2, "y=9")],     # 임기 2의 옛 리더: 복제하지 못한 항목이 남았다
    "C": [(1, "x=1"), (1, "y=2"), (2, "x=3")],
    "D": [(1, "x=1")],
}
UNREACHABLE = {1: {"C"}}                                 # 라운드 1에서는 C 에 메시지가 닿지 않는다
FOLLOWERS = [n for n in LOGS if n != "L"]

def up_to_date(mine, theirs):                            # 투표 제한: 후보의 로그가 내 것만큼 최신인가
    last = lambda log: (log[-1][0], len(log)) if log else (0, 0)
    return last(theirs) >= last(mine)                    # 마지막 임기가 크거나, 같으면 더 긴 쪽

def append_entries(log, prev_index, prev_term, entries):
    """팔로워 쪽 처리. 바로 앞 항목이 맞지 않으면 거절한다."""
    if prev_index > len(log) or (prev_index > 0 and log[prev_index - 1][0] != prev_term):
        return False
    for k, entry in enumerate(entries):
        i = prev_index + k                               # 0부터 센 위치
        if i < len(log) and log[i][0] != entry[0]:
            del log[i:]                                  # 임기가 다른 항목부터 뒤를 모두 지운다
        if i >= len(log):
            log.append(entry)
    return True

voters = [n for n in FOLLOWERS if up_to_date(LOGS[n], LOGS["L"])]
print("L 에게 투표할 수 있는 팔로워:", voters, "(자기 표까지", len(voters) + 1, "표)")

leader = LOGS["L"]
leader.append((TERM, "y=7"))                             # 클라이언트 명령을 리더의 로그에 먼저 적는다
next_index = {f: len(leader) for f in FOLLOWERS}         # 리더가 되면 자기 로그의 마지막 다음 위치에서 시작
match_index = {f: 0 for f in FOLLOWERS}
commit, history = 0, []
print("\n라운드  팔로워  prev(인덱스,임기)  결과   matchIndex         commitIndex")
for round_no in range(1, 5):
    for f in FOLLOWERS:
        if f in UNREACHABLE.get(round_no, ()) or match_index[f] == len(leader):
            continue
        prev = next_index[f] - 1
        prev_term = leader[prev - 1][0] if prev else 0
        ok = append_entries(LOGS[f], prev, prev_term, leader[prev:])
        if ok:
            match_index[f], next_index[f] = len(leader), len(leader) + 1
        else:
            next_index[f] -= 1                           # 거절당하면 한 칸 앞에서 다시 시도
        history.append((round_no, f, ok))
        n = sorted([len(leader)] + list(match_index.values()), reverse=True)[len(LOGS) // 2]   # 과반수가 가진 가장 큰 인덱스
        if n > commit and leader[n - 1][0] == TERM:      # 현재 임기의 항목일 때만 개수를 세어 커밋한다
            commit = n
        print(f"  {round_no}      {f}      ({prev}, {prev_term})            {'성공' if ok else '거절'}   {str(match_index):<40} {commit}")

state = {}
for _, command in leader[:commit]:                       # 커밋된 항목만 상태 기계에 적용
    key, value = command.split("=")
    state[key] = int(value)
print("\n최종 로그(임기만):", {n: [t for t, _ in log] for n, log in LOGS.items()})
print("상태 기계:", state)

assert voters == ["A", "C", "D"]                         # B 의 로그는 L 보다 길어서 투표하지 않는다
assert [h for h in history if not h[2]] == [(1, "A", False), (1, "D", False), (2, "D", False)]
assert all(log == leader for log in LOGS.values()) and commit == 4
assert state == {"x": 3, "y": 7}
print("PASS 거절 3번 뒤 다섯 로그가 모두 같아지고, 인덱스 4까지 커밋되어 x=3, y=7 이 적용된다")
