# 16주차 실습: 한 학기 프로젝트 기록으로 회고 지표를 계산하고 출시 기준(게이트)을 판정한다
SPRINTS = [(20, 18), (20, 21), (22, 20), (21, 21)]   # 스프린트별 (약속한 포인트, 완료한 포인트)
DEFECTS = [(3, 1), (5, 4), (4, 5), (2, 3)]           # 스프린트별 (발견한 결함, 고친 결함)
STORIES_TOTAL, STORIES_ACCEPTED = 12, 11             # 전체 스토리, 인수 기준을 모두 통과한 스토리
BRANCH_COVERAGE = 0.83                               # 9주차 도구로 잰 분기 커버리지
MAX_COMPLEXITY = 8                                   # 14주차 도구로 잰 함수 순환 복잡도의 최댓값
DEPENDENCY_CYCLES = 0                                # 5주차 도구로 찾은 모듈 순환 수
SEVERE_OPEN = 1                                      # 열려 있는 결함 가운데 '심각' 등급

print("스프린트 약속 완료 달성률 | 결함 발견 수정 미해결")
open_defects, backlog = [], 0
for n, ((planned, done), (found, fixed)) in enumerate(zip(SPRINTS, DEFECTS), start=1):
    backlog += found - fixed
    open_defects.append(backlog)
    print(f"{n:8d} {planned:4d} {done:4d} {done / planned:6.0%} | {found:9d} {fixed:4d} {backlog:6d}")

done_all = [d for _, d in SPRINTS]
velocity = sum(done_all) / len(done_all)
say_do = sum(done_all) / sum(p for p, _ in SPRINTS)
spread = (max(done_all) - min(done_all)) / velocity
print(f"평균 속도 {velocity:.1f}, 약속 대비 완료 {say_do:.1%}, 속도 변동폭 {spread:.0%}, 미해결 결함 {open_defects}")

GATES = [  # (기준, 측정값, 통과 조건, 표시)
    ("스토리 인수 100%", STORIES_ACCEPTED / STORIES_TOTAL, lambda v: v == 1, "{:.1%}"),
    ("분기 커버리지 80% 이상", BRANCH_COVERAGE, lambda v: v >= 0.80, "{:.0%}"),
    ("순환 복잡도 10 이하", MAX_COMPLEXITY, lambda v: v <= 10, "{}"),
    ("모듈 순환 0", DEPENDENCY_CYCLES, lambda v: v == 0, "{}"),
    ("심각 결함 0", SEVERE_OPEN, lambda v: v == 0, "{}"),
    ("약속 대비 완료 90% 이상", say_do, lambda v: v >= 0.90, "{:.1%}"),
]
print("출시 기준                 측정값   판정")
failed = []
for name, value, rule, fmt in GATES:
    ok = rule(value)
    if not ok:
        failed.append(name)
    print(f"{name:20s} {fmt.format(value):>8s}   {'통과' if ok else '미달'}")
decision = "출시" if not failed else "출시 보류"
print(f"판정: {decision}, 미달 {len(failed)}건 {failed}")

assert velocity == 20 and round(say_do, 3) == 0.964 and round(spread, 2) == 0.15
assert open_defects == [2, 3, 2, 1]
assert failed == ["스토리 인수 100%", "심각 결함 0"] and decision == "출시 보류"
print("PASS 평균 속도 20, 약속 대비 완료 96.4%, 출시 기준 6개 중 2개 미달로 보류")
