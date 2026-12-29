# 13주차 모형: 스트림은 지연 평가되는 파이프라인이다
# 파이썬 제너레이터로 "최종 연산이 한 원소씩 끌어당기는" 동작을 흉내 낸다. 병렬 스트림은 다루지 않는다.
STUDENTS = [("kim", "CS", 3.9), ("lee", "EE", 3.2), ("park", "CS", 3.6), ("choi", "EE", 3.8), ("han", "CS", 2.9)]
log = []

class Stream:
    def __init__(self, source):
        self.source = source                       # 아직 아무것도 실행하지 않는다

    def filter(self, pred, tag="filter"):
        def gen(up=self.source):
            for x in up:
                log.append(f"{tag}({x[0] if isinstance(x, tuple) else x})")
                if pred(x):
                    yield x
        return Stream(gen())

    def map(self, fn):
        def gen(up=self.source):
            for x in up:
                log.append(f"map({x[0]})")
                yield fn(x)
        return Stream(gen())

    def sorted(self):                              # 상태가 있는 연산: 앞 단계를 모두 끌어온 뒤 내보낸다
        def gen(up=self.source):
            yield from sorted(up)
        return Stream(gen())

    def limit(self, n):                            # 단락 연산: n 개를 채우면 더 끌어오지 않는다
        def gen(up=self.source):
            if n > 0:
                for count, x in enumerate(up, 1):
                    yield x
                    if count == n:
                        return
        return Stream(gen())

    def to_list(self):                             # 최종 연산
        return list(self.source)

pipeline = Stream(iter(STUDENTS)).filter(lambda s: s[2] >= 3.5).map(lambda s: s[0]).sorted()
print("최종 연산 전의 기록:", log)
assert log == []                                   # 중간 연산만으로는 아무 일도 일어나지 않는다
names = pipeline.to_list()
print("toList() 뒤의 기록 :", " ".join(log))
print("평점 3.5 이상, 이름순:", names)
assert names == ["choi", "kim", "park"] and log[:3] == ["filter(kim)", "map(kim)", "filter(lee)"]

log.clear()
first_two = Stream(iter(STUDENTS)).filter(lambda s: s[1] == "CS").map(lambda s: s[0]).limit(2).to_list()
print("CS 학생 앞의 2명    :", first_two, "/ 기록:", " ".join(log))
assert first_two == ["kim", "park"] and len([e for e in log if e.startswith("filter")]) == 3

loop = []                                          # 같은 일을 하는 반복문 (결과가 같아야 한다)
for name, dept, gpa in STUDENTS:
    if gpa >= 3.5:
        loop.append(name)
assert sorted(loop) == names

groups = {}                                        # groupingBy(Stu::dept, averagingDouble(Stu::gpa))
for name, dept, gpa in STUDENTS:
    groups.setdefault(dept, []).append(gpa)
average = {dept: round(sum(g) / len(g), 2) for dept, g in sorted(groups.items())}
split = {flag: sum(1 for s in STUDENTS if (s[2] >= 3.0) == flag) for flag in (False, True)}
best = max(STUDENTS, key=lambda s: s[2])
print("학과별 평균:", average, "/ 3.0 기준 인원:", split, "/ 최고 평점:", best[0])
assert average == {"CS": 3.47, "EE": 3.5} and split == {False: 1, True: 4} and best[0] == "kim"
print("PASS 최종 연산 전 기록 0건, limit(2) 는 filter 를 3번만 호출, 결과 [choi, kim, park]")
