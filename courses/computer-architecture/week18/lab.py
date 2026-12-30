# 18주차 · 기말 발표: 두 캐시의 동작이 같은지 확인하고 적중 차이를 시간의 주장으로 바꾼다
from fractions import Fraction
from math import prod

MEMORY, ADDRESSES = {0: 3, 8: 4}, [0, 8, 0, 0]   # 두 실행에 똑같이 주는 데이터와 접근 순서
SLOTS, BLOCK_BYTES = 2, 4
PENALTIES = (0, 10, 100, 1000)               # 미스가 났을 때 더 드는 사이클
PENALTY, OTHER = 10, 100                     # 보고할 미스 비용, 메모리와 무관한 사이클
CLOCK_PERCENT = 5                            # 2-way 로 바꿀 때 길어지는 클록 주기(%)
OLD, NEW = {"X": 10, "Y": 10}, {"X": 5, "Y": 20}   # 두 프로그램의 옛 설계와 새 설계의 시간


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


direct = {'register': 13, 'hits': 1}         # 발표할 두 결과의 요약
associative = {'register': 13, 'hits': 2}
check(direct['register'], associative['register'])
check(associative['hits'] - direct['hits'], 1)


def measure(sets, ways):                     # 요약을 실제로 만들어 낸다. 값까지 담는 LRU 캐시로 주소열을 읽어 더한다
    lines, register, log = [[] for _ in range(sets)], 0, []
    for address in ADDRESSES:
        block = address // BLOCK_BYTES
        entries = lines[block % sets]        # (블록 번호, 값) 을 오래된 것부터 둔다
        found = next((e for e in entries if e[0] == block), None)
        log.append(found is not None)
        if found:
            entries.remove(found)
        elif len(entries) == ways:
            entries.pop(0)
        entries.append(found or (block, MEMORY[address]))
        register += entries[-1][1]
    return {'register': register, 'hits': sum(log)}, log


def cycles(result, penalty, other=0):        # 적중이든 미스든 1사이클, 미스에는 penalty 가 더 든다
    return other + len(ADDRESSES) + (len(ADDRESSES) - result['hits']) * penalty


one, log_one = measure(SLOTS, 1)
two, log_two = measure(SLOTS // 2, 2)
print("순서  주소  직접 매핑  2-way LRU")
for k, (address, a, b) in enumerate(zip(ADDRESSES, log_one, log_two), 1):
    print(f"{k:3d} {address:5d}   {'적중' if a else '미스'}      {'적중' if b else '미스'}{'   ← 다른 접근' if a != b else ''}")
print(f"직접 매핑 {one}\n2-way LRU {two}")
assert one['register'] == two['register'] == sum(MEMORY[a] for a in ADDRESSES), "동작이 다르면 성능을 비교할 수 없다"
assert (one, two) == (direct, associative), "발표할 요약이 실제 실행과 다르다"
print(f"미스 비용   직접 매핑   2-way   향상률   다른 일 {OTHER}사이클을 더한 향상률")
for penalty in PENALTIES:
    a, b = cycles(one, penalty), cycles(two, penalty)
    print(f"{penalty:7d} {a:10d} {b:9d} {a / b:8.3f} {(a + OTHER) / (b + OTHER):12.3f}")
limit = Fraction(len(ADDRESSES) - one['hits'], len(ADDRESSES) - two['hits'])
print(f"미스 비용이 아무리 커도 향상률은 미스 수의 비 {float(limit):.2f} 를 넘지 못한다")
assert all(Fraction(cycles(one, p), cycles(two, p)) < limit for p in PENALTIES)
a, b = cycles(one, PENALTY, OTHER), Fraction(cycles(two, PENALTY, OTHER) * (100 + CLOCK_PERCENT), 100)
even = (Fraction(a, cycles(two, PENALTY, OTHER)) - 1) * 100
print(f"클록이 {CLOCK_PERCENT}% 길어지면 {a} 대 {float(b):.1f}, 손익분기는 {float(even):.1f}%")
assert (a > b) == (CLOCK_PERCENT < even)     # 두 가지로 구한 판정이 같아야 한다
assert a > b, "적중은 늘었지만 실행 시간은 줄지 않았다"
print("요약 방법        새 설계의 향상률   기준을 바꾼 옛 설계의 향상률")
forward, backward = [Fraction(OLD[k], NEW[k]) for k in OLD], [Fraction(NEW[k], OLD[k]) for k in OLD]
for name, f in (("산술평균", lambda r: float(sum(r)) / len(r)), ("기하평균", lambda r: float(prod(r)) ** (1 / len(r)))):
    print(f"{name} {f(forward):16.2f} {f(backward):22.2f}")
old, new = sum(OLD.values()), sum(NEW.values())
print(f"총시간   {old / new:16.2f} {new / old:22.2f}")
print(f"PASS 레지스터 {one['register']} 은 같고 적중은 {one['hits']}회와 {two['hits']}회, 시간은 {a} 대 {float(b):.1f} 이다")
