# 11주차: SPI 는 시프트 레지스터 두 개의 맞교환, I2C 는 주소와 ACK 로 진행하는 상태 기계
MASTER_TX, SLAVE_TX = 0xA5, 0x3C                  # SPI 로 주고받을 바이트
I2C_DEVICES = {0x48: "온도 센서", 0x68: "시계"}    # 버스에 달린 가상의 슬레이브 (7비트 주소)
I2C_HZ = 100_000


def spi_exchange(master, slave):
    """클록 한 번마다 양쪽이 MSB 를 내보내고 상대의 비트를 LSB 로 받는다 (모드 0, MSB 먼저)."""
    log = []
    for clk in range(8):
        mosi, miso = (master >> 7) & 1, (slave >> 7) & 1
        master = ((master << 1) & 0xFF) | miso
        slave = ((slave << 1) & 0xFF) | mosi
        log.append((clk + 1, mosi, miso, master, slave))
    return master, slave, log


def wired_and(*drivers):
    return int(all(drivers))                      # 오픈 드레인: 하나라도 0 을 내면 선은 0


def i2c_write(addr, data):
    """START, 주소 + W, 데이터 바이트들, STOP.  9번째 클록에서 SDA 가 0 이면 ACK 다."""
    trace = ["S", f"{(addr << 1) | 0:02X}"]
    ack = wired_and(1, 0 if addr in I2C_DEVICES else 1) == 0     # 주소가 맞는 슬레이브만 SDA 를 당긴다
    trace.append("A" if ack else "N")
    sent = 0
    if ack:
        for byte in data:
            trace += [f"{byte:02X}", "A"]
            sent += 1
    trace.append("P")                             # NACK 를 받으면 바로 STOP 으로 버스를 놓는다
    clocks = 9 * (1 + sent)                       # 바이트마다 8비트 + ACK 1비트
    return trace, sent, clocks


m, s, log = spi_exchange(MASTER_TX, SLAVE_TX)
print("SPI  클록  MOSI  MISO  마스터 레지스터  슬레이브 레지스터")
for clk, mosi, miso, mreg, sreg in log:
    print(f"     {clk:>3} {mosi:>5} {miso:>5}      {mreg:08b}        {sreg:08b}")
print(f"8 클록 뒤: 마스터 0x{m:02X}, 슬레이브 0x{s:02X}  (서로의 바이트가 맞바뀌었다)")
print("모드  CPOL  CPHA  샘플링 에지")
for mode in range(4):
    cpol, cpha = mode >> 1, mode & 1
    print(f"  {mode} {cpol:>5} {cpha:>5}   {'상승' if cpol == cpha else '하강'} 에지")
ok, sent_ok, clocks_ok = i2c_write(0x48, [0x01, 0x60])
bad, sent_bad, clocks_bad = i2c_write(0x50, [0x01, 0x60])
print("I2C 0x48 에 쓰기:", " ".join(ok), f" 보낸 데이터 {sent_ok}바이트, 클록 {clocks_ok}개,",
      f"{clocks_ok / I2C_HZ * 1e6:.0f} us")
print("I2C 0x50 에 쓰기:", " ".join(bad), f" 보낸 데이터 {sent_bad}바이트 (응답하는 장치가 없다)")
print(f"주소 바이트: 0x48 쓰기 = 0x{0x48 << 1:02X}, 0x48 읽기 = 0x{(0x48 << 1) | 1:02X}")

assert (m, s) == (SLAVE_TX, MASTER_TX) and log[0][1:3] == (1, 0)
assert ok == ["S", "90", "A", "01", "A", "60", "A", "P"] and (sent_ok, clocks_ok) == (2, 27)
assert bad == ["S", "A0", "N", "P"] and sent_bad == 0
assert wired_and(1, 1) == 1 and wired_and(1, 0) == 0
print("PASS SPI 8 클록에 0xA5 와 0x3C 가 맞바뀌고, I2C 0x48 쓰기는 S 90 A 01 A 60 A P (270 us) 다")
