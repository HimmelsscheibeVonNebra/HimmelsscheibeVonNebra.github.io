# 15주차 실습: cgroup v2 의 cpu.max, memory.max, pids.max 과금 시뮬레이터 (모형)
PERIOD_US = 100_000                       # cpu.max 의 주기 100ms
MIB = 1024 ** 2

def cpu_max(cpus):                        # --cpus 1.5 -> "150000 100000"
    return int(cpus * PERIOD_US), PERIOD_US

def run_cpu(quota, period, demand, periods):
    """주기마다 demand 마이크로초를 쓰려는 작업을 quota 로 제한했을 때의 cpu.stat."""
    stat = {"usage_usec": 0, "nr_periods": periods, "nr_throttled": 0, "unmet_usec": 0}
    for _ in range(periods):
        stat["usage_usec"] += min(demand, quota)
        if demand > quota:                # 할당량을 다 쓰면 다음 주기까지 멈춘다
            stat["nr_throttled"] += 1
            stat["unmet_usec"] += demand - quota
    return stat

class Cgroup:
    def __init__(self, name, parent=None, memory_max=None, pids_max=None):
        self.name, self.parent, self.memory_max, self.pids_max = name, parent, memory_max, pids_max
        self.memory_current = self.pids_current = self.oom_kill = 0

    def chain(self):                      # 자신에서 루트까지: 한도는 모든 조상에서 함께 검사된다
        return [self] + (self.parent.chain() if self.parent else [])

    def charge(self, nbytes):
        for group in self.chain():
            if group.memory_max is not None and group.memory_current + nbytes > group.memory_max:
                group.oom_kill += 1       # 모형: 회수 없이 바로 OOM 으로 처리한다
                return f"OOM({group.name})"
        for group in self.chain():
            group.memory_current += nbytes
        return "ok"

    def fork(self):
        for group in self.chain():
            if group.pids_max is not None and group.pids_current + 1 > group.pids_max:
                return f"EAGAIN({group.name})"
        for group in self.chain():
            group.pids_current += 1
        return "ok"

print("--cpus  cpu.max          1초 동안 사용(us) 주기 throttled 못 쓴 요구(us)")
stats = {}
for cpus, demand in [(0.5, 100_000), (1.5, 200_000), (0.5, 30_000)]:
    quota, period = cpu_max(cpus)
    stats[(cpus, demand)] = s = run_cpu(quota, period, demand, periods=10)
    print(f"{cpus:<7} {quota:>6} {period:<9} {s['usage_usec']:>16} {s['nr_periods']:>4} {s['nr_throttled']:>9} {s['unmet_usec']:>13}")
assert cpu_max(1.5) == (150_000, 100_000)
assert stats[(0.5, 100_000)] == {"usage_usec": 500_000, "nr_periods": 10, "nr_throttled": 10, "unmet_usec": 500_000}
assert stats[(1.5, 200_000)]["usage_usec"] == 1_500_000 and stats[(0.5, 30_000)]["nr_throttled"] == 0

docker = Cgroup("docker", memory_max=96 * MIB)
web = Cgroup("web", docker, memory_max=64 * MIB, pids_max=5)      # --memory 64m --pids-limit 5
job = Cgroup("job", docker, memory_max=64 * MIB)
results = [web.charge(16 * MIB) for _ in range(5)]
print("web 이 16MiB 씩 5번 요구:", results, "· memory.current", web.memory_current, "· oom_kill", web.oom_kill)
assert web.memory_max == 67108864 and results == ["ok"] * 4 + ["OOM(web)"] and web.memory_current == 67108864
forks = [web.fork() for _ in range(6)]
print("web 이 프로세스 6개 생성:", forks)
assert forks == ["ok"] * 5 + ["EAGAIN(web)"] and web.pids_current == 5
job_results = [job.charge(16 * MIB) for _ in range(3)]
print("job 이 16MiB 씩 3번 요구:", job_results, "· 부모 docker 의 memory.current", docker.memory_current)
assert job_results == ["ok", "ok", "OOM(docker)"] and job.memory_current == 32 * MIB
assert docker.memory_current == 96 * MIB and docker.oom_kill == 1 and job.oom_kill == 0
print("PASS cpu.max 50000/100000 은 1초에 0.5초만 쓰게 하고, 64MiB 한도는 다섯 번째 16MiB 에서 걸린다")
