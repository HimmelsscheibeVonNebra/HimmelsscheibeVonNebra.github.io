# 13주차 · TCP 바이트 스트림에서 메시지 경계를 복원하는 두 방법과 시퀀스 번호
CHUNKS = [b"ab", b"c\nd", b"ef\n"]           # 도착한 조각 (합쳐서 10바이트 이하로)
MESSAGES = [b"a\nb", b"", b"xyz"]             # 길이 필드 방식으로 보낼 메시지
ISN, DATA_BYTES = 1000, 500                   # 클라이언트의 SYN 번호와 보낼 데이터 양


def decode(chunks, trace=False):              # 줄바꿈까지 모이면 메시지 하나를 완성한다
    pending = b''
    messages = []
    for chunk in chunks:
        *complete, pending = (pending + chunk).split(b'\n')
        messages.extend(complete)
        if trace:
            print(f"  도착 {str(chunk):10} 완성 {str(complete):12} 보류 {pending}")
    return messages, pending


def all_splits(data):                         # 경계마다 자르거나 둔다: 2^(길이-1)가지
    for mask in range(2 ** (len(data) - 1)):
        parts, last = [], 0
        for i in range(1, len(data)):
            if mask >> (i - 1) & 1:
                parts.append(data[last:i])
                last = i
        yield parts + [data[last:]]


def pack(messages):                           # 2바이트 길이 + 내용
    return b"".join(len(m).to_bytes(2, "big") + m for m in messages)


def unpack(chunks):
    pending, messages = b"", []
    for chunk in chunks:
        pending += chunk
        while len(pending) >= 2 and len(pending) >= 2 + int.from_bytes(pending[:2], "big"):
            end = 2 + int.from_bytes(pending[:2], "big")
            messages.append(pending[2:end])
            pending = pending[end:]
    return messages, pending


print("[1] 줄 단위 복원")
result = decode(CHUNKS, trace=True)
print(f"  결과 {result[0]}, 남은 보류분 {result[1]}")

stream = b"".join(CHUNKS)
*complete, rest = stream.split(b"\n")           # 독립 계산: 전체를 한 번에 자른 답
expected = (complete, rest)
splits = list(all_splits(stream))
same = sum(decode(parts) == expected for parts in splits)
print(f"[2] {len(stream)}바이트를 나누는 {len(splits)}가지 중 올바른 것: {same}가지")

print("[3] 내용에 줄바꿈이 있는 메시지", MESSAGES)
lines = decode([b"".join(m + b"\n" for m in MESSAGES)])[0]
wire = pack(MESSAGES)
end = 0
for number, m in enumerate(MESSAGES, 1):
    end += 2 + len(m)
    print(f"  메시지 {number}: 길이 2B + 내용 {len(m)}B → {end}번째 바이트에서 끝난다")
print(f"  줄바꿈 방식의 복원: {len(lines)}개 {lines}")
print(f"  길이 방식의 복원:   {len(unpack([wire])[0])}개 {unpack([wire])[0]} (전체 {len(wire)}B)")

print("[4] 시퀀스 번호")
number = ISN
for name, length in (("SYN", 1), ("데이터", DATA_BYTES), ("FIN", 1)):
    print(f"  {name}: {number}~{number + length - 1}, 받은 뒤 ACK {number + length}")
    number += length

# 모든 분할, 그리고 길이 방식에서 한 바이트씩 도착하는 경우까지 검산한다
assert result == expected and same == len(splits), "조각의 경계에 따라 결과가 달라진다"
assert decode([b"ab", b"c\nd", b"ef\n"]) == decode([b"abc\ndef\n"]) == ([b"abc", b"def"], b"")
assert unpack([wire[i:i + 1] for i in range(len(wire))]) == unpack([wire]) == (MESSAGES, b"")
assert number == ISN + DATA_BYTES + 2
print(f"PASS 분할 {len(splits)}가지에서 같은 메시지 {len(result[0])}개, 최종 ACK {number}")
