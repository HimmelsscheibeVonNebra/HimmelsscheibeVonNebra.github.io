# 3주차 모형: switch 의 두 형식(fall-through 와 화살표), 학점 분기, 숫자 맞히기의 반복 횟수
# Java 문장을 그대로 실행하지 않고, case 목록을 자료로 두어 실행 흐름만 흉내 낸다.
SCORES = [85, 90, 59, 100, 70]
MAX_TRIES = 7

# 전통 switch: (레이블들, 출력할 글자, break 가 있는가)
OLD_SWITCH = [((10, 9), "A", True), ((8,), "B", True), ((7,), "C", False),   # C 에 break 를 빼먹었다
              ((6,), "D", True), (("default",), "F", True)]

def run_old_switch(value, cases):
    """맞는 case 에서 시작해 break 를 만날 때까지 아래로 떨어진다."""
    out, running = [], False
    for labels, text, has_break in cases:
        if not running and (value in labels or "default" in labels):
            running = True
        if running:
            out.append(text)
            if has_break:
                break
    return out

def grade_arrow(score):
    """화살표 switch 식: case 하나만 실행되고 값을 돌려준다."""
    table = {10: "A", 9: "A", 8: "B", 7: "C", 6: "D"}
    return table.get(score // 10, "F")

def grade_if(score):
    for limit, g in ((90, "A"), (80, "B"), (70, "C"), (60, "D")):   # 큰 값부터 검사
        if score >= limit:
            return g
    return "F"

print("점수  score/10  if-else  화살표 switch  전통 switch(C 에 break 없음)")
for sc in SCORES:
    old = run_old_switch(sc // 10, OLD_SWITCH)
    print(f"{sc:>4}  {sc // 10:>8}  {grade_if(sc):^7}  {grade_arrow(sc):^13}  {''.join(old)}")
    assert grade_if(sc) == grade_arrow(sc)
assert [grade_if(s) for s in (85, 90, 59)] == ["B", "A", "F"]
assert run_old_switch(7, OLD_SWITCH) == ["C", "D"]          # fall-through
assert all(grade_if(s) == grade_arrow(s) for s in range(0, 101))

def tries_needed(answer, lo=1, hi=100):
    """가운데 값을 부르고 UP/DOWN 힌트로 범위를 좁힐 때 걸리는 횟수."""
    tries = 0
    while True:
        guess = (lo + hi) // 2
        tries += 1
        if guess == answer:
            return tries
        if guess < answer:
            lo = guess + 1          # UP
        else:
            hi = guess - 1          # DOWN
        assert lo <= hi, "경계 오류(off-by-one)"

counts = [tries_needed(a) for a in range(1, 101)]
print("횟수별 정답 개수:", {t: counts.count(t) for t in sorted(set(counts))})
print("정답 37을 찾는 횟수:", tries_needed(37), "/ 가장 오래 걸리는 횟수:", max(counts))
assert max(counts) == MAX_TRIES and 2**MAX_TRIES > 100
print("PASS 85=B 90=A 59=F, fall-through 는 CD, 1~100 은 7번 안에 맞힌다")
