# 3주차 실습: 인수 기준(Given/When/Then)을 실행 가능한 표로 쓰고 스토리와의 추적성을 검사한다
OPEN, CLOSE, MAX_HOURS = 9, 22, 2        # 운영 시간 9~22시, 한 번에 최대 2시간


def reserve(bookings, user, room, start, end):
    """예약 요청을 판정한다. bookings 는 (사용자, 방, 시작, 끝) 목록, 시간은 [시작, 끝)"""
    if not (OPEN <= start < end <= CLOSE):
        return "거절: 운영 시간 밖"
    if end - start > MAX_HOURS:
        return "거절: 최대 시간 초과"
    if any(r == room and s < end and start < e for _, r, s, e in bookings):
        return "거절: 시간 겹침"
    return "확정"


STORIES = {
    "US1": "학생으로서 빈 스터디룸을 예약해 모임 장소를 확보하고 싶다",
    "US2": "학생으로서 이미 예약된 시간은 거절당해 이중 예약을 피하고 싶다",
    "US3": "관리자로서 한 번에 2시간까지만 허용해 방을 고르게 쓰게 하고 싶다",
    "US4": "학생으로서 예약을 취소해 다른 사람이 쓰게 하고 싶다",
}
EXISTING = [("kim", "A", 10, 12)]        # Given: 김이 A실 10~12시를 예약해 둔 상태
CRITERIA = [                             # (기준, 스토리, When: 요청, Then: 기대 결과)
    ("AC1", "US1", ("lee", "A", 13, 15), "확정"),
    ("AC2", "US1", ("lee", "B", 10, 12), "확정"),
    ("AC3", "US1", ("lee", "A", 8, 10), "거절: 운영 시간 밖"),
    ("AC4", "US2", ("lee", "A", 11, 13), "거절: 시간 겹침"),
    ("AC5", "US2", ("lee", "A", 12, 14), "확정"),
    ("AC6", "US3", ("lee", "B", 13, 16), "거절: 최대 시간 초과"),
]

print("기준 | 스토리 | When (사용자, 방, 시작, 끝)  | Then 기대 → 실제")
covered = {}
for ac, story, request, expected in CRITERIA:
    actual = reserve(EXISTING, *request)
    ok = actual == expected
    covered.setdefault(story, []).append(ok)
    print(f"{ac}  | {story}    | {str(request):27s} | {expected} → {actual} {'OK' if ok else 'FAIL'}")
    assert ok, ac

print("추적표: 스토리 → 인수 기준 수")
untested = []
for story, text in STORIES.items():
    n = len(covered.get(story, []))
    print(f"  {story} {n}개  {text}" + ("   <- 기준 없음" if n == 0 else ""))
    if n == 0:
        untested.append(story)
ratio = (len(STORIES) - len(untested)) / len(STORIES)
print(f"인수 기준이 있는 스토리 {len(STORIES) - len(untested)}/{len(STORIES)} = {ratio:.0%}")
assert untested == ["US4"] and ratio == 0.75
print("PASS 인수 기준 6개 통과, 기준이 없는 스토리는 US4 하나(추적률 75%)")
