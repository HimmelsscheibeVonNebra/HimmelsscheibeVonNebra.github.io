# 8주차 실습: 동등 분할과 경곗값 분석으로 시험 입력을 만들고 결함 검출력을 비교한다
PARTITIONS = [                  # (최소, 최대, 기대 결과) - 예약 길이(분)의 명세
    (0, 29, "무효"), (30, 60, "기본"), (61, 120, "표준"), (121, 240, "장시간"), (241, 480, "무효"),
]


def spec(minutes):
    """명세를 그대로 옮긴 기준(오라클)"""
    return next(label for lo, hi, label in PARTITIONS if lo <= minutes <= hi)


def tier(minutes):
    """시험 대상 구현. 경계 하나에 결함이 있다."""
    if minutes < 30 or minutes > 240:
        return "무효"
    if minutes <= 60:
        return "기본"
    if minutes < 120:           # 결함: <= 여야 한다
        return "표준"
    return "장시간"


def representatives():
    return [(lo + hi) // 2 for lo, hi, _ in PARTITIONS]          # 분할마다 가운데 값 하나


def boundaries(width=0):
    values = set()
    for lo, hi, _ in PARTITIONS:
        for edge, inward in ((lo, 1), (hi, -1)):
            values.update(edge + inward * k for k in range(width + 1))
    return sorted(values)


def run(name, inputs):
    failures = [m for m in inputs if tier(m) != spec(m)]
    print(f"{name}: 입력 {len(inputs)}개 {inputs}")
    print(f"    실패 {len(failures)}건 {[(m, spec(m), tier(m)) for m in failures]}")
    return failures


print("분할   | 대표값 | 경곗값")
for (lo, hi, label), rep in zip(PARTITIONS, representatives()):
    print(f"{lo:3d}~{hi:3d} | {rep:6d} | {lo}, {hi}  → {label}")

a = run("동등 분할 대표값", representatives())
b = run("경곗값(2값)", boundaries())
c = run("경곗값(3값: 안쪽 이웃 포함)", boundaries(1))
assert representatives() == [14, 45, 90, 180, 360] and a == []
assert len(boundaries()) == 10 and b == [120]
assert len(boundaries(1)) == 20 and c == [120]
print("PASS 대표값 5개는 결함을 놓치고 경곗값 10개는 120분에서 결함을 찾는다")
