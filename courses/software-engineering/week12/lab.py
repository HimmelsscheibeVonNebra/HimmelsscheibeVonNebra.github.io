# 12주차 실습: CI 파이프라인을 DAG 로 보고 실행 순서, 병렬 소요 시간, 실패 전파를 계산한다
from graphlib import TopologicalSorter

JOBS = {                 # 작업: (소요 분, 먼저 끝나야 하는 작업들)
    "checkout": (1, []),
    "lint": (2, ["checkout"]),
    "unit": (4, ["checkout"]),
    "build": (3, ["checkout"]),
    "integration": (6, ["build", "unit"]),
    "package": (2, ["lint", "build"]),
    "deploy-staging": (3, ["integration", "package"]),
}


def run(failing=()):
    order = list(TopologicalSorter({j: deps for j, (_, deps) in JOBS.items()}).static_order())
    finish, status, waits_for = {}, {}, {}
    for job in order:                                   # 위상 순서: 선행 작업이 항상 먼저 나온다
        minutes, deps = JOBS[job]
        if any(status[d] != "성공" for d in deps):
            status[job], finish[job] = "건너뜀", max(finish[d] for d in deps)
            continue
        start = max((finish[d] for d in deps), default=0)   # 러너가 충분해 선행만 끝나면 바로 시작
        waits_for[job] = max(deps, key=lambda d: finish[d], default=None)
        finish[job] = start + minutes
        status[job] = "실패" if job in failing else "성공"
        print(f"  {job:15s} {start:2d}~{finish[job]:2d}분  {status[job]}")
    skipped = [j for j in order if status[j] == "건너뜀"]
    if skipped:
        print("  건너뜀:", skipped)
    return order, finish, status, waits_for


print("[모두 성공]")
order, finish, status, waits_for = run()
serial = sum(minutes for minutes, _ in JOBS.values())
wall = max(finish.values())
chain, job = [], max(finish, key=finish.get)
while job:                                              # 가장 늦게 끝난 선행을 거슬러 올라간다
    chain.append(job)
    job = waits_for[job]
print(f"  직렬 {serial}분, 병렬 {wall}분, 가장 긴 사슬: {' → '.join(reversed(chain))}")
assert order.index("checkout") == 0 and order[-1] == "deploy-staging"
assert (serial, wall) == (21, 14) and chain[::-1] == ["checkout", "unit", "integration", "deploy-staging"]

print("[unit 실패]")
_, finish2, status2, _ = run(failing={"unit"})
red = any(s != "성공" for s in status2.values())
print(f"  파이프라인 {'빨강' if red else '초록'}, 결과가 나온 시각 {finish2['unit']}분")
assert status2["unit"] == "실패" and status2["package"] == "성공"
assert [j for j in JOBS if status2[j] == "건너뜀"] == ["integration", "deploy-staging"]
print("PASS 직렬 21분 → 병렬 14분, unit 실패 시 integration·deploy-staging 건너뜀")
