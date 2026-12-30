# 17주차 · 종합 실습: 2주차 명령어 실행기에 13주차 캐시를 연결한다
SLOTS, PENALTY = 2, 20                       # 비교할 캐시의 총 슬롯 수, 미스 비용(사이클)
WORDS = {0: 4, 4: 5, 8: 6}                   # 주소열 실험의 메모리
STREAMS = [(0, 4, 0), (0, 8, 0), (0, 8, 0, 4, 0)]
ARRAY = [3, 5, 2, 7, 1, 4, 6, 8]             # 배열 합 프로그램의 입력 (주소 0 부터 4B 씩)
CHECK_TAG = True                             # 배열 합을 돌리는 캐시가 태그를 비교하는가


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


memory = {0: 4, 4: 5}                        # 기본 모형: 캐시에는 블록 번호만 두고 값은 memory 에서 읽는다
cache = [None, None]
hits = total = 0
for address in (0, 4, 0):
    block = address // 4
    slot = block % len(cache)
    print(f"주소 {address}: 블록 {block}, 슬롯 {slot}  {'적중' if cache[slot] == block else '미스'}  값 {memory[address]}")
    hits += cache[slot] == block
    cache[slot] = block
    total += memory[address]
check((hits, total), (1, 13))


def data_cache(memory, sets, ways, block_bytes=4, check_tag=True):    # 값까지 담는 캐시. load 함수와 접근 기록을 돌려준다
    lines, log = [[] for _ in range(sets)], []
    def load(address):
        block, offset = divmod(address, block_bytes)
        entries = lines[block % sets]        # (블록 번호, 데이터) 를 오래된 것부터 둔다
        found = next((e for e in entries if e[0] == block or not check_tag), None)
        log.append((address, found is not None))
        if found:
            entries.remove(found)
        else:
            found = (block, {o: memory.get(block * block_bytes + o) for o in range(0, block_bytes, 4)})
            if len(entries) == ways:
                entries.pop(0)
        entries.append(found)
        return found[1][offset]
    return load, log


def run(program, load):                      # 2주차 실행기. lw 만 캐시를 거친다
    x, pc, count = [0] * 32, 0, 0
    while 0 <= pc < len(program) * 4:
        op, rd, rs1, operand = program[pc // 4]
        count += 1
        if op == "bne":
            pc += operand if x[rd] != x[rs1] else 4
            continue
        x[rd] = load(x[rs1] + operand) if op == "lw" else x[rs1] + (x[operand] if op == "add" else operand)
        x[0], pc = 0, pc + 4
    return x, count


print(f"총 {SLOTS}슬롯, 4B 블록   직접 매핑   2-way LRU   태그를 안 보는 직접 매핑   (적중, 합)")
for stream in STREAMS:
    row = []
    for sets, ways, tagged in ((SLOTS, 1, True), (SLOTS // 2, 2, True), (SLOTS, 1, False)):
        load, log = data_cache(WORDS, sets, ways, check_tag=tagged)
        row.append((sum(load(a) for a in stream), sum(hit for _, hit in log)))
    print(f"{stream!s:18s}" + "".join(f"{str((h, s)):>13s}" for s, h in row))
    assert row[0][0] == row[1][0] == sum(WORDS[a] for a in stream)
program = [("addi", 5, 0, len(ARRAY)), ("lw", 7, 6, 0), ("add", 10, 10, 7), ("addi", 6, 6, 4), ("addi", 5, 5, -1), ("bne", 5, 0, -16)]
array = {4 * i: value for i, value in enumerate(ARRAY)}
print("블록   명령 수  미스  사이클  유효 CPI  a0   접근 기록(o 적중, x 미스)")
for block_bytes in (4, 8, 16):
    load, log = data_cache(array, SLOTS, 1, block_bytes, CHECK_TAG)
    x, count = run(program, load)
    misses = sum(not hit for _, hit in log)
    cycles = count + misses * PENALTY
    print(f"{block_bytes:3d}B {count:8d} {misses:5d} {cycles:7d} {cycles / count:8.2f} {x[10]:5d}   {''.join('xo'[hit] for _, hit in log)}")
    assert [a for a, _ in log] == list(array) and count == 1 + 5 * len(ARRAY)
    assert x[10] == sum(ARRAY), f"캐시가 틀린 값을 주었다: a0={x[10]}, 바른 합 {sum(ARRAY)}"
print(f"PASS 기본 모형 적중 {hits}회와 합 {total}, 캐시를 바꾸어도 배열 합 {x[10]} 은 같다")
