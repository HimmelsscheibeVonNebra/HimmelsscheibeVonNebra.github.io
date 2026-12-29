# 8주차 · 보조 인덱스, 클러스터링, 중복 키, 복합 인덱스, 유지비
from bisect import bisect_left, insort

DEPTS = ["수학", "전자", "컴퓨터"]
N_STUDENTS, PER_PAGE = 24, 4
students = [(2024001 + i, DEPTS[i % 3]) for i in range(N_STUDENTS)]   # (학번, 학과)

def layout(rows):                   # 주어진 순서대로 페이지에 담고 학번 -> (페이지, 슬롯)
    return {sid: divmod(i, PER_PAGE) for i, (sid, _) in enumerate(rows)}

def secondary(rows, rid):           # 학과 -> 레코드 식별자 목록 (중복 키)
    index = {}
    for sid, dept in rows:
        index.setdefault(dept, []).append(rid[sid])
    return index

by_id = layout(students)                                    # 학번 순 배치
by_dept = layout(sorted(students, key=lambda r: (r[1], r[0])))   # 학과 순 배치
print("학과     항목 수  학번 순 배치의 페이지      학과 순 배치의 페이지")
for dept in DEPTS:
    a = sorted({p for p, _ in secondary(students, by_id)[dept]})
    b = sorted({p for p, _ in secondary(students, by_dept)[dept]})
    print(f"{dept:6s} {len(secondary(students, by_id)[dept]):5d}    {str(a):24s} {b}")
    assert len(b) <= len(a)

# 복합 인덱스 (학과, 학번): 앞 필드부터 비교하는 정렬된 항목
composite = sorted((dept, sid) for sid, dept in students)

def prefix_scan(dept):              # 학과 조건: 이진 탐색으로 시작점을 찾고 이어서 읽는다
    start = bisect_left(composite, (dept, 0))
    stop = bisect_left(composite, (dept, float("inf")))
    return start, stop - start

def by_sid_only(sid):               # 학번만 주어지면 앞 필드로 좁힐 수 없어 모든 항목을 본다
    return sum(1 for _ in composite), [e for e in composite if e[1] == sid]

print()
start, count = prefix_scan("전자")
print(f"학과 = 전자: 항목 {start}번부터 {count}개를 이어서 읽는다")
pos = bisect_left(composite, ("전자", 2024011))
print(f"(전자, 2024011): 항목 {pos}번 -> {composite[pos]}")
examined, hit = by_sid_only(2024011)
print(f"학번 = 2024011 만: 항목 {examined}개를 모두 확인 -> {hit}")
assert (start, count) == (8, 8) and composite[pos] == ("전자", 2024011) and examined == 24

# 유지비: 레코드 한 건을 넣으면 데이터 페이지와 모든 인덱스가 함께 바뀐다
new = (2024025, "전자")
index = secondary(students, by_id)
by_id[new[0]] = divmod(len(students), PER_PAGE)             # 1) 데이터 페이지
index[new[1]].append(by_id[new[0]])                         # 2) 보조 인덱스 (학과)
insort(composite, (new[1], new[0]))                         # 3) 복합 인덱스 (학과, 학번)
print()
print(f"삽입 {new}: 위치 {by_id[new[0]]}, 바뀐 구조 3개 (데이터 1 + 인덱스 2)")
print(f"  학과 = 전자 항목 수: 보조 인덱스 {len(index['전자'])}, 복합 인덱스 {prefix_scan('전자')[1]}")
assert by_id[new[0]] == divmod(N_STUDENTS, PER_PAGE) and len(index["전자"]) == prefix_scan("전자")[1] == 9
assert composite == sorted(composite)
print("PASS 클러스터링에 따른 페이지 수와 복합 인덱스의 앞 필드 조건")
