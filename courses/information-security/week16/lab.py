# 16주차 실습: 합성 로그에서 반복된 로그인 실패 탐지
import random
from collections import defaultdict, deque

WINDOW, THRESHOLD = 60, 5        # 규칙 1: 한 주소에서 60초 안에 실패 5회
SPRAY_WINDOW, SPRAY_USERS = 600, 5   # 규칙 2: 한 주소에서 600초 안에 서로 다른 계정 5개 실패


def make_log():
    """(시각, 주소, 계정, 성공 여부) 목록. 실제 시스템과 무관한 합성 자료다."""
    rng, log = random.Random(7), []
    for _ in range(40):                                     # 평소의 로그인: 가끔 한 번 틀린다
        log.append((rng.randrange(0, 900), f"10.0.0.{rng.randrange(2, 30)}", rng.choice(["mina", "joon", "sora"]), rng.random() > 0.1))
    log += [(100 + 4 * i, "203.0.113.7", "admin", False) for i in range(12)]          # 한 계정에 빠른 반복
    log += [(300 + 20 * i, "198.51.100.9", f"user{i:02d}", False) for i in range(8)]  # 여러 계정에 느린 시도
    log += [(600 + 5 * i, "192.0.2.44", "sora", False) for i in range(6)] + [(640, "192.0.2.44", "sora", True)]
    return sorted(log)


def detect(log):
    recent = defaultdict(deque)          # 주소 -> 최근 실패 시각
    sprayed = defaultdict(deque)         # 주소 -> 최근 실패 (시각, 계정)
    flagged, alerts = set(), []
    for t, ip, user, ok in log:
        if ok:
            if (ip, "반복 실패") in flagged and t - recent[ip][-1] <= WINDOW:
                alerts.append((t, ip, "실패 뒤 성공"))
            continue
        recent[ip].append(t)
        while recent[ip][0] <= t - WINDOW:
            recent[ip].popleft()
        sprayed[ip].append((t, user))
        while sprayed[ip][0][0] <= t - SPRAY_WINDOW:
            sprayed[ip].popleft()
        for kind, hit in (("반복 실패", len(recent[ip]) >= THRESHOLD),
                          ("여러 계정 시도", len({u for _, u in sprayed[ip]}) >= SPRAY_USERS)):
            if hit and (ip, kind) not in flagged:
                flagged.add((ip, kind))
                alerts.append((t, ip, kind))
    return alerts


log = make_log()
fails = defaultdict(int)
for _, ip, _, ok in log:
    fails[ip] += not ok
print(f"로그 {len(log)}줄, 실패 {sum(fails.values())}줄")
print("주소           실패 수")
for ip, n in sorted(fails.items(), key=lambda kv: -kv[1])[:5]:
    print(f"{ip:<14} {n}")

alerts = detect(log)
print("\n시각  주소           경보")
for t, ip, kind in alerts:
    print(f"{t:>4}  {ip:<14} {kind}")
assert alerts == [(116, "203.0.113.7", "반복 실패"), (380, "198.51.100.9", "여러 계정 시도"),
                  (620, "192.0.2.44", "반복 실패"), (640, "192.0.2.44", "실패 뒤 성공")]
assert not any(ip.startswith("10.") for _, ip, _ in alerts)          # 평소 사용자는 경보 없음
only_rate = [a for a in alerts if a[2] == "반복 실패"]
print(f"규칙 1만 쓰면 {len(only_rate)}건: 20초 간격의 느린 시도(198.51.100.9)는 빠져나간다")
print("PASS 경보 4건(반복 실패 2, 여러 계정 시도 1, 실패 뒤 성공 1), 내부 사용자 오탐 0건")
