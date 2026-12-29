# 16주차 · 기말 시연 점검: 한 학기 기능을 합친 작은 예매 서버에 시연 순서를 돌리고 평가표를 계산한다
import hashlib, hmac

SECRET = b"demo-secret"

def digest(text):                                    # 서명·해시 공용 (7주차의 솔트와 반복은 생략한 모형)
    return hmac.new(SECRET, text.encode(), hashlib.sha256).hexdigest()

class TicketApp:
    def __init__(self):
        self.users, self.reservations, self.idempotency, self.cache, self.db_reads = {}, {}, {}, None, 0
    def signup(self, email, password):
        if email in self.users:
            return 409, None
        self.users[email] = digest(email + ":" + password)
        return 201, {"email": email}
    def login(self, email, password):
        if not hmac.compare_digest(self.users.get(email, ""), digest(email + ":" + password)):
            return 401, None
        return 200, {"token": email + "." + digest(email)}
    def user_of(self, token):
        email, _, signature = (token or "").rpartition(".")
        return email if email and hmac.compare_digest(signature, digest(email)) else None
    def reserve(self, token, seat, key):
        user = self.user_of(token)
        if user is None:
            return 401, None
        if key in self.idempotency:                  # 10주차: 같은 요청이 다시 왔다 -> 저장한 응답
            return self.idempotency[key]
        if seat in self.reservations:                # 10주차: 좌석당 예매는 하나
            return 409, None
        self.reservations[seat] = user
        self.cache = None                            # 11주차: 데이터가 바뀌면 캐시를 지운다
        self.idempotency[key] = (201, {"seat": seat, "user": user})
        return self.idempotency[key]
    def reserved_count(self):                        # 11주차: 조회할 때 채우는 캐시
        if self.cache is None:
            self.db_reads += 1
            self.cache = len(self.reservations)
        return 200, {"reserved": self.cache}

app = TicketApp()
def token(name):                                     # 시연용: 로그인해서 받은 토큰
    return app.login(f"{name}@example.com", f"pw-{name}")[1]["token"]

DEMO = [  # (시연 단계, 호출, 기대 상태 코드)
    ("회원가입", lambda: app.signup("kim@example.com", "pw-kim"), 201),
    ("같은 메일로 다시 가입", lambda: app.signup("kim@example.com", "pw-kim"), 409),
    ("틀린 비밀번호 로그인", lambda: app.login("kim@example.com", "wrong"), 401),
    ("로그인", lambda: app.login("kim@example.com", "pw-kim"), 200),
    ("토큰 없이 예매", lambda: app.reserve(None, "A1", "k-0"), 401),
    ("A1 예매", lambda: app.reserve(token("kim"), "A1", "k-1"), 201),
    ("같은 멱등 키로 재전송", lambda: app.reserve(token("kim"), "A1", "k-1"), 201),
    ("lee 가입", lambda: app.signup("lee@example.com", "pw-lee"), 201),
    ("lee 가 A1 예매", lambda: app.reserve(token("lee"), "A1", "k-2"), 409),
    ("예매 수 조회", app.reserved_count, 200),
    ("예매 수 다시 조회", app.reserved_count, 200),
    ("lee 가 A2 예매", lambda: app.reserve(token("lee"), "A2", "k-3"), 201),
    ("예매 수 조회", app.reserved_count, 200),
]
passed = 0
print("순서 기대 실제  단계")
for number, (label, call, expected) in enumerate(DEMO, 1):
    status, body = call()
    passed += status == expected
    print(f"{number:>3}  {expected}  {status}  {label}")
print(f"시연 {passed}/{len(DEMO)} 단계 통과, 예매 {app.reservations}, DB 조회 {app.db_reads}회")

RUBRIC = {"기능 완성도": (30, 5), "테스트": (20, 4), "동시성 처리": (20, 4),      # 기준: (배점 예시, 5점 척도 자기 평가)
          "배포 재현성": (15, 3), "설명의 명확성": (15, 4)}
for name, (weight, level) in RUBRIC.items():
    print(f"  {name:<8} {level}/5 x {weight}점 = {weight * level / 5:>4.1f}")
total = sum(weight * level / 5 for weight, level in RUBRIC.values())

assert passed == len(DEMO) == 13 and app.reservations == {"A1": "kim@example.com", "A2": "lee@example.com"}
assert app.db_reads == 2 and body == {"reserved": 2} and total == 83
print("PASS 시연 13단계 통과, 예매 2건, 조회 3번 중 DB 는 2번, 예시 평가 83점")
