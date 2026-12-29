# 12주차 · 래스터: 점을 격자로 세고(벡터→래스터), 지도 대수와 구역 통계를 계산한다
import math

ULX, ULY, CELL = 950000, 1955000, 1000   # 왼쪽 위 모서리와 칸 크기(m), EPSG:5179
WIDTH, HEIGHT = 6, 4                     # 칸 수 (열, 행)
STATIONS = [(953700, 1952600), (953800, 1951850), (954350, 1952450), (954300, 1952000), (954700, 1951400),
            (953900, 1951150), (955100, 1952450), (955200, 1952000), (955650, 1952050), (951300, 1954400),
            (952500, 1953500), (950400, 1952200), (955900, 1954100), (957000, 1952000)]
BRANCHES = [(953807, 1952510), (954430, 1951710)]


def world_to_cell(x, y):                 # ST_WorldToRasterCoord: (열, 행), 1 부터 센다. 행은 위에서 아래로
    col, row = math.floor((x - ULX) / CELL) + 1, math.floor((ULY - y) / CELL) + 1
    return (col, row) if 1 <= col <= WIDTH and 1 <= row <= HEIGHT else None


def rasterize(points):                   # 칸마다 들어온 점의 수
    grid = [[0] * WIDTH for _ in range(HEIGHT)]
    outside = 0
    for x, y in points:
        cell = world_to_cell(x, y)
        if cell:
            grid[cell[1] - 1][cell[0] - 1] += 1
        else:
            outside += 1
    return grid, outside


def show(title, grid):
    print(title)
    for row in grid:
        print("   " + " ".join(f"{v:>2}" for v in row))


station, outside = rasterize(STATIONS)
branch, _ = rasterize(BRANCHES)
show("역 수 래스터 (1 km 칸)", station)
print(f"격자 밖의 점 {outside}개, 광화문점 근처 (953807, 1952510) → 칸 {world_to_cell(953807, 1952510)}")
assert world_to_cell(953807, 1952510) == (4, 3) and world_to_cell(957000, 1952000) is None
assert sum(map(sum, station)) + outside == len(STATIONS) and outside == 1

values = [v for row in station for v in row]         # ST_SummaryStats
print(f"통계: 칸 {len(values)}개, 합 {sum(values)}, 평균 {sum(values) / len(values):.3f}, 최대 {max(values)}")

# 지도 대수(ST_MapAlgebra): 칸끼리 계산한다. 역이 2곳 이상인데 지점이 없는 칸 = 1
gap = [[1 if s >= 2 and b == 0 else 0 for s, b in zip(srow, brow)] for srow, brow in zip(station, branch)]
show("역 >= 2 이고 지점 = 0 인 칸", gap)
gap_cells = [(c + 1, r + 1) for r in range(HEIGHT) for c in range(WIDTH) if gap[r][c]]
print("  해당 칸 (열, 행):", gap_cells)
assert gap_cells == [(6, 3), (4, 4)]

# 해상도를 2 km 로 낮춘다: 2x2 칸의 합. 칸 수는 1/4 이 되고 합계는 그대로다
coarse = [[sum(station[r + i][c + j] for i in (0, 1) for j in (0, 1)) for c in range(0, WIDTH, 2)]
          for r in range(0, HEIGHT, 2)]
show("2 km 칸으로 다시 센 역 수", coarse)
assert sum(map(sum, coarse)) == sum(values) and len(coarse) * len(coarse[0]) == len(values) // 4

# 구역 통계: 구역(칸의 열 범위)마다 역 수의 합과 밀도(곳/km²)
zones = {"서쪽(1~3열)": range(0, 3), "동쪽(4~6열)": range(3, 6)}
density = {}
for name, cols in zones.items():
    total = sum(station[r][c] for r in range(HEIGHT) for c in cols)
    density[name] = total / (len(cols) * HEIGHT * (CELL / 1000) ** 2)
    print(f"{name}: 역 {total}곳, 밀도 {density[name]:.2f}곳/km²")
assert density["동쪽(4~6열)"] > density["서쪽(1~3열)"]
print("PASS 점 14개를 6x4 래스터로 바꾸고 지도 대수·재표본·구역 통계를 검산했다")
