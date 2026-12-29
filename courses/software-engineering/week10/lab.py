# 10주차 실습: 시험 대역(스텁·페이크·스파이)으로 예약 서비스와 협력 객체의 통합을 시험한다
class FixedClock:                    # 스텁: 정해 둔 답만 돌려준다
    def __init__(self, hour):
        self.hour = hour
    def now(self):
        return self.hour

class MemoryRepo:                    # 페이크: 실제처럼 동작하는 가벼운 구현
    def __init__(self):
        self.rows = []
    def save(self, booking):
        self.rows.append(booking)
    def find(self, room):
        return [b for b in self.rows if b[1] == room]

class SpyNotifier:                   # 스파이: 호출을 기록한다. broken 이면 장애를 흉내 낸다
    def __init__(self, broken=False):
        self.calls, self.broken = [], broken
    def send(self, user, text):
        self.calls.append((user, text))
        if self.broken:
            raise ConnectionError("메일 서버 응답 없음")

class ReservationService:            # 시험 대상(SUT). 협력 객체는 생성자로 주입받는다
    def __init__(self, clock, repo, notifier):
        self.clock, self.repo, self.notifier, self.retry = clock, repo, notifier, []
    def reserve(self, user, room, start, end):
        if start <= self.clock.now():
            return "거절: 지난 시간"
        if any(s < end and start < e for _, _, s, e in self.repo.find(room)):
            return "거절: 겹침"
        self.repo.save((user, room, start, end))
        try:
            self.notifier.send(user, f"{room}실 {start}~{end}시 확정")
        except ConnectionError:
            self.retry.append(user)  # 알림 실패가 예약을 되돌리면 안 된다
            return "확정(알림 보류)"
        return "확정"

NOW = 13                             # 스텁 시계가 돌려줄 현재 시각
REQUESTS = [("kim", "A", 14, 16), ("lee", "A", 15, 17), ("lee", "A", 12, 13), ("lee", "B", 15, 17)]

def scenario(title, notifier):
    repo = MemoryRepo()
    service = ReservationService(FixedClock(NOW), repo, notifier)
    print(f"[{title}] 현재 {NOW}시")
    results = [service.reserve(*r) for r in REQUESTS]
    for request, result in zip(REQUESTS, results):
        print(f"    {str(request):22s} → {result}")
    print(f"    저장 {len(repo.rows)}건, 알림 호출 {len(notifier.calls)}회, 재시도 대기 {service.retry}")
    return results, repo, service

ok = SpyNotifier()
results, repo, service = scenario("정상 알림", ok)
assert results == ["확정", "거절: 겹침", "거절: 지난 시간", "확정"]
assert len(repo.rows) == 2 and service.retry == []
assert ok.calls == [("kim", "A실 14~16시 확정"), ("lee", "B실 15~17시 확정")]   # 거절에는 알림이 없다

down = SpyNotifier(broken=True)
results, repo, service = scenario("알림 장애 주입", down)
assert results == ["확정(알림 보류)", "거절: 겹침", "거절: 지난 시간", "확정(알림 보류)"]
assert len(repo.rows) == 2 and len(down.calls) == 2 and service.retry == ["kim", "lee"]
print("PASS 요청 4건 중 확정 2건, 알림 2회, 장애 주입 때도 저장 2건과 재시도 2건")
