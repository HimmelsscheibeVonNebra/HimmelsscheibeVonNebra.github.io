# 5주차: 태스크 그래프 스케줄러 — DEPENDS 가 레시피 사이의 간선을 만들고, 준비된 태스크부터 병렬로 실행한다
from graphlib import TopologicalSorter

DEPENDS = {"zlib": [], "libfoo": ["zlib"], "app": ["libfoo", "zlib"]}
# 레시피 안의 순서 (앞 태스크가 끝나야 실행).  (태스크, 먼저 끝나야 하는 태스크, 걸리는 시간)
TASKS = [("fetch", None, 2), ("unpack", "fetch", 1), ("patch", "unpack", 1), ("prepare_recipe_sysroot", "fetch", 1),
         ("configure", "patch", 4), ("compile", "configure", 10), ("install", "compile", 2),
         ("populate_sysroot", "install", 1), ("package", "install", 3)]
COST = {task: cost for task, _, cost in TASKS}


def build_graph(target, graph=None):
    """target 레시피와 그 DEPENDS 를 따라가며 '태스크: {먼저 끝나야 하는 태스크}' 그래프를 만든다."""
    graph = {} if graph is None else graph
    if f"{target}:fetch" in graph:
        return graph
    for task, after, _ in TASKS:
        graph[f"{target}:{task}"] = {f"{target}:{after}"} if after else set()
    graph[f"{target}:configure"].add(f"{target}:prepare_recipe_sysroot")
    for dep in DEPENDS[target]:                       # do_prepare_recipe_sysroot[deptask] = "do_populate_sysroot"
        graph[f"{target}:prepare_recipe_sysroot"].add(f"{dep}:populate_sysroot")
        build_graph(dep, graph)
    return graph


def schedule(graph, workers):
    """한 번에 workers 개까지 실행한다 (BB_NUMBER_THREADS).  반환: (끝난 시각, 시작 순서)"""
    sorter, ready, running, now, order = TopologicalSorter(graph), [], [], 0, []
    sorter.prepare()
    while sorter.is_active():
        ready = sorted(ready + list(sorter.get_ready()))
        while ready and len(running) < workers:
            task = ready.pop(0)
            running.append((now + COST[task.split(":")[1]], task))
            order.append(task)
        running.sort()
        now, finished = running.pop(0)
        sorter.done(finished)
    return now, order


graph = build_graph("app")
total = sum(COST[t.split(":")[1]] for t in graph)
print(f"bitbake app: 태스크 {len(graph)}개, 실행 시간의 합 {total}")
times = {}
for workers in (1, 2, 4, 27):
    times[workers], order = schedule(graph, workers)
    print(f"  동시 실행 {workers:>2}개 -> 끝나는 시각 {times[workers]:>3}   처음 넷: {' '.join(order[:4])}")
serial = schedule(graph, 1)[1]
print("순서 확인  :", "zlib:populate_sysroot <", "libfoo:configure <", "libfoo:populate_sysroot <", "app:configure")
only_lib = build_graph("libfoo")
print(f"bitbake libfoo: 태스크 {len(only_lib)}개 (app 의 태스크는 없다)")

position = {task: i for i, task in enumerate(serial)}
assert len(graph) == 27 and total == 75 and len(only_lib) == 18
assert position["zlib:populate_sysroot"] < position["libfoo:configure"] < position["libfoo:populate_sysroot"] < position["app:configure"]
assert times == {1: 75, 2: 63, 4: 59, 27: 59}
print("PASS 태스크 27개: 한 번에 하나면 75, 병렬이면 임계 경로 zlib -> libfoo -> app 의 길이 59 에서 더 줄지 않는다")
