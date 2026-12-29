# 5주차 · 원형 큐와 은행 창구 모의실험
M = 4                                           # 큐 배열의 칸 수 (한 칸은 비워 둔다)
TELLERS = 2                                     # 창구 수
CUSTOMERS = [(0, 3), (1, 3), (2, 2), (3, 2)]    # (도착 시각, 업무 시간)

class Queue:
    def __init__(self, m):
        self.data, self.m, self.front, self.rear = [None] * m, m, 0, 0

    def empty(self):
        return self.front == self.rear

    def full(self):
        return (self.rear + 1) % self.m == self.front

    def size(self):
        return (self.rear - self.front + self.m) % self.m

    def enqueue(self, x):
        if self.full():
            return False
        self.data[self.rear] = x
        self.rear = (self.rear + 1) % self.m    # 끝에서 처음으로 돌아간다
        return True

    def dequeue(self):
        if self.empty():
            return False, None
        x = self.data[self.front]
        self.front = (self.front + 1) % self.m
        return True, x

def bank_simulate(customers, tellers):
    line, free_at, waits, t, i = Queue(len(customers) + 1), [0] * tellers, {}, 0, 0
    while len(waits) < len(customers):
        while i < len(customers) and customers[i][0] == t:      # 도착한 고객은 큐 뒤에 선다
            line.enqueue(i)
            i += 1
        for k in range(tellers):                                # 빈 창구는 큐 앞에서 한 명을 부른다
            if free_at[k] <= t and not line.empty():
                who = line.dequeue()[1]
                waits[who] = t - customers[who][0]              # 대기 = 시작 시각 - 도착 시각
                free_at[k] = t + customers[who][1]
                print(f"  시각 {t}: 고객 {who} -> 창구 {k}, 대기 {waits[who]}, 끝 {free_at[k]}")
        t += 1
    return [waits[k] for k in range(len(customers))]

q = Queue(M)
assert [q.enqueue(x) for x in range(1, M + 1)] == [True] * (M - 1) + [False] and q.full() and q.size() == M - 1
assert [q.dequeue()[1] for _ in range(M - 1)] == list(range(1, M)) and q.empty() and q.dequeue() == (False, None)
print(f"{M}칸 큐: {M - 1}개에서 가득 참, 모두 꺼낸 뒤 front={q.front} rear={q.rear}")

q, trace = Queue(M), []
print("회차  넣은 값  꺼낸 값  front  rear")
for n in range(1, 7):                           # 넣고 빼기를 여섯 번
    q.enqueue(n * 10)
    out = q.dequeue()[1]
    trace.append((q.front, q.rear))
    print(f"{n:>3} {n * 10:>7} {out:>8} {q.front:>6} {q.rear:>5}")
assert trace == [(n % M, n % M) for n in range(1, 7)]

print(f"은행 창구 {TELLERS}개")
waits = bank_simulate(CUSTOMERS, TELLERS)
print(f"대기 시간 {waits}, 평균 {sum(waits) / len(waits)}")
assert waits == [0, 0, 1, 1] and sum(waits) / len(waits) == 0.5
print(f"PASS {M}칸 원형 큐는 {M - 1}개까지, {M}회차에 front 가 0 으로 돌아옴, 평균 대기 {sum(waits) / len(waits)}")
