# 9주차 실습: 은행원 알고리즘과 대기 그래프의 순환 검출
AVAILABLE = [3, 3, 2]                                   # 자원 A, B, C 의 남은 개수
ALLOCATION = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
MAXIMUM = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
REQUESTS = [(1, [1, 0, 2]), (4, [3, 3, 0]), (0, [0, 2, 0])]     # (프로세스, 요청량) 을 차례로
WAIT_FOR = {"P1": ["P2"], "P2": ["P3"], "P3": ["P1"], "P4": ["P1"]}


def need_of(allocation):
    return [[m - a for m, a in zip(mr, ar)] for mr, ar in zip(MAXIMUM, allocation)]


def safe_sequence(available, allocation, verbose=False):
    work, need = list(available), need_of(allocation)
    done, order = [False] * len(allocation), []
    progress = True
    while progress:
        progress = False
        for p in range(len(allocation)):
            if not done[p] and all(n <= w for n, w in zip(need[p], work)):
                work = [w + a for w, a in zip(work, allocation[p])]    # 끝나면 자원을 돌려준다
                done[p], progress = True, True
                order.append(p)
                if verbose:
                    print(f"  P{p} 실행 가능 (Need {need[p]}) → Work {work}")
    return order if all(done) else None


def request(p, amount, available, allocation):
    if any(r > n for r, n in zip(amount, need_of(allocation)[p])):
        return "오류: Max 초과", available, allocation
    if any(r > a for r, a in zip(amount, available)):
        return "대기: 자원 부족", available, allocation
    trial_avail = [a - r for a, r in zip(available, amount)]
    trial_alloc = [row[:] for row in allocation]
    trial_alloc[p] = [a + r for a, r in zip(allocation[p], amount)]
    if safe_sequence(trial_avail, trial_alloc) is None:
        return "대기: 불안전 상태", available, allocation
    return "허용", trial_avail, trial_alloc


def has_cycle(graph):
    def visit(node, path):
        return node in path or any(visit(n, path | {node}) for n in graph.get(node, []))
    return any(visit(node, frozenset()) for node in graph)


print("Need:", need_of(ALLOCATION))
first = safe_sequence(AVAILABLE, ALLOCATION, verbose=True)
print("안전 순서:", ["P%d" % p for p in first])
available, allocation, verdicts = AVAILABLE, ALLOCATION, []
for p, amount in REQUESTS:
    verdict, available, allocation = request(p, amount, available, allocation)
    verdicts.append(verdict)
    print(f"P{p} 요청 {amount}: {verdict} → Available {available}")
print("대기 그래프에 순환:", has_cycle(WAIT_FOR))
assert first == [1, 3, 4, 0, 2]
assert verdicts == ["허용", "대기: 자원 부족", "대기: 불안전 상태"] and available == [2, 3, 0]
assert has_cycle(WAIT_FOR) and not has_cycle({"P1": ["P2"], "P2": ["P3"]})
print("PASS 안전 순서 P1 P3 P4 P0 P2, 요청 3건의 판정, 대기 그래프의 순환")
