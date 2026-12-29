# 2주차 실습: 스프린트 번다운 표와 속도(velocity) 기반 출시 예측
import math

PAST_VELOCITY = [18, 23, 20]                  # 지난 스프린트에서 완료한 스토리 포인트
BACKLOG = 110                                 # 이번 스프린트 시작 시점에 남은 전체 포인트
COMMITTED = 20                                # 이번 스프린트에 넣은 포인트
DONE_PER_DAY = [0, 3, 0, 2, 5, 0, 0, 3, 5, 0]  # 날마다 '완료' 판정을 받은 포인트 (10일)

days = len(DONE_PER_DAY)
remaining = COMMITTED
behind = []
print("일차 | 완료 | 남은 일 | 이상선 | 차이")
print(f"   0 |    - | {remaining:7d} | {COMMITTED:6.1f} |")
for day, done in enumerate(DONE_PER_DAY, start=1):
    remaining -= done
    ideal = COMMITTED * (days - day) / days   # 매일 같은 양을 끝낸다고 본 직선
    gap = remaining - ideal
    if gap > 0:
        behind.append(day)
    print(f"{day:4d} | {done:4d} | {remaining:7d} | {ideal:6.1f} | {gap:+5.1f}")

velocity = COMMITTED - remaining              # 끝난 것만 센다. 90% 한 스토리는 0점
print(f"이번 스프린트 속도 {velocity}, 넘어간 포인트 {remaining}, 이상선보다 늦은 날 {behind}")
assert velocity == sum(DONE_PER_DAY) == 18 and remaining == 2
assert behind == [1, 2, 3, 4, 6, 7, 8, 10]

history = PAST_VELOCITY + [velocity]
left = BACKLOG - velocity
average = sum(history) / len(history)
print(f"속도 기록 {history}, 평균 {average:.2f}, 남은 백로그 {left}")
forecast = {}
for name, v in (("비관(최저 속도)", min(history)), ("평균 속도", average), ("낙관(최고 속도)", max(history))):
    forecast[name] = math.ceil(left / v)
    print(f"  {name:10s} {v:5.2f} 포인트/스프린트 → 앞으로 {forecast[name]} 스프린트")

assert average == 19.75 and left == 92
assert list(forecast.values()) == [6, 5, 4]
print("PASS 속도 18, 남은 92포인트는 4~6 스프린트(평균 속도로 5)")
