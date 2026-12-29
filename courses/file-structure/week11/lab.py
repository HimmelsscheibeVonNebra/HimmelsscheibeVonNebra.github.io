# 11주차 · 해시 함수, 버킷, 충돌, 오버플로 체인
N_BUCKETS = 10
BUCKET_CAP = 2                      # 버킷 페이지 하나에 들어가는 항목 수
KEYS = [23, 12, 22, 7, 32, 45, 42, 17, 52, 90, 62]
LOOKUPS = [23, 22, 42, 62, 72, 8]


def h(key):                         # 나머지 함수: 키를 버킷 번호로 바꾼다
    return key % N_BUCKETS


# 버킷 = 페이지의 목록. 첫 페이지가 기본 버킷 페이지, 나머지는 오버플로 페이지
buckets = [[[]] for _ in range(N_BUCKETS)]
collisions = 0
for key in KEYS:
    chain = buckets[h(key)]
    if chain[0]:
        collisions += 1             # 이미 다른 키가 있는 버킷에 들어간다
    if len(chain[-1]) == BUCKET_CAP:
        chain.append([])            # 마지막 페이지가 가득 차면 오버플로 페이지를 잇는다
    chain[-1].append(key)

print("버킷  기본 페이지   오버플로 체인")
for b, chain in enumerate(buckets):
    if chain[0]:
        print(f"{b:3d}   {str(chain[0]):12s}  {chain[1:] or ''}")


def lookup(key):                    # (찾았는가, 읽은 페이지 수, 원래 키와 비교한 횟수)
    reads = compares = 0
    for page in buckets[h(key)]:
        reads += 1
        for stored in page:
            compares += 1
            if stored == key:       # 해시 값이 같아도 원래 키를 비교해야 한다
                return True, reads, compares
    return False, reads, compares


print()
print(" 키  버킷  결과   읽은 페이지  키 비교")
for key in LOOKUPS:
    found, reads, compares = lookup(key)
    print(f"{key:3d} {h(key):4d}   {'있음' if found else '없음'} {reads:8d} {compares:9d}")

pages = sum(len(chain) for chain in buckets)
total_reads = sum(lookup(k)[1] for k in KEYS)
print()
print(f"충돌 {collisions}회, 페이지 {pages}개 (기본 {N_BUCKETS} + 오버플로 {pages - N_BUCKETS})")
print(f"저장된 키 {len(KEYS)}개를 한 번씩 찾을 때 읽는 페이지: 합 {total_reads}, 평균 {total_reads / len(KEYS):.2f}")

assert h(23) == 3 and h(12) == h(22) == 2
assert lookup(62) == (True, 3, 6) and lookup(72) == (False, 3, 6) and lookup(8) == (False, 1, 0)
assert collisions == 6 and pages == 12 and total_reads == 17
print("PASS 정적 해시 파일의 충돌, 오버플로 체인, 검색 비용")
