# 15주차 · 서비스 워커의 캐시 전략 비교 — fetch 이벤트에서 캐시와 네트워크 중 무엇을 먼저 볼지 정하는 모형
PRECACHE = {"/offline.html": "오프라인 안내"}       # install 때 미리 넣어 두는 자원
TIMELINE = [                                         # (시각, 온라인인가, 서버의 /shows 판, 요청 주소)
    (1, True, "v1", "/shows"), (2, True, "v2", "/shows"), (3, False, "v2", "/shows"),
    (4, False, "v2", "/shows/9"), (5, True, "v2", "/shows"),
]

def network(online, version, counter):               # 실패하면 None (fetch 가 거부되는 경우)
    counter["요청"] += 1
    if not online:
        counter["실패"] += 1
        return None
    return version

def cache_first(url, online, version, cache, counter):
    if url in cache:
        return cache[url], "캐시"
    fresh = network(online, version, counter)
    if fresh:
        cache[url] = fresh
    return fresh, "네트워크"

def network_first(url, online, version, cache, counter):
    fresh = network(online, version, counter)
    if fresh:
        cache[url] = fresh
        return fresh, "네트워크"
    return cache.get(url), "캐시"

def stale_while_revalidate(url, online, version, cache, counter):
    cached = cache.get(url)
    fresh = network(online, version, counter)        # 응답은 캐시로 바로 주고, 뒤에서 캐시를 새로 채운다
    if fresh:
        cache[url] = fresh
    return (cached, "캐시") if cached else (fresh, "네트워크")

def network_only(url, online, version, cache, counter):
    return network(online, version, counter), "네트워크"

def simulate(strategy):
    cache, counter, rows = dict(PRECACHE), {"요청": 0, "실패": 0}, []
    for t, online, version, url in TIMELINE:
        body, source = strategy(url, online, version, cache, counter)
        if body is None:                             # 캐시에도 없고 네트워크도 안 되면 미리 넣어 둔 안내 화면
            body, source = (cache["/offline.html"], "대체") if strategy is not network_only else ("오류", "실패")
        rows.append((t, body, source, body in ("v1", "v2") and body != version))
    return rows, counter

STRATEGIES = {"cache-first": cache_first, "network-first": network_first,
              "stale-while-revalidate": stale_while_revalidate, "network-only": network_only}
print("시각별 응답 (서버의 /shows: t=1 v1, t=2 부터 v2 · t=3, 4 는 오프라인 · t=4 는 처음 보는 /shows/9)")
summary = {}
for name, strategy in STRATEGIES.items():
    rows, counter = simulate(strategy)
    stale = sum(old for _, _, _, old in rows)
    summary[name] = ([body for _, body, _, _ in rows], counter["요청"], stale)
    print(f"{name:<23}", "  ".join(f"t{t}:{body}({source})" for t, body, source, _ in rows))
print(f"\n{'전략':<22} 네트워크 시도  낡은 응답  오프라인에서 /shows")
for name, (bodies, requests, stale) in summary.items():
    print(f"{name:<24} {requests:^10} {stale:^9} {bodies[2]}")

assert summary["cache-first"] == (["v1", "v1", "v1", "오프라인 안내", "v1"], 2, 3)
assert summary["network-first"] == (["v1", "v2", "v2", "오프라인 안내", "v2"], 5, 0)
assert summary["stale-while-revalidate"] == (["v1", "v1", "v2", "오프라인 안내", "v2"], 5, 1)
assert summary["network-only"][0] == ["v1", "v2", "오류", "오류", "v2"]
print("PASS cache-first 는 요청 2번에 낡은 응답 3번, network-first 는 5번에 0번, SWR 은 5번에 1번; 캐시를 쓰는 전략은 오프라인에서도 응답했다")
