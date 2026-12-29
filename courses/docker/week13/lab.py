# 13주차 실습: 프로세스 표로 보는 재부모화, subreaper, 종료 수거 (모형)
class Table:
    def __init__(self):
        self.procs = {1: {"name": "init", "parent": 0, "subreaper": False, "zombie": False, "status": None}}

    def spawn(self, pid, name, parent, subreaper=False):
        self.procs[pid] = {"name": name, "parent": parent, "subreaper": subreaper, "zombie": False, "status": None}

    def reaper_for(self, pid):             # 고아를 넘겨받을 프로세스: 가장 가까운 subreaper 조상, 없으면 1
        current = self.procs[pid]["parent"]
        while current != 1 and not self.procs[current]["subreaper"]:
            current = self.procs[current]["parent"]
        return current

    def exit(self, pid, status):           # 종료한 프로세스는 부모가 수거할 때까지 좀비로 남는다
        heir = self.reaper_for(pid)
        for child in self.procs.values():
            if child["parent"] == pid:
                child["parent"] = heir
        self.procs[pid].update(zombie=True, status=status)

    def wait(self, parent):                # wait4: 부모가 좀비 자식의 종료 상태를 가져간다
        done = [(pid, p["status"]) for pid, p in self.procs.items() if p["parent"] == parent and p["zombie"]]
        for pid, _ in done:
            del self.procs[pid]
        return done

    def show(self, title):
        print(title)
        for pid, p in sorted(self.procs.items()):
            flags = (" subreaper" if p["subreaper"] else "") + (f" 좀비({p['status']})" if p["zombie"] else "")
            print(f"  PID {pid:3} 부모 {p['parent']:3} {p['name']}{flags}")

def start_container(shim_is_subreaper):
    """shim 이 runc create 를 실행하고, runc 는 init 을 남기고 끝난다."""
    table = Table()
    table.spawn(100, "containerd", 1)
    table.spawn(200, "containerd-shim-runc-v2", 1, subreaper=shim_is_subreaper)
    table.spawn(250, "runc create", 200)
    table.spawn(300, "runc init", 250)     # 세 단계가 형제이므로 init 의 부모는 runc create 다
    table.exit(250, 0)
    events = [("runc create 종료", table.wait(200))]
    return table, events

table, events = start_container(shim_is_subreaper=True)
table.show("runc create 가 끝난 뒤 (shim 이 subreaper)")
assert table.procs[300]["parent"] == 200 and events[0][1] == [(250, 0)]

table.procs[300]["name"] = "nginx"         # runc start: execve 는 PID 를 바꾸지 않는다
table.exit(100, 0)                         # containerd 가 죽거나 재시작된다
table.wait(1)
print("containerd 종료 뒤 nginx 의 부모:", table.procs[300]["parent"], "· 살아 있는 PID:", sorted(table.procs))
assert 100 not in table.procs and table.procs[300]["zombie"] is False

table.exit(300, 137)                       # SIGKILL 로 끝남: 128 + 9
table.show("nginx 종료 직후")
reaped = table.wait(200)
task_exit = {"id": "web", "pid": reaped[0][0], "exit_status": reaped[0][1]}
print("shim 이 수거해 발행하는 이벤트: TaskExit", task_exit)
assert reaped == [(300, 137)] and 300 not in table.procs and task_exit["exit_status"] == 128 + 9

plain, _ = start_container(shim_is_subreaper=False)
plain.exit(300, 1)
print("subreaper 가 아니면 init 의 부모:", plain.procs[300]["parent"], "· shim 의 wait 결과:", plain.wait(200))
assert plain.procs[300]["parent"] == 1 and plain.wait(200) == [] and plain.wait(1) == [(300, 1)]
print("PASS runc 가 끝나면 init 은 shim(200)의 자식이 되고, 종료 코드 137 은 shim 이 수거한다")
