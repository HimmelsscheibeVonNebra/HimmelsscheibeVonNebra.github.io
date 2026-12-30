# 22주차 · 성공률과 중앙값, 타임아웃의 영향, 표본 수, 측정 방식의 차이
from itertools import product
from statistics import median

values = [12, 16, None, 14]                     # 완료 시간(ms), None 은 시간 초과
EXTRA_TIMEOUTS = 1                              # 뒤에 더할 시간 초과 건수
SERVICE = [12, 14, 16, 80, 90]                  # 타임아웃이 없을 때의 응답 시간(ms)
TIMEOUTS = [100, 50]
STALL, TOTAL, GAP, SLOW = 1000, 10000, 10, 100  # 멈춘 시간, 측정 시간, 요청 간격, 느림의 기준(ms)
OVER = float("inf")                             # 시간 초과는 어떤 값보다 크다고 둔다


def summary(records):
    successful = [value for value in records if value is not None]
    rate = len(successful) / len(records)
    whole = median([OVER if value is None else value for value in records])
    return len(successful), rate, median(successful) if successful else None, whole


def show(value):
    return "없음" if value is None else "초과" if value == OVER else f"{value:g}ms"


def report(title, records):
    count, rate, middle, whole = summary(records)
    print(f"  {title}: 성공 {count}/{len(records)} = {rate:.0%}, 성공 중앙값 {show(middle)}, 전체 중앙값 {show(whole)}")
    return count, rate, middle, whole


def covered(n):                                 # 표본이 참 중앙값의 양쪽에 모두 있는 경우를 센다
    return sum(len(set(sides)) == 2 for sides in product((0, 1), repeat=n)) / 2 ** n


def waits(send_times):                          # 멈춘 동안 보낸 요청은 멈춤이 끝날 때까지 기다린다
    return [max(0, STALL - t) for t in send_times]


print(f"[1] 기록 {values}")
print(f"  성공한 값을 정렬: {sorted(v for v in values if v is not None)}")
base = report("처음", values)
more = report(f"시간 초과 {EXTRA_TIMEOUTS}건 추가", values + [None] * EXTRA_TIMEOUTS)

print(f"[2] 같은 서비스 {SERVICE} 에 타임아웃만 바꾸기")
results = {limit: report(f"타임아웃 {limit}ms", [v if v <= limit else None for v in SERVICE]) for limit in TIMEOUTS}

print("[3] 표본의 최솟값과 최댓값 사이에 참 중앙값이 있을 확률")
for n in range(3, 8):
    print(f"  표본 {n}개: {covered(n):.3%}")
    assert covered(n) == 1 - 2 / 2 ** n         # 모든 경우를 센 값과 식의 비교
enough = next(n for n in range(2, 12) if covered(n) >= 0.95)
print(f"  95% 이상이 되는 가장 작은 표본 수: {enough}개")

print(f"[4] {TOTAL // 1000}초 중 처음 {STALL}ms 동안 멈춘 서비스, 대기가 {SLOW}ms 보다 길면 느림")
closed = waits([0] + list(range(STALL, TOTAL, GAP)))        # 응답을 받은 뒤에 다음 요청을 보낸다
opened = waits(range(0, TOTAL, GAP))                        # 정해진 시각마다 보낸다
slow = []
for title, w in (("응답 뒤에 보내는 측정기", closed), ("일정한 간격의 사용자", opened)):
    slow.append(sum(x > SLOW for x in w))
    print(f"  {title}: {len(w)}건 중 {slow[-1]}건 느림 ({slow[-1] / len(w):.1%})")

successful = [value for value in values if value is not None]
assert (len(successful), median(successful)) == (3, 14)
assert len(successful) / (len(values) + 1) == .6
assert base[2] == more[2] and more[1] <= base[1]            # 성공 중앙값은 그대로, 성공률만 내려간다
assert slow[1] == max(0, -(-(STALL - SLOW) // GAP))         # 멈춤이 SLOW 넘게 남은 시각의 수
wholes = {r[3] for r in results.values()}
assert len(wholes) == 1, "전체 중앙값이 시간 초과 구간에 들어갔다"
print(f"PASS 성공 {base[0]}건, 중앙값 {show(base[2])}, 성공률 {base[1]:.0%} → {more[1]:.0%}")
