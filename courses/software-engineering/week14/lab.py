# 14주차 실습: ast 로 순환 복잡도를 세고, 모듈별 결함 밀도와 함께 손볼 곳을 고른다
import ast

SOURCE = '''
def is_open(hour):
    return 9 <= hour < 22

def fee(hours, student, weekend):
    price = hours * (1000 if student else 1500)
    if weekend:
        price = price * 12 // 10
    if hours >= 3 and not weekend:
        price = price * 9 // 10
    return price

def find_slot(bookings, room, length):
    for start in range(9, 22):
        end = start + length
        if end > 22:
            break
        clash = False
        for r, s, e in bookings:
            if r == room and s < end and start < e:
                clash = True
        if not clash:
            return start
    return None
'''
MODULES = {          # 모듈: (코드 줄 수 LOC, 출시 뒤 보고된 결함 수, 최근 변경 횟수)
    "reservation": (1200, 9, 31),
    "fee": (400, 5, 12),
    "ui": (2000, 6, 40),
    "notifier": (300, 0, 3),
}
BRANCHING = (ast.If, ast.For, ast.While, ast.IfExp, ast.ExceptHandler)


def complexity(function, count_bool=True):
    """결정 지점 수 + 1. count_bool 이면 and/or 로 이어진 조건도 하나씩 센다."""
    score = 1
    for node in ast.walk(function):
        if isinstance(node, BRANCHING):
            score += 1
        elif isinstance(node, ast.comprehension):
            score += 1 + len(node.ifs)
        elif isinstance(node, ast.BoolOp) and count_bool:
            score += len(node.values) - 1
    return score


print("함수        줄 수  CC(기본)  CC(조건 포함)")
cc = {}
for f in ast.parse(SOURCE).body:
    cc[f.name] = (complexity(f, False), complexity(f, True))
    print(f"{f.name:10s} {f.end_lineno - f.lineno + 1:5d} {cc[f.name][0]:9d} {cc[f.name][1]:13d}")
assert cc == {"is_open": (1, 1), "fee": (4, 5), "find_slot": (6, 8)}

print("모듈          LOC  결함  결함/KLOC  변경")
density = {}
for name, (loc, defects, changes) in MODULES.items():
    density[name] = defects / (loc / 1000)
    print(f"{name:11s} {loc:5d} {defects:5d} {density[name]:10.1f} {changes:5d}")
total_loc = sum(m[0] for m in MODULES.values())
total_defects = sum(m[1] for m in MODULES.values())
overall = total_defects / (total_loc / 1000)
worst = max(density, key=density.get)
print(f"전체 {total_loc} LOC, 결함 {total_defects}건, {overall:.2f}건/KLOC, 밀도가 가장 높은 모듈: {worst}")
assert density == {"reservation": 7.5, "fee": 12.5, "ui": 3.0, "notifier": 0.0}
assert round(overall, 2) == 5.13 and worst == "fee"
print("PASS find_slot CC 6(조건 포함 8), 결함 밀도 최고 fee 12.5건/KLOC")
