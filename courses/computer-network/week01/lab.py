# 1주차 · 요청 경로의 상태 모형과 지연 예산 (네트워크를 쓰지 않는다)
NAMES = {"localhost": "127.0.0.1"}        # 리졸버가 아는 이름
LISTEN = {("127.0.0.1", 8000)}            # 서버가 듣고 있는 주소와 포트
SILENT = set()                            # 응답 없이 패킷을 버리는 주소와 포트
PATHS = {"/"}                             # 서버에 있는 경로
D, R, S = 20, 40, 10                      # 이름 해석, 왕복 시간, 서버 처리 (ms)
BYTES, MBPS = 50_000, 10                  # 응답 크기(B)와 링크 속도(Mbit/s)
QUEUED = 0                                # 병목 링크에서 응답 앞에 줄 선 1500B 패킷 수
TIMEOUT = 3000                            # TCP 연결 제한 시간 (ms)

STAGES = ["없음", "이름 해석", "TCP 연결", "HTTP 응답"]
CASES = [("정상 요청", "localhost", 8000, "/"), ("없는 경로", "localhost", 8000, "/missing-example"),
         ("서버 없는 포트", "localhost", 8001, "/"), ("모르는 이름", "no-such.invalid", 8000, "/")]


def request(host, port, path):            # (마지막 성공 단계, 결과, 결과를 안 시각 ms)
    if host not in NAMES:
        return 0, "이름 해석 실패", D
    address = (NAMES[host], port)
    if address in SILENT:
        return 1, "연결 시간 초과", D + TIMEOUT
    if address not in LISTEN:
        return 1, "연결 거부", D + R       # 거절 응답도 왕복 한 번 뒤에 도착한다
    return 3, "200" if path in PATHS else "404", D + R + R + S


def diagnose(result):                     # 결과 글자만 보고 마지막 성공 단계를 거꾸로 추론한다
    return 3 if result.isdigit() else 0 if result.startswith("이름") else 1


def transmit(size, mbps):                 # 전송(직렬화) 시간 ms = 비트 수 / 속도
    return size * 8 / (mbps * 1000)


def timeline(d, r, s, size, mbps, queued=0):   # 사건을 하나씩 쌓아 간다. 편도 전파는 r / 2
    t, log = 0, []
    for name, kind, ms in [("이름 해석 끝", "이름", d), ("SYN 이 서버에 도착", "전파", r / 2),
                           ("SYN+ACK 도착, 연결 성립", "전파", r / 2), ("HTTP 요청이 서버에 도착", "전파", r / 2),
                           ("서버 처리 끝", "처리", s), ("앞선 패킷이 모두 나감", "큐잉", queued * transmit(1500, mbps)),
                           ("응답의 첫 비트 도착", "전파", r / 2), ("응답의 마지막 비트 도착", "전송", transmit(size, mbps))]:
        t += ms
        log.append((t, name, kind, ms))
    return log


print("요청            결과              마지막 성공    결과를 안 시각(ms)")
for title, host, port, path in CASES:
    stage, result, when = request(host, port, path)
    print(f"{title} | {result} | {STAGES[stage]} | {when}")
    assert diagnose(result) == stage

print("\n정상 요청의 시간표 (ms)")
log = timeline(D, R, S, BYTES, MBPS, QUEUED)
for t, name, kind, ms in log:
    print(f"{t:8.1f}  +{ms:5.1f} {kind}  {name}")
budget = {}
for _, _, kind, ms in log:
    budget[kind] = budget.get(kind, 0) + ms
total = log[-1][0]
print("지연 예산: " + " + ".join(f"{kind} {ms:.1f}" for kind, ms in budget.items()) + f" = {total:.1f} ms")
assert abs(total - (D + 2 * R + S + (BYTES + 1500 * QUEUED) * 8 / (MBPS * 1000))) < 1e-9

print("\n조건 하나만 바꾸면")
for title, r, mbps in [("그대로", R, MBPS), ("속도 10배", R, MBPS * 10), ("왕복 시간 절반", R / 2, MBPS)]:
    print(f"  {title}: {timeline(D, r, S, BYTES, mbps, QUEUED)[-1][0]:.1f} ms")
one = 2 * R + S + transmit(BYTES, MBPS)
print(f"객체 6개(큐잉 제외): 매번 새 연결 {D + 6 * one:.0f} ms, 연결 유지 {D + R + 6 * (one - R):.0f} ms")

assert timeline(20, 40, 10, 50_000, 10)[-1][0] == 150 and timeline(15, 30, 5, 25_000, 20)[-1][0] == 90
print(f"PASS 결과마다 마지막 성공 단계를 찾고, 첫 요청의 지연 예산 {total:.1f} ms 를 확인했다")
