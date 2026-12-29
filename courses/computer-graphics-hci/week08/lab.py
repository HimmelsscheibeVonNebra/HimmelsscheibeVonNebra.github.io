# 8주차 · 중간 복습: 변환 -> 투영 -> 아웃코드 -> 뷰포트 -> 래스터화 -> 깊이 검사를 한 번에
from fractions import Fraction as Fr

W, H = 24, 12                                          # 뷰포트 (화소)
NEAR, FAR, CAMERA_Z = 1, 9, 4                          # 카메라는 (0,0,4) 에서 -z 를 본다. 시야각 90도, 종횡비 1
TRIANGLES = [("N", [(-1, -1, 1), (1, -1, 1), (0, 1, 1)]),       # 가깝고 작은 삼각형
             ("F", [(-3, -3, -2), (3, -3, -2), (0, 3, -2)]),    # 멀고 큰 삼각형
             ("X", [(5, 0, 1), (7, 0, 1), (6, 2, 1)])]          # 시야 오른쪽 밖


def to_clip(p):                                        # 뷰 변환(이동) + 원근 투영 행렬
    x, y, zc = p[0], p[1], p[2] - CAMERA_Z
    a, b = Fr(FAR + NEAR, NEAR - FAR), Fr(2 * FAR * NEAR, NEAR - FAR)
    return (Fr(x), Fr(y), a * zc + b, Fr(-zc))


def outcode(c):                                        # 클립 공간: -w <= x, y, z <= w
    x, y, z, w = c
    return (x < -w) | (x > w) << 1 | (y < -w) << 2 | (y > w) << 3 | (z < -w) << 4 | (z > w) << 5


def to_screen(c):                                      # 원근 나눗셈 + 뷰포트 (화소 중심이 정수)
    x, y, z = (v / c[3] for v in c[:3])
    return ((x + 1) / 2 * W - Fr(1, 2), (1 - y) / 2 * H - Fr(1, 2), z)


def edge(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


color = [["."] * W for _ in range(H)]
depth = [[Fr(1)] * W for _ in range(H)]
drawn = {}
print("삼각형  클립 w  아웃코드(꼭짓점별)        판정    NDC 깊이  화면 꼭짓점")
for name, tri in TRIANGLES:
    clip = [to_clip(p) for p in tri]
    codes = [outcode(c) for c in clip]
    reject = codes[0] & codes[1] & codes[2] != 0
    line = f"{name}       {clip[0][3]}       {' '.join(f'{c:06b}' for c in codes)}  {'버림' if reject else '그림'}"
    if reject:
        print(line)
        continue
    a, b, c = (to_screen(v) for v in clip)
    print(line, f"   {float(a[2]):.4f}   ", [(float(v[0]), float(v[1])) for v in (a, b, c)])
    area, drawn[name] = edge(a, b, c), (a, b, c)
    for y in range(H):
        for x in range(W):
            l = [edge(b, c, (x, y)) / area, edge(c, a, (x, y)) / area, edge(a, b, (x, y)) / area]
            z = l[0] * a[2] + l[1] * b[2] + l[2] * c[2]
            if min(l) >= 0 and z < depth[y][x]:
                depth[y][x], color[y][x] = z, name
for row in color:
    print("".join(row))

count = {ch: sum(row.count(ch) for row in color) for ch in "NFX"}
print("남은 화소 수:", count)
assert drawn["N"][0] == (Fr(15, 2), Fr(15, 2), Fr(1, 2))        # (-1,-1,1): NDC (-1/3,-1/3,0.5)
assert drawn["F"][2] == (Fr(23, 2), Fr(5, 2), Fr(7, 8))         # (0,3,-2): NDC (0, 0.5, 0.875)
assert outcode(to_clip((5, 0, 1))) == 0b000010 and "X" not in drawn
assert count["X"] == 0 and color[5][11] == "N" and color[8][11] == "F" and depth[5][11] == Fr(1, 2)
assert count == {"N": 20, "F": 22, "X": 0}
print(f"PASS 파이프라인 한 바퀴: N {count['N']}화소가 F 앞에 보이고, X 는 아웃코드로 버린다")
