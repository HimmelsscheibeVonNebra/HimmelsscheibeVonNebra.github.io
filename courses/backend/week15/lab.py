# 15주차 · 추적 번호가 붙은 JSON 로그, 요청 지표(오류율·백분위 지연), 헬스 체크, 부하 모형
import json
import math

# (경로, 상태 코드, 처리 시간 ms) — 서버가 받은 요청 20개라고 본다
REQUESTS = [("/shows", 200, 12), ("/shows", 200, 15), ("/shows/3", 200, 9), ("/reservations", 201, 48),
            ("/shows", 200, 11), ("/reservations", 409, 31), ("/shows/9", 404, 6), ("/shows", 200, 14),
            ("/reservations", 201, 52), ("/reservations", 500, 240), ("/shows", 200, 13), ("/shows/3", 200, 8),
            ("/reservations", 201, 45), ("/shows", 200, 16), ("/login", 401, 85), ("/login", 200, 90),
            ("/reservations", 500, 310), ("/shows", 200, 12), ("/shows/3", 200, 10), ("/reservations", 201, 50)]
logs, metrics = [], {"count": 0, "errors": 0, "latency": []}

def middleware(number, path, status, ms):            # 모든 요청이 지나가는 한곳에서 기록한다
    record = {"request_id": f"req-{number:04d}", "level": "ERROR" if status >= 500 else "INFO",
              "path": path, "status": status, "ms": ms}
    logs.append(json.dumps(record, ensure_ascii=False))      # 한 줄에 JSON 객체 하나
    metrics["count"] += 1
    metrics["errors"] += status >= 500               # 4xx 는 클라이언트 쪽 문제라 서버 오류율에 넣지 않는다
    metrics["latency"].append(ms)

def percentile(values, q):                           # 최근접 순위 방식
    ordered = sorted(values)
    return ordered[math.ceil(q * len(ordered)) - 1]

for number, request in enumerate(REQUESTS, 1):
    middleware(number, *request)
for line in logs[8:11]:
    print(line)
errors = [json.loads(line)["request_id"] for line in logs if json.loads(line)["level"] == "ERROR"]
p50, p95, worst = (percentile(metrics["latency"], q) for q in (0.50, 0.95, 1.0))
mean = sum(metrics["latency"]) / metrics["count"]
print(f"\n요청 {metrics['count']}건, 오류율 {metrics['errors'] / metrics['count']:.0%}, ERROR 로그 {errors}")
print(f"지연 시간 평균 {mean:.2f}ms, p50 {p50}ms, p95 {p95}ms, 최대 {worst}ms")

def health(checks):                                  # 살아 있음: 프로세스가 응답하는가 / 준비됨: 의존 서비스까지 되는가
    ready = all(checks.values())
    return {"live": 200, "ready": 200 if ready else 503, "checks": checks}

healthy, degraded = health({"db": True, "redis": True}), health({"db": True, "redis": False})
print("\n헬스 체크:", healthy)
print("Redis 장애:", degraded)

# 부하 모형: 워커 W 개가 요청 하나에 S 초를 쓴다. 동시 사용자 N 명이 쉬지 않고 요청한다고 본다
WORKERS, SERVICE_SECONDS = 4, 0.05
print("\n동시 사용자  처리량(건/초)  응답 시간(ms)")
load = {}
for users in (1, 2, 4, 8, 16, 32):
    throughput = min(users, WORKERS) / SERVICE_SECONDS
    response_ms = users / throughput * 1000          # 줄 서서 기다리는 시간까지 포함
    load[users] = (round(throughput), round(response_ms))
    print(f"{users:>8} {load[users][0]:>12} {load[users][1]:>14}")
knee = max(u for u, (t, ms) in load.items() if ms == load[1][1])

assert json.loads(logs[9]) == {"request_id": "req-0010", "level": "ERROR", "path": "/reservations", "status": 500, "ms": 240}
assert (metrics["count"], metrics["errors"], errors) == (20, 2, ["req-0010", "req-0017"])
assert (p50, p95, worst, mean) == (15, 240, 310, 53.85)
assert healthy["ready"] == 200 and degraded == {"live": 200, "ready": 503, "checks": {"db": True, "redis": False}}
assert load[4] == (80, 50) and load[32] == (80, 400) and knee == 4
print("PASS 오류율 10%, p50 15ms, p95 240ms; 처리량은 80건/초에서 멈추고 그 뒤로는 응답 시간만 는다")
