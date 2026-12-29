# 14주차: 스택 최고 수위(high water mark)·오버플로 검사 두 방식과 런타임 통계
STACK_WORDS = 64
FILL = 0xA5A5A5A5        # 태스크 생성 때 스택을 채워 두는 값
CHECK_WORDS = 4          # 방식 2 가 살펴보는 스택 끝의 워드 수(모형 값)
TRACE = [(0, "제어"), (300, "표시"), (1200, "IDLE"), (5000, "제어"), (5300, "IDLE"), (10000, "끝")]   # (us, 들어온 태스크)


class Stack:
    def __init__(self, words=STACK_WORDS):
        self.mem, self.sp, self.spilled = [FILL] * words, words, 0     # 아래로 자란다: 인덱스 0 이 스택의 끝

    def push(self, words, write=True):          # 함수 호출: 프레임만큼 내려가고 (대개) 값을 쓴다
        self.sp -= words
        for i in range(self.sp, self.sp + words) if write else ():
            if i >= 0:
                self.mem[i] = 0
            else:
                self.spilled += 1               # 스택 밖(다른 변수나 TCB)을 덮어썼다

    def pop(self, words):                       # 복귀: 포인터만 돌아오고 흔적은 남는다
        self.sp += words

    def high_water(self):                       # uxTaskGetStackHighWaterMark: 한 번도 안 쓴 워드 수
        return next((i for i, word in enumerate(self.mem) if word != FILL), len(self.mem))

    def check1(self):                           # 방식 1: 문맥 전환 시점의 스택 포인터가 범위 안인가
        return self.sp < 0

    def check2(self):                           # 방식 2: 스택 끝의 채움 값이 그대로인가
        return any(word != FILL for word in self.mem[:CHECK_WORDS])


def call(stack, frames, write=True):
    for words in frames:
        stack.push(words, write)
    for words in reversed(frames):
        stack.pop(words)


normal = Stack()
normal.push(20)                                 # 태스크 함수의 프레임
call(normal, [12])                              # 센서 읽기
before = normal.high_water()
call(normal, [24, 16])                          # 로그 출력 경로: 출력 함수 → 서식 처리
after = normal.high_water()
print(f"최고 수위: 출력 경로를 타기 전 {before}워드, 탄 뒤 {after}워드 (스택 {STACK_WORDS}워드)")

deep = Stack()
deep.push(20)
call(deep, [30, 18])                            # 20 + 30 + 18 = 68 > 64, 전환 전에 복귀
quiet = Stack()
quiet.push(20)
call(quiet, [48], write=False)                  # 쓰지 않은 큰 지역 배열, 전환 전에 복귀
print("경우                  최고 수위  방식1  방식2  밖에 쓴 워드")
for label, s in (("깊은 호출로 4워드 초과", deep), ("안 쓴 큰 배열로 초과", quiet)):
    print(f"{label:<16} {s.high_water():>8} {s.check1()!s:>6} {s.check2()!s:>6} {s.spilled:>6}")

total = TRACE[-1][0]
usage = {}
for (start, name), (end, _) in zip(TRACE, TRACE[1:]):
    usage[name] = usage.get(name, 0) + end - start
print("태스크   실행 시간(us)  점유율")
for name, spent in usage.items():
    print(f"  {name:<6} {spent:>8} {100 * spent / total:>7.1f}%")

assert (before, after) == (32, 4)
assert (deep.high_water(), deep.check1(), deep.check2(), deep.spilled) == (0, False, True, 4)
assert (quiet.high_water(), quiet.check1(), quiet.check2()) == (44, False, False)
assert usage == {"제어": 600, "표시": 900, "IDLE": 8500}
print("PASS 최고 수위 32 → 4워드, 방식 2 만 잡는 초과와 둘 다 놓치는 초과, CPU 점유율 6·9·85%")
