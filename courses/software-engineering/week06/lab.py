# 6주차 실습: ast 로 클래스의 메서드-필드 사용표를 만들고 응집도 지표 LCOM 을 계산한다
import ast
from itertools import combinations

BEFORE = '''
class ReservationManager:
    def __init__(self):
        self.bookings, self.rate, self.outbox = [], 1000, []
    def add(self, b):
        self.bookings.append(b)
    def overlaps(self, room, start, end):
        return any(r == room and s < end and start < e for r, s, e in self.bookings)
    def fee(self, hours):
        return hours * self.rate
    def set_rate(self, rate):
        self.rate = rate
    def queue_mail(self, to, text):
        self.outbox.append((to, text))
    def flush_mail(self):
        sent, self.outbox = len(self.outbox), []
        return sent
'''
AFTER = '''
class BookingBook:
    def add(self, b):
        self.bookings.append(b)
    def overlaps(self, room, start, end):
        return any(r == room and s < end and start < e for r, s, e in self.bookings)
class FeePolicy:
    def fee(self, hours):
        return hours * self.rate
    def set_rate(self, rate):
        self.rate = rate
class Mailer:
    def queue_mail(self, to, text):
        self.outbox.append((to, text))
    def flush_mail(self):
        sent, self.outbox = len(self.outbox), []
        return sent
'''

def field_use(cls):
    """메서드마다 self.필드 이름의 집합을 모은다 (생성자는 뺀다)."""
    return {f.name: {n.attr for n in ast.walk(f) if isinstance(n, ast.Attribute)
                     and isinstance(n.value, ast.Name) and n.value.id == "self"}
            for f in cls.body if isinstance(f, ast.FunctionDef) and f.name != "__init__"}

def lcom(use):
    pairs = list(combinations(use, 2))
    shared = [(a, b) for a, b in pairs if use[a] & use[b]]
    lcom1 = max(len(pairs) - 2 * len(shared), 0)     # P - Q, 음수면 0
    groups = []                                      # LCOM4: 필드를 공유하는 메서드 묶음의 수
    for m in use:
        linked = [g for g in groups if any(use[m] & use[x] for x in g)]
        groups = [g for g in groups if g not in linked] + [sum(linked, [m])]
    return len(pairs), len(shared), lcom1, len(groups)

result = {}
for label, source in (("분리 전", BEFORE), ("분리 후", AFTER)):
    for cls in ast.parse(source).body:
        use = field_use(cls)
        result[cls.name] = lcom(use)
        print(f"[{label}] {cls.name}")
        for method, fields in use.items():
            print(f"    {method:11s} {sorted(fields)}")
        print("    메서드 쌍 {}, 필드 공유 쌍 {}, LCOM {}, LCOM4 {}".format(*result[cls.name]))

assert result["ReservationManager"] == (15, 3, 9, 3)
assert all(result[c] == (1, 1, 0, 1) for c in ("BookingBook", "FeePolicy", "Mailer"))
print("PASS ReservationManager LCOM 9·LCOM4 3 → 세 클래스로 나누면 각각 0·1")
