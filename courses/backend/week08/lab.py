# 8주차 · 중간고사 실기 연습: 명세로 준 "공연 후기 API" 를 구현하고 명세표로 채점한다
# 검사 순서(명세): 인증 401 -> 입력 검증 422 -> 리소스 존재 404 -> 권한 403 / 중복 409
SHOWS = {1: "레미제라블", 2: "햄릿"}
TOKENS = {"t-kim": "kim", "t-lee": "lee"}            # 7주차의 토큰 검증을 표로 줄였다
reviews, last_id = {}, [0]                           # id -> {"show_id", "user", "rating", "comment"}

def api(method, path, token=None, body=None):
    seg = [s for s in path.split("/") if s]
    user = TOKENS.get(token)
    if method == "GET" and len(seg) == 3 and seg[0] == "shows" and seg[2] == "reviews":
        if not seg[1].isdigit():
            return 422, None
        if int(seg[1]) not in SHOWS:
            return 404, None
        return 200, [r for r in reviews.values() if r["show_id"] == int(seg[1])]
    if method == "POST" and len(seg) == 3 and seg[0] == "shows" and seg[2] == "reviews":
        if user is None:
            return 401, None
        rating = (body or {}).get("rating")
        if not seg[1].isdigit() or type(rating) is not int or not 1 <= rating <= 5 \
                or not isinstance(body.get("comment"), str):
            return 422, None
        show_id = int(seg[1])
        if show_id not in SHOWS:
            return 404, None
        if any(r["show_id"] == show_id and r["user"] == user for r in reviews.values()):
            return 409, None                         # 한 사람은 공연마다 후기 하나
        last_id[0] += 1
        reviews[last_id[0]] = {"show_id": show_id, "user": user, "rating": rating, "comment": body["comment"]}
        return 201, {"id": last_id[0], **reviews[last_id[0]]}
    if method == "DELETE" and len(seg) == 2 and seg[0] == "reviews":
        if user is None:
            return 401, None
        if not seg[1].isdigit():
            return 422, None
        if int(seg[1]) not in reviews:
            return 404, None
        if reviews[int(seg[1])]["user"] != user:
            return 403, None
        del reviews[int(seg[1])]
        return 204, None
    return 404, None

GOOD = {"rating": 5, "comment": "무대가 좋았다"}
SPEC = [  # (설명, 메서드, 경로, 토큰, 본문, 기대 상태 코드)
    ("후기 없는 공연 조회", "GET", "/shows/1/reviews", None, None, 200),
    ("없는 공연 조회", "GET", "/shows/9/reviews", None, None, 404),
    ("로그인 없이 작성", "POST", "/shows/1/reviews", None, GOOD, 401),
    ("별점 범위 밖", "POST", "/shows/1/reviews", "t-kim", {"rating": 6, "comment": "?"}, 422),
    ("없는 공연에 범위 밖 별점", "POST", "/shows/9/reviews", "t-kim", {"rating": 0, "comment": "?"}, 422),
    ("없는 공연에 작성", "POST", "/shows/9/reviews", "t-kim", GOOD, 404),
    ("정상 작성", "POST", "/shows/1/reviews", "t-kim", GOOD, 201),
    ("같은 공연에 또 작성", "POST", "/shows/1/reviews", "t-kim", GOOD, 409),
    ("다른 사람이 작성", "POST", "/shows/1/reviews", "t-lee", {"rating": 3, "comment": "보통"}, 201),
    ("남의 후기 삭제", "DELETE", "/reviews/1", "t-lee", None, 403),
    ("본인 후기 삭제", "DELETE", "/reviews/1", "t-kim", None, 204),
    ("지운 후기 다시 삭제", "DELETE", "/reviews/1", "t-kim", None, 404),
]

score = 0
print("번호 기대 실제 판정  경우")
for number, (label, method, path, token, body, expected) in enumerate(SPEC, 1):
    status, _ = api(method, path, token, body)
    score += status == expected
    print(f"{number:>3}  {expected}  {status}  {'통과' if status == expected else '실패'}  {method} {path} ({label})")

remaining = api("GET", "/shows/1/reviews")[1]
average = sum(r["rating"] for r in remaining) / len(remaining)
print(f"\n남은 후기 {len(remaining)}건, 평균 별점 {average:.1f}, 점수 {score}/{len(SPEC)}")
assert score == len(SPEC) == 12
assert [r["user"] for r in remaining] == ["lee"] and average == 3.0
print("PASS 명세 12항목을 모두 통과했고 남은 후기는 lee 의 1건")
