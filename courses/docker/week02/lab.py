# 2주차 실습: docker run 의 호출 사슬을 "필요한 것 -> 만드는 것"으로 실행해 보는 모형
STEPS = [  # (단계 번호, 프로세스, 하는 일, 필요한 것, 만드는 것)
    (3, "docker", "POST /containers/create", set(), {"create 요청"}),
    (5, "dockerd", "Daemon.create()", {"create 요청"}, {"컨테이너 ID", "쓰기 계층"}),
    (6, "docker", "POST /containers/{id}/start", {"컨테이너 ID"}, {"start 요청"}),
    (8, "dockerd", "initializeNetworking()", {"start 요청"}, {"샌드박스"}),
    (9, "dockerd", "createSpec()", {"start 요청", "쓰기 계층"}, {"OCI 스펙"}),
    (10, "dockerd", "NewContainer(), NewTask()", {"OCI 스펙"}, {"task 요청"}),
    (12, "containerd", "NewBundle(), ShimManager.Start()", {"task 요청"}, {"config.json", "shim"}),
    (14, "shim", "Init.Create(): runc create", {"shim", "config.json"}, {"runc create"}),
    (16, "runc init", "nsexec()", {"runc create"}, {"netns", "PID"}),
    (17, "runc init", "Init(): exec FIFO 에서 대기", {"netns"}, {"대기 중인 init"}),
    (18, "dockerd", "initializeCreatedTask()", {"PID", "netns", "샌드박스"}, {"eth0", "포트 매핑"}),
    (19, "shim", "Init.Start(): runc start", {"대기 중인 init"}, {"nginx"}),
    (20, "dockerd", "SetRunning(), 이벤트 기록", {"nginx"}, {"상태 running"}),
]

def run(steps, show=False):
    """단계를 순서대로 실행한다. 필요한 것이 아직 없으면 ValueError."""
    world, crossings, prev, seen_at_exec = set(), 0, None, None
    for number, proc, what, needs, makes in steps:
        if needs - world:
            raise ValueError(f"{number}단계에 필요한 것이 없다: {sorted(needs - world)}")
        if "nginx" in makes:
            seen_at_exec = "eth0" in world          # execve 순간에 eth0 이 있는가
        world |= makes
        crossings += prev is not None and prev != proc
        prev = proc
        if show:
            print(f"  {number:2} {proc:10} {what:34} -> {', '.join(sorted(makes))}")
    return world, crossings, seen_at_exec

def reorder(first, second):
    """second 단계를 first 단계 바로 앞으로 옮긴 순서를 만든다."""
    rest = [s for s in STEPS if s[0] != second]
    at = next(i for i, s in enumerate(rest) if s[0] == first)
    return rest[:at] + [s for s in STEPS if s[0] == second] + rest[at:]

print("정상 순서")
world, crossings, seen = run(STEPS, show=True)
print("프로세스가 바뀐 횟수:", crossings, "· execve 때 eth0 존재:", seen)
assert "상태 running" in world and seen is True and crossings == 9

_, _, seen_swapped = run(reorder(18, 19))            # 19(runc start)를 18 앞으로
print("19단계를 18단계 앞으로 옮기면 execve 때 eth0 존재:", seen_swapped)
assert seen_swapped is False                         # 실행은 되지만 nginx 가 eth0 없이 시작한다

try:
    run(reorder(16, 18))                             # 18(인터페이스 연결)을 16 앞으로
    raise AssertionError("실패해야 한다")
except ValueError as error:
    print("18단계를 16단계 앞으로 옮기면:", error)
create_only, _, _ = run(STEPS[:2])
print("Docker create 까지만 실행하면 생기는 것:", sorted(create_only))
assert "PID" not in create_only and "shim" not in create_only
print("PASS 인터페이스 연결(18)은 namespace 생성(16) 뒤, runc start(19) 앞에 있어야 한다")
