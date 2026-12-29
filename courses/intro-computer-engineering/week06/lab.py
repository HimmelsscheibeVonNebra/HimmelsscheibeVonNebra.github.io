# 6주차 실습: 패킷으로 나눠 보내기, 그리고 받은 데이터를 찾는 비용(비교 횟수) 세기
MESSAGE = "HELLO, NETWORK!"      # 보낼 메시지
CHUNK = 4                        # 패킷 하나에 싣는 글자 수
ARRIVAL = [2, 0, 3, 1]           # 패킷이 도착한 순서 (번호가 뒤섞여 온다)
PAYLOAD, HEADERS = 1000, 20 + 20 # 데이터 1000바이트, 모형 헤더 두 개(각 20바이트)
N, TARGET = 1000, 1998           # 짝수 0, 2, …, 1998 중에서 찾을 값
TREE_KEYS = [8, 3, 10, 1, 6, 14, 4]

def linear_search(items, target):
    return items.index(target) + 1      # 앞에서부터 하나씩 비교한 횟수

def binary_search(items, target):
    low, high, visited = 0, len(items) - 1, []
    while low <= high:
        mid = (low + high) // 2
        visited.append(items[mid])
        if items[mid] == target:
            break
        low, high = (mid + 1, high) if items[mid] < target else (low, mid - 1)
    return visited

def bst_insert(node, key):
    if node is None:
        return {"key": key, "left": None, "right": None}
    side = "left" if key < node["key"] else "right"
    node[side] = bst_insert(node[side], key)
    return node

def bst_path(node, key):
    path = []
    while node is not None:
        path.append(node["key"])
        if key == node["key"]:
            break
        node = node["left"] if key < node["key"] else node["right"]
    return path

print("[1] 메시지를 패킷으로 나누고, 뒤섞여 도착한 것을 번호로 다시 맞춘다")
packets = [(seq, MESSAGE[i:i + CHUNK]) for seq, i in enumerate(range(0, len(MESSAGE), CHUNK))]
received = [packets[i] for i in ARRIVAL]
for seq, data in received:
    print(f"  도착: 번호 {seq}, 데이터 {data!r}")
restored = "".join(data for seq, data in sorted(received))
print(f"  번호순으로 조립: {restored!r}")
ratio = PAYLOAD / (PAYLOAD + HEADERS)
print(f"  헤더 {HEADERS}바이트가 붙으면 데이터 비율 = {PAYLOAD}/{PAYLOAD + HEADERS} = {ratio:.1%}")

print(f"[2] 정렬된 {N}개에서 {TARGET} 찾기")
items = list(range(0, 2 * N, 2))
visited = binary_search(items, TARGET)
bucket = {key: True for key in items}           # 딕셔너리: 키의 해시로 위치를 바로 찾는다
print(f"  선형 탐색 비교 {linear_search(items, TARGET)}회")
print(f"  이진 탐색 비교 {len(visited)}회, 방문한 값 {visited}")
print(f"  딕셔너리 조회 결과 {TARGET in bucket} (평균적으로 크기와 무관한 횟수)")

print("[3] 이진 탐색 트리에서 6 찾기")
root = None
for key in TREE_KEYS:
    root = bst_insert(root, key)
print(f"  삽입 순서 {TREE_KEYS} → 6까지의 경로 {bst_path(root, 6)}")
small = binary_search([2, 5, 8, 12, 16, 23, 38], 16)
print(f"  [2, 5, 8, 12, 16, 23, 38]에서 16: 방문 {small}")

assert restored == MESSAGE and len(packets) == -(-len(MESSAGE) // CHUNK)
assert f"{1000 / 1040:.1%}" == "96.2%"
assert visited[-1] == TARGET and len(visited) <= N.bit_length()      # 이진 탐색은 많아야 ⌊log₂N⌋+1 번
assert small == [12, 23, 16] and (TREE_KEYS != [8, 3, 10, 1, 6, 14, 4] or bst_path(root, 6) == [8, 3, 6])
print("PASS 패킷 재조립과 선형·이진·트리 탐색의 비교 횟수 확인")
