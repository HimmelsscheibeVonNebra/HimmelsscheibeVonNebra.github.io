# 11주차 실습: 리팩터링 전후의 동작을 특성화 시험(입력 36가지)으로 고정한다
from itertools import product

def charge_before(hours, member, weekend):        # 코드 스멜: 중복, 깊은 중첩, 매직 넘버
    t = 0
    if member == "student":
        if weekend:
            t = hours * 1000 * 12 // 10
            if hours >= 3:
                t = t * 9 // 10
        else:
            t = hours * 1000
            if hours >= 3:
                t = t * 9 // 10
    else:
        if weekend:
            t = hours * 1500 * 12 // 10
            if hours >= 3:
                t = t * 9 // 10
        else:
            t = hours * 1500
            if hours >= 3:
                t = t * 9 // 10
    return t

HOURLY_RATE = {"student": 1000}
DEFAULT_RATE = 1500
LONG_STAY_HOURS = 3

def base_price(hours, member):                    # 함수 추출 + 조건문을 표로 바꾸기
    return hours * HOURLY_RATE.get(member, DEFAULT_RATE)

def charge_after(hours, member, weekend):
    price = base_price(hours, member)
    if weekend:
        price = price * 12 // 10                  # 주말 20% 할증
    if hours >= LONG_STAY_HOURS:
        price = price * 9 // 10                   # 3시간 이상 10% 할인
    return price

def charge_wrong(hours, member, weekend):         # '정리하다가' 경계를 바꿔 버린 판
    price = base_price(hours, member)
    if weekend:
        price = price * 12 // 10
    if hours > LONG_STAY_HOURS:
        price = price * 9 // 10
    return price

CASES = list(product(range(1, 7), ["student", "staff", "guest"], [False, True]))
pinned = {case: charge_before(*case) for case in CASES}   # 지금의 동작을 그대로 기록한다

print("시간 회원    주말  | 기존  | 리팩터링 | 잘못된 판")
for case in CASES:
    if case[1] == "student" and case[0] in (2, 3, 4):
        h, m, w = case
        print(f"{h:4d} {m:7s} {str(w):5s} | {pinned[case]:5d} | {charge_after(*case):8d} | {charge_wrong(*case):6d}")

diff_after = [c for c in CASES if charge_after(*c) != pinned[c]]
diff_wrong = [c for c in CASES if charge_wrong(*c) != pinned[c]]
print(f"시험 {len(CASES)}건: 리팩터링 판 불일치 {len(diff_after)}건, 잘못된 판 불일치 {len(diff_wrong)}건")
print("잘못된 판이 걸린 입력의 시간:", sorted({c[0] for c in diff_wrong}))
assert len(CASES) == 36 and diff_after == []
assert len(diff_wrong) == 6 and {c[0] for c in diff_wrong} == {3}
assert pinned[3, "student", True] == 3240 and charge_wrong(3, "student", True) == 3600
print("PASS 36건 모두 동작 보존, 경계를 바꾼 판은 3시간 입력 6건에서 잡힌다")
