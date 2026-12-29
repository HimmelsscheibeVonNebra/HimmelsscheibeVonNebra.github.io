# 3주차 · 늘어나는 배열(vector)의 밀기·확장 비용과 다항식 더하기
PUSHES = 1000                       # 끝에 추가할 원소 수
P = [(3, 2), (2, 1), (1, 0)]        # 3x^2 + 2x + 1   (계수, 지수), 지수 내림차순
Q = [(1, 3), (4, 1)]                # x^3 + 4x

class Vec:
    def __init__(self, grow):
        self.data, self.n, self.cap = [None], 0, 1      # 저장 공간, 개수, 확보한 칸 수
        self.grow, self.reallocs, self.copies = grow, 0, 0
    def reserve_one(self):                              # 꽉 찼으면 새 블록으로 옮긴다
        if self.n == self.cap:
            self.cap = self.grow(self.cap)
            self.data = self.data[:self.n] + [None] * (self.cap - self.n)
            self.reallocs += 1
            self.copies += self.n
    def insert(self, i, x):                             # 옮긴 원소 수를 돌려준다
        self.reserve_one()
        for k in range(self.n, i, -1):                  # 뒤에서부터 한 칸씩 민다
            self.data[k] = self.data[k - 1]
        self.data[i] = x
        self.n += 1
        return self.n - 1 - i
    def erase(self, i):
        for k in range(i, self.n - 1):                  # 앞에서부터 한 칸씩 당긴다
            self.data[k] = self.data[k + 1]
        self.n -= 1
        return self.n - i
    def items(self):
        return self.data[:self.n]

def poly_add(p, q):                                     # 두 배열을 지수가 큰 쪽부터 함께 읽는다
    i = j = 0
    out = []
    while i < len(p) or j < len(q):
        if j == len(q) or (i < len(p) and p[i][1] > q[j][1]):
            out.append(p[i]); i += 1
        elif i == len(p) or q[j][1] > p[i][1]:
            out.append(q[j]); j += 1
        else:                                           # 지수가 같으면 계수를 더한다
            if p[i][0] + q[j][0] != 0:
                out.append((p[i][0] + q[j][0], p[i][1]))
            i += 1; j += 1
    return out

v = Vec(lambda cap: cap * 2)
for x in (1, 2, 4):
    v.insert(v.n, x)
moved_in = v.insert(2, 3)
print(f"[1, 2, 4] 의 2번에 3 삽입 -> {v.items()}, 옮긴 원소 {moved_in}개, (n, cap) = ({v.n}, {v.cap})")
moved_out = v.erase(0)
print(f"0번 삭제 -> {v.items()}, 옮긴 원소 {moved_out}개")
assert v.items() == [2, 3, 4] and (moved_in, moved_out) == (1, 3)

print("확장 방식   재할당   복사한 원소   추가 1회당 복사")
result = {}
for name, grow in (("한 칸씩", lambda cap: cap + 1), ("두 배", lambda cap: cap * 2)):
    v = Vec(grow)
    for x in range(PUSHES):
        v.insert(v.n, x)
    result[name] = (v.reallocs, v.copies)
    print(f"{name:<6} {v.reallocs:>8} {v.copies:>11} {v.copies / PUSHES:>13.3f}")
assert result["한 칸씩"] == (PUSHES - 1, PUSHES * (PUSHES - 1) // 2) and result["두 배"][1] < 2 * PUSHES

offset = (2 * 5 + 3) * 4            # int a[4][5] 에서 a[2][3] 의 바이트 오프셋 (행 우선, int 4바이트)
total = poly_add(P, Q)
print(f"a[2][3] 오프셋 {offset}바이트, 다항식 합 {total}")
assert offset == 52 and total == [(1, 3), (3, 2), (6, 1), (1, 0)]
print(f"PASS {PUSHES}번 추가: 한 칸씩 {result['한 칸씩'][1]}개 복사, 두 배 {result['두 배'][1]}개 복사, 다항식 합의 항 {len(total)}개")
