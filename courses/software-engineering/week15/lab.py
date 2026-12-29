# 15주차 실습: 장애 기록에서 MTBF·MTTR·가용도를 구하고 직렬·병렬 구성의 가용도를 계산한다
import math

PERIOD = 720                                   # 관측 기간 [시간] (30일)
OUTAGES = [(100, 102), (350, 351), (600, 603)]  # 예약 서버가 멈춘 구간 (시작, 복구)
WEB, DB = 0.999, 0.995                         # 다른 구성 요소의 가용도 (주어진 값)
HOURS_PER_YEAR = 8760

print("장애  시작  복구  수리 시간  직전 가동 시간")
last_up, uptimes = 0, []
for i, (down, up) in enumerate(OUTAGES, start=1):
    uptimes.append(down - last_up)
    print(f"{i:4d} {down:5g} {up:5g} {up - down:9g} {down - last_up:13g}")
    last_up = up

downtime = sum(up - down for down, up in OUTAGES)
uptime = PERIOD - downtime
mtbf = uptime / len(OUTAGES)                   # 고장 사이 평균 가동 시간
mttr = downtime / len(OUTAGES)                 # 평균 수리 시간
app = mtbf / (mtbf + mttr)
print(f"가동 {uptime}h, 정지 {downtime}h → MTBF {mtbf:.0f}h, MTTR {mttr:.0f}h, 가용도 {app:.5f}")
assert (uptime, downtime, mtbf, mttr) == (714, 6, 238, 2) and app == uptime / PERIOD


def series(*parts):                            # 하나라도 멈추면 전체가 멈춘다
    return math.prod(parts)


def parallel(*parts):                          # 모두 멈춰야 전체가 멈춘다 (고장이 독립이라고 가정)
    return 1 - math.prod(1 - a for a in parts)


single = series(WEB, app, DB)
doubled = series(WEB, parallel(app, app), DB)
print("구성                         가용도    연간 정지 시간")
for name, a in (("웹 → 서버 → DB", single), ("웹 → 서버 2대 병렬 → DB", doubled)):
    print(f"{name:24s} {a:.5f} {(1 - a) * HOURS_PER_YEAR:10.1f}h")
print(f"서버 2대 병렬 부분만의 가용도 {parallel(app, app):.5f}")

r24 = math.exp(-24 / mtbf)                     # 고장률이 일정하다는 가정에서의 신뢰도 R(t)
print(f"24시간 동안 한 번도 멈추지 않을 확률 R(24) = exp(-24/{mtbf:.0f}) = {r24:.3f}")

assert round(app, 5) == 0.99167 and round(single, 5) == 0.98572
assert round(parallel(app, app), 5) == 0.99993 and round(doubled, 5) == 0.99394
assert round((1 - single) * HOURS_PER_YEAR, 1) == 125.1 and round(r24, 3) == 0.904
print("PASS MTBF 238h, MTTR 2h, 가용도 0.99167, 직렬 0.98572 → 서버 이중화 0.99394")
