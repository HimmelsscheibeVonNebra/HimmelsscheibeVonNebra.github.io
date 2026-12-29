# 1주차 실습: 한 번에 묶어 만드는 기능 수(배치)와 피드백 지연·재작업 비용 모형
FEATURES = 12                             # 만들 기능 수
PHASES = ["요구", "설계", "구현", "시험"]  # 기능 하나의 단계. 단계마다 1주가 든다고 가정
DEFECTIVE = {2, 5, 7, 11}                 # 요구를 잘못 이해한 기능 (시험 단계에서야 드러난다)
REWORK_PER_WEEK = 0.25                    # 결함이 숨어 있던 1주마다 늘어나는 재작업(주)
OVERHEAD = 2                              # 반복 한 번의 계획·회귀 시험·시연 비용(주)
BATCHES = [12, 6, 4, 3, 2, 1]             # 12 = 폭포수(전체를 한 번에), 1 = 기능 하나씩


def schedule(batch):
    """배치마다 요구→설계→구현→시험을 차례로 진행한다. {(기능, 단계): 끝나는 주}"""
    done, week = {}, 0
    for start in range(0, FEATURES, batch):
        group = range(start, min(start + batch, FEATURES))
        for phase in PHASES:
            for f in group:
                week += 1
                done[f, phase] = week
    return done


def evaluate(batch):
    done = schedule(batch)
    delay = {f: done[f, "시험"] - done[f, "요구"] for f in range(FEATURES)}
    rework = sum(delay[f] for f in DEFECTIVE) * REWORK_PER_WEEK
    iterations = len(range(0, FEATURES, batch))
    first = min(done[f, "시험"] for f in range(FEATURES))
    verified = [sum(done[f, "시험"] <= w for f in range(FEATURES)) for w in (12, 24, 36, 48)]
    return first, delay[0], verified, rework, iterations * OVERHEAD


print("배치 | 첫 검증(주) | 피드백 지연 | 12·24·36·48주에 검증된 기능 | 재작업 | 반복 비용 | 합")
results = {}
for b in BATCHES:
    first, delay, verified, rework, overhead = evaluate(b)
    results[b] = rework + overhead
    print(f"{b:4d} | {first:11d} | {delay:11d} | {str(verified):27s} | {rework:6.1f} | {overhead:9d} | {results[b]:.1f}")
    assert delay == 3 * b                 # 지연은 배치 크기에 비례한다
    assert verified[-1] == FEATURES       # 기본 일정 48주 뒤에는 어느 쪽이든 전부 검증된다

best = min(results, key=results.get)
print(f"합이 가장 작은 배치: {best} (추가 비용 {results[best]:.1f}주), 폭포수는 {results[12]:.1f}주")
assert evaluate(12)[2] == [0, 0, 0, 12] and evaluate(3)[2] == [3, 6, 9, 12]
assert results[12] == 38 and results[1] == 27 and best == 3 and results[3] == 17
print("PASS 배치 12의 피드백 지연 36주, 배치 3의 지연 9주와 추가 비용 최소 17주")
