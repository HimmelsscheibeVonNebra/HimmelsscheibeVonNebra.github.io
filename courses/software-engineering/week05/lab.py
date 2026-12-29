# 5주차 실습: 모듈 의존 그래프에서 순환을 찾고 불안정도(instability)를 계산한다
BEFORE = {                      # 모듈: 그 모듈이 import 하는 모듈들
    "ui": ["service"],
    "service": ["domain", "repository", "notifier"],
    "domain": ["repository"],   # 도메인 규칙이 저장소 구현을 직접 부른다
    "repository": ["domain", "db"],
    "notifier": [],
    "db": [],
}
AFTER = dict(BEFORE, domain=[])  # 의존 역전: 저장소 인터페이스를 domain 안에 두고 repository 가 구현


def find_cycles(deps):
    """깊이 우선 탐색으로 되돌아가는 간선을 찾아 순환 경로를 모은다."""
    cycles, state = [], {}
    def visit(node, path):
        state[node] = "진행"
        for nxt in deps[node]:
            if state.get(nxt) == "진행":
                cycles.append(path[path.index(nxt):] + [nxt])
            elif nxt not in state:
                visit(nxt, path + [nxt])
        state[node] = "완료"
    for node in deps:
        if node not in state:
            visit(node, [node])
    return cycles


def metrics(deps):
    """Ca = 나를 쓰는 모듈 수, Ce = 내가 쓰는 모듈 수, I = Ce / (Ca + Ce)"""
    table = {}
    for m in deps:
        ca = sum(m in targets for targets in deps.values())
        ce = len(deps[m])
        table[m] = (ca, ce, ce / (ca + ce) if ca + ce else 0.0)
    return table


def report(name, deps):
    table, cycles = metrics(deps), find_cycles(deps)
    print(f"[{name}] 모듈       Ca Ce  I")
    for m, (ca, ce, inst) in table.items():
        print(f"       {m:10s} {ca:2d} {ce:2d}  {inst:.2f}")
    # 안정 의존 원칙: 더 안정적인(I 가 작은) 쪽으로 의존해야 한다
    uphill = [(a, b) for a in deps for b in deps[a] if table[a][2] < table[b][2]]
    print("  순환:", [" → ".join(c) for c in cycles] or "없음")
    print("  I 가 커지는 방향의 의존:", uphill or "없음")
    return table, cycles, uphill


table, cycles, uphill = report("수정 전", BEFORE)
assert cycles == [["domain", "repository", "domain"]] and uphill == [("domain", "repository")]
assert round(table["domain"][2], 2) == 0.33 and table["repository"][2] == 0.5 and table["service"][2] == 0.75

table, cycles, uphill = report("수정 후", AFTER)
assert not cycles and not uphill
assert table["domain"] == (2, 0, 0.0) and round(table["repository"][2], 2) == 0.67
print("PASS 순환 domain↔repository 를 의존 역전으로 끊어 domain 의 I 가 0.33 → 0.00")
