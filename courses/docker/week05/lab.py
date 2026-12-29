# 5주차 실습: 컨테이너 상태 기계와 재시작 백오프 (moby 의 State 를 단순화한 모형)
class Container:
    def __init__(self):
        self.running = self.paused = self.restarting = self.removing = self.dead = False
        self.started_at, self.pid, self.exit_code, self.restart_count = None, 0, 0, 0

    def state(self):                       # 문자열은 저장하지 않고 필드에서 계산한다. 순서가 우선순위다.
        if self.running:
            return "paused" if self.paused else "restarting" if self.restarting else "running"
        if self.removing:
            return "removing"
        if self.dead:
            return "dead"
        return "created" if self.started_at is None else "exited"

    def start(self, now, pid, from_restart=False):
        if self.running and not (from_restart and self.restarting):
            raise RuntimeError("이미 실행 중이다")
        self.running, self.restarting, self.pid, self.started_at, self.exit_code = True, False, pid, now, 0

    def pause(self, on=True):
        if not self.running or self.restarting or self.paused == on:
            raise RuntimeError("일시 정지 상태를 바꿀 수 없다")
        self.paused = on

    def exited(self, code, restart):       # restart 가 참이면 SetRestarting, 아니면 SetStopped
        self.pid, self.exit_code, self.paused = 0, code, False
        self.running = self.restarting = restart
        self.restart_count += restart

def should_restart(policy, maximum, exit_code, manually_stopped, restart_count):
    return {"always": True, "unless-stopped": not manually_stopped,
            "on-failure": exit_code != 0 and (maximum == 0 or restart_count < maximum)}.get(policy, False)

def next_wait(previous_ms, ran_seconds):  # 100ms 에서 시작해 2배씩, 상한 1분, 10초 이상 돌았으면 처음으로
    wait = 100 if previous_ms == 0 or ran_seconds >= 10 else previous_ms * 2
    return min(wait, 60_000)

c, log = Container(), []
log.append(c.state()); c.start(now=1, pid=4242)
log.append(c.state()); c.pause()
log.append(c.state()); c.pause(False); c.exited(0, restart=False)
log.append(c.state())
print("대표 전이:", " -> ".join(log))
assert log == ["created", "running", "paused", "exited"]
for label, action in [("created 에서 pause", lambda x: x.pause()), ("exited 에서 pause", lambda x: c.pause()),
                      ("running 에서 start", lambda x: (x.start(1, 1), x.start(2, 2)))]:
    try:
        action(Container()); raise AssertionError(label)
    except RuntimeError as error:
        print(f"거부: {label} - {error}")
job, wait, waits, runs = Container(), 0, [], 0     # --restart=on-failure:3, 뜨자마자 종료 코드 1
job.start(now=0, pid=100); runs += 1
while True:
    restart = should_restart("on-failure", 3, 1, False, job.restart_count)
    job.exited(1, restart)
    print(f"  실행 {runs}회째 종료 -> {job.state():10} RestartCount={job.restart_count} Pid={job.pid}")
    if not restart:
        break
    wait = next_wait(wait, ran_seconds=0); waits.append(wait)
    job.start(now=runs, pid=100 + runs, from_restart=True); runs += 1
print("on-failure:3 의 실행 횟수:", runs, "· 대기(ms):", waits)
assert (runs, waits, job.state(), job.restart_count) == (4, [100, 200, 400], "exited", 3)
series = [100]
while len(series) < 12:
    series.append(next_wait(series[-1], ran_seconds=0))
print("always 로 계속 실패할 때 대기(ms):", series)
assert series[9:] == [51200, 60000, 60000] and next_wait(51200, ran_seconds=15) == 100
assert should_restart("unless-stopped", 0, 137, True, 0) is False and should_restart("no", 0, 1, False, 0) is False
print("PASS created/exited 는 StartedAt 으로 갈리고, on-failure:3 은 4번 실행되며, 백오프는 1분에서 멈춘다")
