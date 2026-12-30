# 16주차 · DNS 캐시의 만료 경계, 위임 캐시, 적중률, 여러 단계의 캐시
import math
import random

RECEIVED, TTL = 100, 30                          # 답을 받은 시각과 유효 시간(초)
TIMES = [100, 115, 129, 130, 131]
STUB_MS = 2                                      # 응용 ↔ 재귀 리졸버 왕복
SERVERS = [("루트", 20), ("TLD", 30), ("권한 서버", 30)]
LOOKUPS = ["www.example.com", "api.example.com", "www.example.com"]
INTERVAL, QUERIES, SEED = 10, 12000, 7           # 평균 질의 간격(초), 질의 수, 난수 시드
STAGES = 3                                       # 이어진 캐시의 수


def cached(now, received, ttl): return received <= now < received + ttl


def lookup(name, cache):                         # 캐시에 있는 가장 가까운 위임부터 묻는다
    host, domain = name.split(".", 1)
    top = domain.split(".")[-1]
    skip = 3 if name in cache else 2 if domain in cache else 1 if top in cache else 0
    steps = SERVERS[skip:]
    cache.update((name, domain, top))
    return STUB_MS + sum(ms for _, ms in steps), [server for server, _ in steps]


def hit_rate(times, ttl):                        # 실패하면 그 시각에 새로 저장한다
    stored, hits = None, 0
    for t in times:
        if stored is not None and cached(t, stored, ttl):
            hits += 1
        else:
            stored = t
    return hits / len(times)


def forward_ttl(now, expires, ttl):              # 아래 캐시에 알려 주는 TTL: 남은 시간
    return expires - now


def chain(stages):                               # 캐시마다 만료 1초 전에 아래 캐시가 물어 간다
    expires, result = RECEIVED + TTL, [RECEIVED + TTL]
    for _ in range(stages - 1):
        now = expires - 1
        expires = now + forward_ttl(now, expires, TTL)
        result.append(expires)
    return result


print(f"[1] 시각 {RECEIVED}에 TTL {TTL}으로 저장 → 만료 시각 {RECEIVED + TTL}")
for t in TIMES:
    hit = cached(t, RECEIVED, TTL)
    print(f"  시각 {t}: 남은 TTL {max(0, RECEIVED + TTL - t):2d} → {'적중' if hit else '만료, 다시 조회'}")

print("[2] 캐시가 빈 재귀 리졸버에 차례로 질의")
cache, costs = set(), []
for name in LOOKUPS:
    cost, asked = lookup(name, cache)
    costs.append(cost)
    print(f"  {name}: {cost}ms, 물어본 서버 {', '.join(asked) or '없음'}")

print(f"[3] 평균 {INTERVAL}초마다 질의, TTL {TTL}초일 때의 적중률")
rng, now, poisson = random.Random(SEED), 0.0, []
for _ in range(QUERIES):
    now += -math.log(1 - rng.random()) * INTERVAL
    poisson.append(now)
regular = hit_rate([i * INTERVAL for i in range(QUERIES)], TTL)
measured, theory = hit_rate(poisson, TTL), TTL / INTERVAL / (1 + TTL / INTERVAL)
print(f"  규칙적인 질의 {regular:.3f}")
print(f"  무작위 질의   {measured:.3f}, 이론 rT/(1+rT) = {theory:.3f}")

ends = chain(STAGES)
print(f"[4] 이어진 캐시 {STAGES}개의 만료 시각: {ends}")

assert [cached(t, 100, 30) for t in (129, 130, 131)] == [True, False, False]
period = -(-TTL // INTERVAL)                     # 규칙적이면 ceil(T/간격)번마다 한 번 실패한다
assert abs(regular - (1 - 1 / period)) < 0.001 and abs(measured - theory) < 0.02
assert costs == [82, 32, 2]
assert ends == [RECEIVED + TTL] * STAGES, "옛 답이 원래 만료 시각 뒤에도 쓰인다"
print(f"PASS {RECEIVED + TTL - 1} 적중·{RECEIVED + TTL} 만료, 조회 {costs}ms, 적중률 {regular:.3f}·{measured:.3f}")
