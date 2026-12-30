# 7주차 · 숨은 단말, 매체 감지, 백오프
from itertools import product

links = {frozenset("AB"), frozenset("BC")}   # 서로 신호가 닿는 쌍
START = {"A": 0, "C": 2}                     # 보낼 데이터가 생긴 시각 (슬롯)
LENGTH = 4                                   # 프레임 길이 (슬롯)
STATIONS, WINDOWS = 10, [2, 8, 16, 32, 64]   # 백오프 경쟁 단말 수와 창 크기


def hidden_pair(receiver, sender_a, sender_b, links):
    return (
        frozenset((sender_a, receiver)) in links
        and frozenset((sender_b, receiver)) in links
        and frozenset((sender_a, sender_b)) not in links
    )


def carrier_sense(links):                    # 들리는 송신이 끝날 때까지 미룬다. (단말, 시작) 목록
    sent = []
    for name, start in sorted(START.items(), key=lambda item: item[1]):
        for other, begin in sent:
            if begin < start < begin + LENGTH and frozenset((name, other)) in links:
                start = begin + LENGTH       # 같은 슬롯에 시작한 송신은 미리 들을 수 없다
        sent.append((name, start))
    return sent


def show(title, links):
    hidden = hidden_pair("B", "A", "C", links)
    print(f"{title}: 숨은 단말 {'예' if hidden else '아니오'}")
    sent = carrier_sense(links)
    end = max(start for _, start in sent) + LENGTH
    at_b = [0] * end
    for name, start in sent:
        bar = "".join(name if start <= t < start + LENGTH else "." for t in range(end))
        print(f"  {name} 송신 {bar}  (원한 시각 {START[name]}, 시작 {start})")
        for t in range(start, start + LENGTH):
            at_b[t] += frozenset((name, "B")) in links
    print("  B 수신 " + "".join(".oX"[k] for k in at_b))
    collided = at_b.count(2)
    print(f"  겹친 슬롯 {collided}개 → " + ("ACK 없음, 둘 다 재전송" if collided else "두 프레임 모두 ACK"))
    (_, s1), (_, s2) = sent
    assert collided == max(0, LENGTH - abs(s1 - s2))          # 구간의 겹침 공식과 같다
    return collided


base = show("A-B, B-C 만 닿음", links)
more = show("A-C 도 닿음", links | {frozenset("AC")})


def unique_minimum(n, w):                    # 가장 작은 수를 고른 단말이 하나뿐일 확률
    return sum(n * (w - 1 - k) ** (n - 1) for k in range(w)) / w ** n


def enumerate_all(n, w):                     # 작은 경우는 모든 선택을 센다
    picks = list(product(range(w), repeat=n))
    return sum(p.count(min(p)) == 1 for p in picks) / len(picks)


print(f"\n백오프: 단말 {STATIONS}개가 0 ~ W-1 에서 하나씩 고른다")
for w in WINDOWS:
    print(f"  W={w:3d}: 한 단말만 먼저 보낼 확률 {unique_minimum(STATIONS, w):6.1%}")
for n, w in ((2, 4), (3, 4), (4, 5)):
    assert abs(unique_minimum(n, w) - enumerate_all(n, w)) < 1e-12
print(f"  단말 2개, W=4 에서 같은 수를 고를 확률 {1 - enumerate_all(2, 4):.0%}")

assert hidden_pair("B", "A", "C", links)
assert not hidden_pair("B", "A", "C", links | {frozenset("AC")})
print(f"PASS 두 송신자의 신호 도달 조건: 겹친 슬롯이 {base}개에서 {more}개가 되었다")
