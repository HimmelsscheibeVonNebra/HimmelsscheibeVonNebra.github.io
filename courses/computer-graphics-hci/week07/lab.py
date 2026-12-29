# 7주차 · 가시성: z-버퍼와 뒷면 제거
W, H = 20, 10
FAR = 1.0                                              # 깊이 버퍼 초깃값 (가장 먼 값)
# 삼각형: (기호, 화면 꼭짓점 3개, 꼭짓점 깊이 3개). 깊이는 작을수록 가깝다.
TRI_A = ("A", ((1, 1), (18, 2), (6, 9)), (0.5, 0.5, 0.5))     # 깊이가 일정한 삼각형
TRI_B = ("B", ((3, 8), (16, 8), (12, 0)), (0.9, 0.1, 0.5))    # 비스듬해서 A 를 뚫고 지나간다
EYE = (3, 2, 5)                                        # 뒷면 제거에 쓰는 눈의 위치


def edge(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def draw(tri, color, depth, z_test=True):
    name, (a, b, c), zs = tri
    area, written = edge(a, b, c), 0
    for y in range(H):
        for x in range(W):
            l = (edge(b, c, (x, y)) / area, edge(c, a, (x, y)) / area, edge(a, b, (x, y)) / area)
            if min(l) < 0:
                continue                               # 삼각형 밖
            z = sum(li * zi for li, zi in zip(l, zs))  # 깊이를 무게중심 좌표로 보간
            if not z_test or z < depth[y][x]:
                depth[y][x], color[y][x], written = z, name, written + 1
    return written


def render(order, z_test=True):
    color = [["."] * W for _ in range(H)]
    depth = [[FAR] * W for _ in range(H)]
    writes = [draw(t, color, depth, z_test) for t in order]
    return ["".join(row) for row in color], depth, writes


image, depth, writes = render([TRI_A, TRI_B])
print("\n".join(image))
count = {ch: sum(row.count(ch) for row in image) for ch in "AB"}
print(f"A 먼저: 쓰기 횟수 {writes}, 화면에 남은 화소 {count}")
print(f"화소 (8,5): {image[5][8]} 깊이 {depth[5][8]:.3f}   화소 (13,5): {image[5][13]} 깊이 {depth[5][13]:.3f}")
image2, _, writes2 = render([TRI_B, TRI_A])
print(f"B 먼저: 쓰기 횟수 {writes2}, 같은 그림인가 {image2 == image}")
assert image2 == image                                 # z-버퍼는 그리는 순서와 무관하다
assert image[5][8] == "A" and image[5][13] == "B"      # 한 삼각형 안에서도 화소마다 승자가 다르다
painter_ab, _, _ = render([TRI_A, TRI_B], z_test=False)
painter_ba, _, _ = render([TRI_B, TRI_A], z_test=False)
wrong = sum(p != q for r1, r2 in zip(painter_ab, image) for p, q in zip(r1, r2))
print(f"깊이 검사 없이 A,B 순서로 덮어쓰면 {wrong}화소가 틀리고, B,A 순서와도 다르다: {painter_ab != painter_ba}")
assert wrong > 0 and painter_ab != painter_ba

# 뒷면 제거: 정육면체(-1~1)의 면 법선 n 과 면 중심에서 눈으로 가는 벡터의 내적
print("면 법선      n·(눈-중심)  판정")
front = []
for n in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
    d = sum(ni * (e - ni) for ni, e in zip(n, EYE))    # 면 중심은 법선과 같은 좌표
    front.append(d > 0)
    print(f"{str(n):12s} {d:6d}      {'앞면' if d > 0 else '뒷면(제거)'}")
assert front == [True, False, True, False, True, False]
ccw = edge((0, 0), (4, 0), (0, 3))                     # 화면에서는 꼭짓점이 도는 방향의 부호로 판정
assert ccw == 12 and edge((0, 0), (0, 3), (4, 0)) == -12
print(f"PASS z-버퍼 결과 A {count['A']} B {count['B']} 화소, 순서 무관, 정육면체 앞면 {sum(front)}개")
