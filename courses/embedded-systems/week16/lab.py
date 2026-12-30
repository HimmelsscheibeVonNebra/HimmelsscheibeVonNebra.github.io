# 16주차: 종합 설계 검토 — 센서 노드 설계를 항목별 숫자로 점검한다 (값은 가상의 설계안)
TASKS = [("센서 읽기", 10, 1.0), ("필터", 10, 1.5), ("표시", 50, 4.0), ("통신", 100, 8.0)]   # (작업, 주기 ms, 실행 ms)
BAUD, RECORD_BYTES, RECORD_HZ = 115200, 16, 100       # UART 8N1 로 기록 16바이트를 초당 100번 보낸다
FLASH_KB, RAM_BYTES = 64, 8192
CODE_KB, BOOT_KB = 38, 8
RAM_USE = {".data + .bss": 3072, "스택": 1024, "수신 버퍼": 256, "송신 버퍼": 256}
I_RUN_MA, I_SLEEP_MA, BATTERY_MAH, USABLE, NEED_DAYS = 12.0, 2.0, 2000, 0.8, 7
WDT_MS = 50
MARGIN = 0.8                                          # 자원은 80 % 까지만 쓴다
checks = []


def check(name, value, ok):
    checks.append(ok)
    print(f"{name:<14} {value:<44} {'통과' if ok else '실패'}")


def next_pow2(n):
    p = 1
    while p < n:
        p *= 2
    return p


print("항목           계산                                         판정")
util = sum(cost / period for _, period, cost in TASKS)
check("CPU 이용률", f"{util:.0%} (한도 {MARGIN:.0%})", util <= MARGIN)
loop_ms = sum(cost for _, _, cost in TASKS)           # 모든 작업이 한 바퀴에 몰릴 때
longest, shortest = max(c for _, _, c in TASKS), min(p for _, p, _ in TASKS)
check("가장 긴 작업", f"{longest} ms ≤ 가장 짧은 주기 {shortest} ms (한 바퀴 최악 {loop_ms} ms)", longest <= shortest)
capacity = BAUD // 10                                 # 8N1 은 바이트당 10비트
load = RECORD_BYTES * RECORD_HZ
check("UART 부하", f"{load} / {capacity} B/s = {load / capacity:.1%}", load <= MARGIN * capacity)
block_ms = max(cost for _, _, cost in TASKS)          # main 이 버퍼를 비우지 못하는 가장 긴 시간
burst = -(-capacity * block_ms // 1000)               # 그동안 들어올 수 있는 바이트 수 (올림)
need = next_pow2(int(burst) + 1)
check("수신 버퍼", f"{block_ms} ms 동안 {int(burst)} 바이트 → 크기 {need}", RAM_USE["수신 버퍼"] >= need)
flash = (CODE_KB + BOOT_KB) / FLASH_KB
check("플래시", f"{CODE_KB} + {BOOT_KB} = {CODE_KB + BOOT_KB} KB / {FLASH_KB} KB = {flash:.1%}", flash <= MARGIN)
ram = sum(RAM_USE.values()) / RAM_BYTES
check("RAM", f"{sum(RAM_USE.values())} / {RAM_BYTES} 바이트 = {ram:.2%}", ram <= MARGIN)
avg_ma = util * I_RUN_MA + (1 - util) * I_SLEEP_MA
days = BATTERY_MAH * USABLE / avg_ma / 24
check("배터리", f"평균 {avg_ma:.2f} mA → {days:.1f} 일 (요구 {NEED_DAYS} 일)", days >= NEED_DAYS)
check("워치독", f"타임아웃 {WDT_MS} ms ≥ 최악 루프의 2배 {2 * loop_ms} ms", WDT_MS >= 2 * loop_ms)
slow = RECORD_BYTES * RECORD_HZ / (9600 // 10)
print(f"보율을 9600 으로 낮추면 UART 부하 {slow:.0%} → 보낼 수 없다")

assert abs(util - 0.41) < 1e-9 and loop_ms == 14.5 and (load, capacity) == (1600, 11520)
assert (int(burst), need) == (93, 128) and abs(flash - 0.71875) < 1e-9 and abs(ram - 0.5625) < 1e-9
assert abs(avg_ma - 6.1) < 1e-9 and round(days, 1) == 10.9 and all(checks) and len(checks) == 8
print("PASS 8개 항목 통과: CPU 41 %, UART 13.9 %, 수신 버퍼 128 이상, 플래시 71.9 %, RAM 56.25 %, 배터리 10.9 일")
