# 1주차: 요구사항으로 MCU 후보를 걸러 낸다 — 플래시, RAM, CPU 이용률, 단가
# 요구사항 (값을 바꿔 다시 돌려 본다)
CODE_KB, RAM_KB = 40, 5            # 펌웨어 크기와 RAM 사용량 추정
PERIOD_MS = 1                      # 제어 루프 주기 = 마감 시간
CYCLES_PER_LOOP = 12_000           # 한 주기에 필요한 CPU 사이클 수
MARGIN = 0.8                       # 자원은 80 % 까지만 쓴다
UNITS = 100_000                    # 생산 수량
# 가상의 후보: (이름, 플래시 KB, RAM KB, 클록 MHz, 단가 원)
CANDIDATES = [("A", 16, 1, 8, 600), ("B", 64, 8, 48, 1500), ("C", 512, 128, 168, 6000)]


def evaluate(code_kb=CODE_KB, ram_kb=RAM_KB, cycles=CYCLES_PER_LOOP):
    """후보마다 (플래시 사용률, RAM 사용률, CPU 이용률, 합격 여부)를 구한다."""
    rows = {}
    for name, flash, ram, mhz, price in CANDIDATES:
        cycles_per_period = mhz * 1_000_000 * PERIOD_MS // 1000    # 한 주기 동안 쓸 수 있는 사이클
        use = (code_kb / flash, ram_kb / ram, cycles / cycles_per_period)
        rows[name] = (*use, all(u <= MARGIN for u in use))
    return rows


def cheapest(rows):
    ok = [(price, name) for name, _, _, _, price in CANDIDATES if rows[name][3]]
    return min(ok)[1] if ok else None


rows = evaluate()
print("후보  플래시   RAM     CPU    판정")
for name, (f, r, c, ok) in rows.items():
    print(f"  {name}   {f:6.1%} {r:6.1%} {c:6.1%}   {'합격' if ok else '탈락'}")
choice = cheapest(rows)
price = {n: p for n, _, _, _, p in CANDIDATES}
slack_us = PERIOD_MS * 1000 * (1 - rows[choice][2])
saving = (price["C"] - price[choice]) * UNITS
print(f"선택: {choice}  (합격한 후보 중 가장 싸다)")
print(f"마감 여유: 주기 {PERIOD_MS * 1000} us 중 {slack_us:.0f} us 가 남는다")
print(f"C 대신 {choice} 를 쓰면 {UNITS} 대에서 {saving:,} 원을 아낀다")
grown = cheapest(evaluate(code_kb=56))
print(f"펌웨어가 56 KB 로 커지면 선택: {grown}  (B 의 플래시 사용률 {56 / 64:.1%})")

assert choice == "B" and not rows["A"][3] and rows["C"][3]
assert abs(rows["B"][2] - 0.25) < 1e-9 and round(slack_us) == 750
assert saving == 450_000_000 and grown == "C"
print("PASS 세 후보 중 B 가 여유 20 % 를 지키면서 가장 싸다 (플래시 62.5 %, CPU 25 %)")
