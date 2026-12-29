# 14주차 실습: PID namespace 의 중첩과 번호 변환, nsexec 세 단계, UTS·mount 격리 (모형)
class PidNS:
    def __init__(self, name, parent=None, first=1):
        self.name, self.parent, self.next, self.table = name, parent, first, {}

class Proc:
    def __init__(self, name, ns, parent, uts, mounts):
        self.name, self.ns, self.child_ns, self.parent = name, ns, ns, parent
        self.uts, self.mounts, self.pids = uts, mounts, {}    # namespace 는 딕셔너리·리스트를 공유하는 것으로 표현
        level = ns
        while level:                       # 자기 namespace 와 모든 조상 namespace 에서 번호를 하나씩 받는다
            self.pids[level.name] = level.next
            level.table[level.next] = self
            level.next += 1
            level = level.parent

def clone(proc, name, clone_parent=False):
    """자식은 proc 의 pid_for_children(child_ns)에 태어난다. CLONE_PARENT 면 부모가 같아진다(형제)."""
    return Proc(name, proc.child_ns, proc.parent if clone_parent else proc, proc.uts, proc.mounts)

def unshare(proc, name):
    proc.child_ns = PidNS(name, parent=proc.ns)   # PID: 자신은 그대로, 앞으로 만들 자식만 새 namespace 로
    proc.uts = dict(proc.uts)                     # UTS: 호스트명 사본을 갖는다
    proc.mounts = list(proc.mounts)               # mount: 마운트 목록 사본을 갖는다

def translate(pid, src, dst):
    """src namespace 의 번호 pid 가 dst namespace 에서 몇 번인지. 보이지 않으면 None."""
    return src.table[pid].pids.get(dst.name)

host = PidNS("host", first=700)
host_uts, host_mounts = {"hostname": "vm"}, ["/", "/proc"]
runc = Proc("runc create", host, None, host_uts, host_mounts)
stage0 = clone(runc, "runc init stage-0")
stage1 = clone(stage0, "runc init stage-1", clone_parent=True)
unshare(stage1, "container")
stage2 = clone(stage1, "runc init stage-2", clone_parent=True)
container = stage1.child_ns
for p in (runc, stage0, stage1, stage2):
    print(f"{p.name:18} 번호 {p.pids}  부모 {p.parent.name if p.parent else '-'}")
assert stage1.pids == {"host": 702} and stage2.pids == {"container": 1, "host": 703}
assert stage0.parent is stage1.parent is stage2.parent is runc          # 셋은 형제다

stage2.uts["hostname"] = "web"             # sethostname
stage2.mounts[:] = ["/ (rootfs)", "/proc (새로 마운트)"]   # pivot_root 뒤의 마운트 목록
stage2.name = "nginx"                      # execve: 번호는 그대로, 프로그램만 바뀐다
worker = clone(stage2, "nginx worker")
shell = clone(worker, "sh (중첩 실험)")
unshare(shell, "nested")
inner = clone(shell, "sleep")
print("컨테이너에서 보이는 프로세스:", {pid: p.name for pid, p in container.table.items()})
print("호스트에서 보이는 프로세스 수:", len(host.table), "· sleep 의 번호:", inner.pids)
print("hostname: 호스트", host_uts["hostname"], "/ 컨테이너", stage2.uts["hostname"], "· 호스트 마운트", host_mounts)
assert {pid: p.name for pid, p in container.table.items()} == \
    {1: "nginx", 2: "nginx worker", 3: "sh (중첩 실험)", 4: "sleep"}
assert inner.pids == {"nested": 1, "container": 4, "host": 706}
assert translate(1, container, host) == 703 and translate(4, container, shell.child_ns) == 1
assert translate(700, host, container) is None      # 컨테이너에서 호스트의 프로세스는 번호가 없다
assert host_uts == {"hostname": "vm"} and host_mounts == ["/", "/proc"] and worker.uts is stage2.uts
print("PASS stage-2 는 호스트 703 = 컨테이너 1, 중첩된 sleep 은 번호가 세 개(1, 4, 706)")
