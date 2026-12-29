# 6주차 실습: 비TTY attach 스트림의 8바이트 헤더 프레임과 로그 버퍼 (모형)
import struct

STDIN, STDOUT, STDERR = 0, 1, 2
HEADER = ">BxxxI"                     # 스트림 종류 1바이트, 0 세 바이트, 길이 4바이트(빅 엔디언)

def frame(stream, payload):
    return struct.pack(HEADER, stream, len(payload)) + payload

def demux(chunks):
    """조각조각 도착하는 바이트열에서 (스트림, 내용) 프레임을 꺼낸다."""
    buffer, frames = b"", []
    for chunk in chunks:
        buffer += chunk
        while len(buffer) >= 8:
            stream, size = struct.unpack(HEADER, buffer[:8])
            if len(buffer) < 8 + size:
                break                  # 내용이 아직 다 오지 않았다
            frames.append((stream, buffer[8:8 + size]))
            buffer = buffer[8 + size:]
    if buffer:
        raise ValueError("프레임이 중간에 끊겼다")
    return frames

def ring_log(lines, max_bytes, drain_every, blocking):
    """느린 로그 드라이버 앞의 버퍼. drain_every 줄마다 한 줄만 디스크에 쓴다."""
    queue, size, written, dropped, blocked = [], 0, [], 0, 0
    for count, line in enumerate(lines, 1):
        if queue and size + len(line) > max_bytes:
            if blocking:               # 차단 모드: 자리가 날 때까지 컨테이너의 write 가 멈춘다
                blocked += 1
                size -= len(queue[0]); written.append(queue.pop(0))
                queue.append(line); size += len(line)
            else:                      # 비차단 모드(모형): 새 줄을 버린다
                dropped += 1
        else:
            queue.append(line); size += len(line)
        if count % drain_every == 0 and queue:
            size -= len(queue[0]); written.append(queue.pop(0))
    return written + queue, dropped, blocked

OUTPUT = [(STDOUT, b"hello\n"), (STDERR, b"oops\n"), (STDOUT, b"bye\n")]
wire = b"".join(frame(stream, data) for stream, data in OUTPUT)
print("첫 프레임의 헤더:", wire[:8].hex(" "), "· 전체", len(wire), "바이트")
for offset in range(0, len(wire), 13):
    print(f"  오프셋 {offset:2}: {wire[offset:offset + 13].hex(' ')}")
chunks = [wire[i:i + 5] for i in range(0, len(wire), 5)]      # 5바이트씩 끊겨 도착
frames = demux(chunks)
for stream, data in frames:
    print(f"  {'stdout' if stream == STDOUT else 'stderr'}: {data!r}")
assert wire[:8] == bytes([1, 0, 0, 0, 0, 0, 0, 6]) and len(wire) == 39 and len(chunks) == 8
assert frames == OUTPUT
tty_stream = b"".join(data for _, data in OUTPUT)             # TTY 가 있으면 헤더 없이 한 스트림
print("TTY 일 때:", len(tty_stream), "바이트, stdout/stderr 구분 없음")
try:
    demux([wire[:-1]])
    raise AssertionError("끊긴 프레임을 알아채야 한다")
except ValueError as error:
    print("마지막 1바이트가 빠지면:", error)

LINES = [f"line {i:03d} ".encode() + b"x" * 91 + b"\n" for i in range(30)]   # 100바이트짜리 30줄
kept, dropped, blocked = ring_log(LINES, max_bytes=1000, drain_every=3, blocking=False)
print(f"비차단 1000바이트 버퍼: 기록 {len(kept)}줄, 유실 {dropped}줄")
all_kept, none_dropped, waits = ring_log(LINES, max_bytes=1000, drain_every=3, blocking=True)
print(f"차단 모드: 기록 {len(all_kept)}줄, 유실 {none_dropped}줄, write 가 멈춘 횟수 {waits}")
assert len(kept) + dropped == 30 and dropped > 0 and all_kept == LINES and none_dropped == 0
assert (len(kept), dropped, waits) == (18, 12, 12)
print("PASS 헤더 8바이트 + 내용, 39바이트에서 프레임 3개 복원, 비차단 버퍼는 30줄 중 12줄 유실")
