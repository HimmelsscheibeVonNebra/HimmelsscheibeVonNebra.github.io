# 13주차 · 휴리스틱 평가: 심각도 집계와 평가자 수에 따른 발견율
from statistics import mean

HEURISTICS = ["시스템 상태의 가시성", "시스템과 현실 세계의 일치", "사용자 제어와 자유", "일관성과 표준",
              "오류 예방", "기억보다 인식", "유연성과 효율성", "미적이고 최소한의 디자인",
              "오류의 인식·진단·복구 지원", "도움말과 문서"]            # 닐슨의 10가지 (번호 1~10)
# (문제, 위반한 휴리스틱 번호, 평가자 4명의 심각도 0~4, 그 문제를 스스로 찾은 평가자)
PROBLEMS = [("저장 중인지 표시가 없다", 1, (3, 4, 3, 3), "ABD"),
            ("삭제를 되돌릴 수 없다", 3, (4, 4, 3, 4), "ABCD"),
            ("화면마다 확인 버튼 위치가 다르다", 4, (2, 2, 3, 1), "AC"),
            ("오류 문구가 코드 번호뿐이다", 9, (3, 2, 3, 3), "BD"),
            ("날짜를 형식 안내 없이 입력받는다", 5, (2, 3, 2, 2), "C"),
            ("도움말 링크가 깨져 있다", 10, (1, 1, 2, 0), "A")]
EVALUATORS = "ABCD"
LAMBDA = 0.31        # 평가자 한 명이 문제 하나를 찾을 확률. 가정한 예시 값이며 과제마다 다르다.
SCALE = ["문제 아님", "외관상 문제", "가벼운 문제", "중대한 문제", "치명적 문제"]   # 심각도 0~4


def found_ratio(n, lam=LAMBDA):                        # 평가자 n 명이 찾는 문제의 기대 비율
    return 1 - (1 - lam) ** n


ranked = sorted(PROBLEMS, key=lambda p: (-mean(p[2]), p[0]))
print("순위  평균  범위  등급          휴리스틱                     문제")
for rank, (text, h, scores, _) in enumerate(ranked, 1):
    m = mean(scores)
    print(f"{rank:3d}  {m:5.2f}  {min(scores)}~{max(scores)}   {SCALE[round(m)]:8s}\t{h:2d} {HEURISTICS[h - 1]:14s}\t{text}")
assert [p[0] for p in ranked][:2] == ["삭제를 되돌릴 수 없다", "저장 중인지 표시가 없다"]
assert mean(PROBLEMS[1][2]) == 3.75 and mean(PROBLEMS[5][2]) == 1
must_fix = [p[0] for p in PROBLEMS if mean(p[2]) >= 3]
print("평균 3 이상(출시 전에 고칠 것):", len(must_fix), "건")
assert len(must_fix) == 2 and len(HEURISTICS) == 10

print("평가자  혼자 찾은 수  비율")
for e in EVALUATORS:
    k = sum(e in p[3] for p in PROBLEMS)
    print(f"  {e}        {k}          {k / len(PROBLEMS):.2f}")
print("평가자 수  모형 1-(1-λ)^n   이 자료에서 실제로 찾은 비율(앞에서부터 n 명)")
for n in range(1, 6):
    actual = sum(any(e in p[3] for e in EVALUATORS[:n]) for p in PROBLEMS) / len(PROBLEMS)
    print(f"{n:5d}      {found_ratio(n):.3f}          " + (f"{actual:.2f}" if n <= len(EVALUATORS) else "-"))
assert round(found_ratio(1), 3) == 0.31 and round(found_ratio(5), 3) == 0.844
assert sum(any(e in p[3] for e in "A") for p in PROBLEMS) == 4      # A 혼자서는 6건 중 4건
assert all(any(e in p[3] for e in "ABC") for p in PROBLEMS)         # 세 명이면 이 자료의 6건을 모두 찾는다
print("PASS 심각도 평균 순위, 3 이상 2건, 모형 발견율 1명 0.310 · 5명 0.844")
