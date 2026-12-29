# 10주차 모형: 예외 전파(스택 풀기), catch 선택, finally, try-with-resources 의 닫는 순서
# 호출 스택을 프레임 목록으로 두고, 던져진 예외가 어디에서 잡히는지 한 단계씩 기록한다.
PARENT = {"Exception": "Throwable", "RuntimeException": "Exception", "IOException": "Exception",
          "IllegalArgumentException": "RuntimeException", "NumberFormatException": "IllegalArgumentException",
          "ArithmeticException": "RuntimeException", "InsufficientFundsException": "Exception"}

def is_a(exc, target):                 # exc 가 target 이거나 그 하위 타입인가
    while exc:
        if exc == target:
            return True
        exc = PARENT.get(exc)
    return False

def throw(exc, frames):
    """frames: 바깥(main)부터 안쪽 순서의 (이름, catch 타입들, finally 유무)."""
    log = [f"throw {exc} in {frames[-1][0]}"]
    for name, catches, has_finally in reversed(frames):
        caught = next((c for c in catches if is_a(exc, c)), None)   # 위에서부터 처음 맞는 catch
        if caught:
            log.append(f"{name}: catch ({caught})")
        if has_finally:
            log.append(f"{name}: finally")
        if caught:
            return log + [f"{name} 에서 계속 실행"]
        log.append(f"{name} 종료, 호출자로 전파")
    return log + ["잡는 곳이 없다: 스택 트레이스를 찍고 스레드 종료"]

FRAMES = [("main", ["IllegalArgumentException", "Exception"], False),
          ("readAge", [], True),
          ("parse", ["ArithmeticException"], True)]
for exc in ("NumberFormatException", "ArithmeticException", "IOException"):
    log = throw(exc, FRAMES)
    print(" -> ".join(log))
nfe = throw("NumberFormatException", FRAMES)
assert nfe[1:4] == ["parse: finally", "parse 종료, 호출자로 전파", "readAge: finally"]
assert "main: catch (IllegalArgumentException)" in nfe
assert throw("ArithmeticException", FRAMES)[1:3] == ["parse: catch (ArithmeticException)", "parse: finally"]
assert throw("IOException", FRAMES)[-2] == "main: catch (Exception)"
assert throw("Throwable", FRAMES)[-1].startswith("잡는 곳이 없다")

def try_with_resources(names, body_fails, close_fails=()):
    log, opened, primary, suppressed = [], [], None, []
    for n in names:
        log.append(f"open {n}")
        opened.append(n)
    log.append("body")
    if body_fails:
        primary = "본문 예외"
    for n in reversed(opened):         # 연 순서의 반대로, 예외가 나도 닫는다
        log.append(f"close {n}")
        if n in close_fails:
            if primary:
                suppressed.append(f"close {n} 예외")
            else:
                primary = f"close {n} 예외"
    return log, primary, suppressed

for args in ((["A", "B"], False), (["A", "B"], True, ["B"])):
    log, primary, suppressed = try_with_resources(*args)
    print(", ".join(log), "| 전파되는 예외:", primary, "| 억제된 예외:", suppressed)
assert try_with_resources(["A", "B"], False)[0] == ["open A", "open B", "body", "close B", "close A"]
assert try_with_resources(["A", "B"], True, ["B"])[1:] == ("본문 예외", ["close B 예외"])

balance, amount = 1000, 1500
shortfall = amount - balance           # InsufficientFundsException 이 담는 값
print(f"잔액 {balance}원에서 {amount}원 출금 -> InsufficientFundsException(부족액 {shortfall}원)")
assert shortfall == 500
print("PASS NumberFormatException 은 finally 두 번을 거쳐 main 에서 잡히고, 자원은 B, A 순으로 닫힌다")
