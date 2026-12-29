# 16주차: fork 는 메모리를 복사하고 clone(CLONE_VM) 은 공유한다. 공유 카운터의 끼어들기를 모두 세어 본다 (단순화한 모형)
from itertools import combinations

print("1) fork 와 clone(CLONE_VM): 자식이 counter 에 1 을 더한 뒤 부모가 읽는 값")
def spawn(share_memory):
    parent = {"counter": 10}
    child = parent if share_memory else dict(parent)   # CLONE_VM: 같은 주소 공간 / fork: 복사본
    child["counter"] += 1
    return parent["counter"]

print(f"   fork -> {spawn(False)}   clone(CLONE_VM) -> {spawn(True)}")
assert (spawn(False), spawn(True)) == (10, 11)


def run(schedule, programs):
    """schedule: 스레드 번호의 열. 각 스레드는 자기 레지스터(eax)를 갖고 counter 는 공유한다."""
    counter, eax, pc = 0, [0, 0], [0, 0]
    for t in schedule:
        op = programs[t][pc[t]]
        pc[t] += 1
        if op == "load":                  # mov eax, [counter]
            eax[t] = counter
        elif op == "inc":                 # inc eax
            eax[t] += 1
        elif op == "store":               # mov [counter], eax
            counter = eax[t]
        elif op == "lock inc":            # lock inc dword [counter] : 한 명령, 중간에 끼어들 수 없다
            counter += 1
    return counter


def all_schedules(programs):
    n, total = len(programs[0]), len(programs[0]) + len(programs[1])
    return [tuple(0 if i in chosen else 1 for i in range(total))      # 스레드 A 가 실행될 자리를 고른다
            for chosen in combinations(range(total), n)]


THREE = ["load", "inc", "store"]
print("2) 두 스레드가 각각 load / inc / store 를 한 번씩: 모든 실행 순서")
outcomes = {}
for s in all_schedules([THREE, THREE]):
    outcomes.setdefault(run(s, [THREE, THREE]), []).append("".join("AB"[t] for t in s))
for value, group in sorted(outcomes.items()):
    print(f"   counter={value}: {len(group):>2}가지  예 {group[0]}")
assert {k: len(v) for k, v in outcomes.items()} == {2: 2, 1: 18}

print("3) 끼어들기 한 번을 따라가 보기: A load, B load, A inc, A store, B inc, B store")
lost = run((0, 1, 0, 0, 1, 1), [THREE, THREE])
print(f"   둘 다 0 을 읽고 둘 다 1 을 쓴다 -> counter={lost} (한 번이 사라졌다)")
assert lost == 1

ONE = ["lock inc"]
atomic = {run(s, [ONE, ONE]) for s in all_schedules([ONE, ONE])}
print(f"4) lock inc 한 명령씩: 순서 {len(all_schedules([ONE, ONE]))}가지, 결과 {atomic}")
assert atomic == {2}

LOOPS = 2                                 # 각자 LOOPS 번 올릴 때 가능한 가장 작은 값
low = min(run(s, [THREE * LOOPS, THREE * LOOPS]) for s in all_schedules([THREE * LOOPS, THREE * LOOPS]))
print(f"5) 각자 {LOOPS}번씩(합계 {2 * LOOPS}번) 올릴 때 가장 나쁜 순서의 결과: {low}")
assert low == 2
print("PASS fork 10 / clone 11, 순서 20가지 중 18가지에서 갱신 손실, lock inc 는 항상 2 임을 확인했다")
