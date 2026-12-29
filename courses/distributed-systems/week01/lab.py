# 1주차 · 부분 고장: 노드가 많을수록 "어딘가는 고장", 그리고 타임아웃만으로는 서버 상태를 알 수 없다
from fractions import Fraction
from random import Random

P_NODE = Fraction(1, 1000)      # 노드 하나가 하루 안에 고장 날 확률 (가정한 값)
P_LOSS = Fraction(1, 10)        # 메시지 하나가 사라질 확률 (요청·응답 각각, 가정한 값)
TRIALS, SEED = 2000, 7

# 1) 노드 n대 중 적어도 하나가 고장 날 확률 = 1 - (1-p)^n
print("노드 수   적어도 하나 고장")
some_down = {}
for n in (1, 10, 100, 1000):
    some_down[n] = 1 - (1 - P_NODE) ** n
    print(f"{n:>6}   {float(some_down[n]):.4f}")

# 2) 요청 한 번의 네 가지 경과. 클라이언트가 보는 것은 "응답" 또는 "타임아웃" 둘뿐이다
def one_call(lost_request, server_crash, lost_reply):
    if lost_request:
        return "타임아웃", "실행 안 됨 (요청 손실)"
    if server_crash:
        return "타임아웃", "실행 안 됨 (실행 전 서버 고장)"
    if lost_reply:
        return "타임아웃", "실행됨 (응답 손실)"
    return "응답", "실행됨"

exact = {"응답": Fraction(0), "타임아웃·실행됨": Fraction(0), "타임아웃·실행 안 됨": Fraction(0)}
for lost_request in (False, True):
    for lost_reply in (False, True):
        p = (P_LOSS if lost_request else 1 - P_LOSS) * (P_LOSS if lost_reply else 1 - P_LOSS)
        seen, truth = one_call(lost_request, False, lost_reply)
        key = seen if seen == "응답" else "타임아웃·" + truth.split(" (")[0]
        exact[key] += p
print("\n경과 (정확한 확률, 서버 고장은 없다고 둠)")
for key, p in exact.items():
    print(f"  {key:<14} {p} = {float(p):.2f}")
timeout = exact["타임아웃·실행됨"] + exact["타임아웃·실행 안 됨"]
executed_given_timeout = exact["타임아웃·실행됨"] / timeout
print(f"타임아웃을 본 클라이언트에게: 실제로는 실행됐을 확률 {executed_given_timeout} = {float(executed_given_timeout):.3f}")

# 3) 같은 모형을 난수로 돌려 본다 (시드를 고정했으므로 매번 같은 결과)
rng = Random(SEED)
count = {}
for _ in range(TRIALS):
    result = one_call(rng.random() < P_LOSS, False, rng.random() < P_LOSS)
    count[result] = count.get(result, 0) + 1
print(f"\n모의 실행 {TRIALS}회 (시드 {SEED})")
for (seen, truth), c in sorted(count.items()):
    print(f"  클라이언트: {seen:<5} 서버: {truth:<16} {c:>5}회")
timeouts = sum(c for (seen, _), c in count.items() if seen == "타임아웃")
hidden = count[("타임아웃", "실행됨 (응답 손실)")]
print(f"  타임아웃 {timeouts}회 가운데 {hidden}회는 서버에서 이미 실행됐다 ({hidden / timeouts:.3f})")

assert some_down[1] == P_NODE and float(some_down[1000]) > 0.63
assert exact["응답"] == Fraction(81, 100) and executed_given_timeout == Fraction(9, 19)
assert sum(exact.values()) == 1 and sum(count.values()) == TRIALS
assert abs(hidden / timeouts - float(executed_given_timeout)) < 0.08
print("PASS 노드 1000대면 하루에 적어도 하나가 고장 날 확률이 0.63을 넘고, 타임아웃의 9/19는 이미 실행된 요청이다")
