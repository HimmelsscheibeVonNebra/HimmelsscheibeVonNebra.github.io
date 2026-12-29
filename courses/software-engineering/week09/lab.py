# 9주차 실습: sys.settrace 로 실행된 줄과 분기를 기록해 문장·분기 커버리지를 계산한다
import ast
import sys

SUBJECT = '''def fee(hours, student, peak):
    price = hours * 1000
    if student:
        price -= 1500
    if peak:
        price += 500
    if price < 0:
        price = 0
    return price
'''
SUITES = {                       # 시험 묶음: (hours, student, peak) 목록
    "A": [(2, True, True)],
    "B": [(2, True, True), (1, True, False)],
    "C": [(2, True, True), (1, True, False), (1, False, False)],
}

tree = ast.parse(SUBJECT)
namespace = {}
exec(compile(tree, "<subject>", "exec"), namespace)
fee = namespace["fee"]
function = tree.body[0]
statements = sorted({n.lineno for n in ast.walk(function) if isinstance(n, ast.stmt)} - {function.lineno})
ifs = [n for n in ast.walk(function) if isinstance(n, ast.If)]

def measure(tests):
    lines, arcs, prev = set(), set(), [None]

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != "<subject>":
            return None                           # 시험 대상이 아닌 코드는 추적하지 않는다
        if event == "call":
            prev[0] = None
        elif event == "line":
            lines.add(frame.f_lineno)
            arcs.add((prev[0], frame.f_lineno))   # 직전 줄 → 지금 줄
            prev[0] = frame.f_lineno
        return tracer

    sys.settrace(tracer)
    try:
        results = [fee(*t) for t in tests]
    finally:
        sys.settrace(None)
    taken = set()
    for node in ifs:                              # if 마다 참·거짓 두 갈래를 봤는지
        first = node.body[0].lineno
        if (node.lineno, first) in arcs:
            taken.add((node.lineno, "참"))
        if any(a == node.lineno and b != first for a, b in arcs):
            taken.add((node.lineno, "거짓"))
    return results, lines, taken

print("실행 가능한 줄:", statements, " if 가 있는 줄:", [n.lineno for n in ifs])
summary = {}
for name, tests in SUITES.items():
    results, lines, taken = measure(tests)
    missed = [n for n in statements if n not in lines]
    wanted = [(n.lineno, side) for n in ifs for side in ("참", "거짓")]
    untaken = [b for b in wanted if b not in taken]
    summary[name] = (len(lines) / len(statements), len(taken) / len(wanted))
    print(f"묶음 {name}: 결과 {results}")
    print(f"    문장 {len(lines)}/{len(statements)} = {summary[name][0]:.1%}, 안 지난 줄 {missed}")
    print(f"    분기 {len(taken)}/{len(wanted)} = {summary[name][1]:.1%}, 안 지난 분기 {untaken}")

assert statements == [2, 3, 4, 5, 6, 7, 8, 9]
assert summary == {"A": (7 / 8, 3 / 6), "B": (1.0, 5 / 6), "C": (1.0, 1.0)}
print("PASS 묶음 B 는 문장 100%지만 분기 83.3%, 묶음 C 에서 분기 100%")
