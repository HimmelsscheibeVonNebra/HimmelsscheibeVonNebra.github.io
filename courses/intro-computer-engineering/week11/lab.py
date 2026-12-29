# 11주차 실습: 합성곱 → ReLU → 최대 풀링을 작은 이미지에서 손 계산과 맞춰 본다
IMAGE = [[0, 0, 0, 1, 1, 1] for _ in range(6)]       # 왼쪽은 어둡고(0) 오른쪽은 밝은(1) 6×6 이미지
KERNEL = [[-1, 0, 1]] * 3                             # 세로 경계(왼쪽 어둠 → 오른쪽 밝음) 검출 필터
STRIDE, PADDING, POOL = 1, 0, 2

def out_size(n, k, stride=1, padding=0):
    return (n + 2 * padding - k) // stride + 1

def conv2d(image, kernel):
    """필터를 한 칸씩 옮기며 겹친 값의 곱을 모두 더한다 (보폭 1, 패딩 없음)."""
    k = len(kernel)
    size = out_size(len(image), k)
    return [[sum(image[r + i][c + j] * kernel[i][j] for i in range(k) for j in range(k))
             for c in range(size)] for r in range(size)]

def relu(feature):
    return [[max(0, v) for v in row] for row in feature]

def max_pool(feature, size=POOL):
    return [[max(feature[r + i][c + j] for i in range(size) for j in range(size))
             for c in range(0, len(feature[0]) - size + 1, size)]
            for r in range(0, len(feature) - size + 1, size)]

def show(title, grid):
    print(title)
    for row in grid:
        print("   " + " ".join(f"{v:>2}" for v in row))

show("[1] 입력 이미지 6×6", IMAGE)
feature = conv2d(IMAGE, KERNEL)
show(f"[2] 합성곱 출력 {len(feature)}×{len(feature[0])}", feature)
pooled = max_pool(relu(feature))
show(f"[3] ReLU 뒤 2×2 최대 풀링 {len(pooled)}×{len(pooled[0])}", pooled)

flipped = [row[::-1] for row in IMAGE]                # 밝음 → 어둠: 같은 필터의 반응 부호가 바뀐다
show("[4] 좌우를 뒤집은 이미지의 합성곱 출력", conv2d(flipped, KERNEL))
shifted = [[0] + row[:-1] for row in IMAGE]           # 경계를 오른쪽으로 한 칸 옮긴다
show("[5] 경계를 한 칸 옮긴 이미지의 합성곱 출력", conv2d(shifted, KERNEL))

conv_params = 8 * (3 * 3 * 1) + 8                     # 3×3 필터 8개(입력 채널 1) + 편향 8
dense_params = 8 * (28 * 28) + 8                      # 28×28 픽셀 전체를 뉴런 8개에 연결 + 편향 8
print("[6] 파라미터 수: 합성곱층", conv_params, "| 완전연결층", dense_params)
print("    28×28 입력의 크기 변화:", 28, "→ conv3(p=1)", out_size(28, 3, 1, 1),
      "→ pool2", out_size(28, 2, 2), "→ conv3(p=1)", out_size(14, 3, 1, 1), "→ pool2", out_size(14, 2, 2))

assert len(feature) == out_size(len(IMAGE), len(KERNEL)) and len(pooled) == len(feature) // POOL
if KERNEL == [[-1, 0, 1]] * 3 and IMAGE == [[0, 0, 0, 1, 1, 1]] * 6:
    assert feature == [[0, 3, 3, 0]] * 4 and pooled == [[3, 3], [3, 3]]
    assert relu(conv2d(flipped, KERNEL)) == [[0] * 4] * 4
    assert conv2d(shifted, KERNEL) == [[0, 0, 3, 3]] * 4   # 입력이 옮겨 가면 반응도 같이 옮겨 간다
assert (conv_params, dense_params) == (80, 6280) and out_size(14, 2, 2) == 7
print("PASS 합성곱 4×4, 풀링 2×2, 가중치 공유의 파라미터 수(80 대 6280) 확인")
