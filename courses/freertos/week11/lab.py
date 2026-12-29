# 11주차: 이벤트 그룹의 비트 대기(AND/OR, 종료 시 지우기)와 태스크 알림 값의 갱신 방식
SENSOR_READY, LINK_UP = 0x01, 0x02
BTN_A, BTN_B, BTN_C, START = 0x10, 0x20, 0x40, 0x80

def met(bits, mask, wait_all):
    return (bits & mask) == mask if wait_all else (bits & mask) != 0

class EventGroup:
    def __init__(self):
        self.bits, self.waiters = 0, []
    def wait(self, task, mask, clear_on_exit, wait_all):    # xEventGroupWaitBits: 이미 맞으면 값, 아니면 None(블록)
        if met(self.bits, mask, wait_all):
            value = self.bits
            if clear_on_exit:
                self.bits &= ~mask
            return value
        self.waiters.append((task, mask, clear_on_exit, wait_all))
        return None
    def set(self, mask):        # xEventGroupSetBits: 조건이 맞은 대기자를 모두 깨운 뒤 지울 비트를 한꺼번에 지운다
        self.bits |= mask
        woken, to_clear = {}, 0
        for waiter in list(self.waiters):
            task, wanted, clear_on_exit, wait_all = waiter
            if met(self.bits, wanted, wait_all):
                woken[task] = self.bits
                to_clear |= wanted if clear_on_exit else 0
                self.waiters.remove(waiter)
        self.bits &= ~to_clear
        return woken
    def timeout(self, task):
        self.waiters = [w for w in self.waiters if w[0] != task]
        return self.bits                              # 타임아웃 때도 현재 값이 돌아온다 — 조건은 직접 검사

def notify(value, pending, new, action):      # xTaskNotify 모형: (알림 값, 대기 중 여부, 반환값)
    if action == "eSetValueWithoutOverwrite" and pending:
        return value, pending, "pdFAIL"
    value = {"eSetBits": value | new, "eIncrement": value + 1, "eNoAction": value}.get(action, new)
    return value, True, "pdPASS"

g = EventGroup()
g.wait("송신", SENSOR_READY | LINK_UP, True, True)
first, second = g.set(SENSOR_READY), g.set(LINK_UP)
print(f"AND 대기: 센서만 준비 → 깨어난 태스크 {first}, 링크까지 → {second}, 남은 비트 0x{g.bits:02x}")
g.wait("키", BTN_A | BTN_B | BTN_C, True, False)
value = g.set(BTN_B)["키"]
print(f"OR 대기: 반환값 0x{value:02x} → 눌린 버튼 비트 0x{value & (BTN_A | BTN_B | BTN_C):02x}")
result, final = {}, {}
for clear in (True, False):
    b = EventGroup()
    for name in ("T1", "T2", "T3"):
        b.wait(name, START, clear, False)
    woken = b.set(START)
    result[clear] = (len(woken), b.bits, b.wait("늦게 온 T4", START, clear, False))
    print(f"브로드캐스트(종료 시 지우기={clear}): 깨어난 수 {len(woken)}, 남은 비트 0x{b.bits:02x}, T4 반환 {result[clear][2]}")
t = EventGroup(); t.wait("송신", SENSOR_READY | LINK_UP, True, True); t.set(SENSOR_READY)
late = t.timeout("송신")
print(f"타임아웃 반환값 0x{late:02x} → 조건 충족? {met(late, SENSOR_READY | LINK_UP, True)}")
print("갱신 방식                    0x01 뒤 0x04 를 보낸 결과")
for action in ("eSetBits", "eIncrement", "eSetValueWithOverwrite", "eSetValueWithoutOverwrite", "eNoAction"):
    v, p, r1 = notify(0, False, 0x01, action)
    v, p, r2 = notify(v, p, 0x04, action)
    final[action] = (v, r2)
    print(f"  {action:<27} 값 {v}  두 번째 반환 {r2}")

assert first == {} and second == {"송신": 0x03} and g.bits == 0 and value == BTN_B
assert result[True] == (3, 0, None) and result[False] == (3, START, START)
assert late == SENSOR_READY and not met(late, SENSOR_READY | LINK_UP, True)
assert [final[a][0] for a in final] == [5, 2, 4, 1, 0] and final["eSetValueWithoutOverwrite"][1] == "pdFAIL"
print("PASS AND 는 두 비트가 모여야, OR 는 하나로 깨어나고, 비트 하나로 태스크 3개를 깨운다")
