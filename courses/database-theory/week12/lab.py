# 12주차 · 조인 알고리즘의 페이지 입출력 횟수, 선택도 추정, 선택 내리기
from math import ceil

PAGE = 10                                                 # 페이지당 튜플 수
BUFFER = 6                                                # 버퍼 페이지 수 B
R = [(oid, oid * oid % 100) for oid in range(200)]        # 주문(oid, cid): cid 가 치우쳐 있다
S = [(cid, cid % 5) for cid in range(100)]                # 고객(cid, city)
M, N = ceil(len(R) / PAGE), ceil(len(S) / PAGE)           # 각 릴레이션의 페이지 수


def pages(rel):
    return [rel[i:i + PAGE] for i in range(0, len(rel), PAGE)]


def block_nested_loop(r, s, block):
    """바깥 r 을 block 페이지씩 읽고, 그때마다 안쪽 s 전체를 읽는다. block=1 이면 페이지 중첩 루프."""
    out, reads, rp = [], 0, pages(r)
    for i in range(0, len(rp), block):
        chunk = [t for p in rp[i:i + block] for t in p]
        reads += len(rp[i:i + block])
        for sp in pages(s):
            reads += 1
            out += [(a, b, d) for a, b in chunk for c, d in sp if b == c]
    return out, reads


def grace_hash_join(r, s, parts):
    """두 입력을 조인 속성의 해시로 parts 개로 나눠 쓴 뒤, 같은 번호의 분할끼리 해시 표로 조인한다."""
    r_parts = [[t for t in r if t[1] % parts == i] for i in range(parts)]
    s_parts = [[t for t in s if t[0] % parts == i] for i in range(parts)]
    io = len(pages(r)) + len(pages(s))                    # 분할하며 읽기
    io += sum(len(pages(p)) for p in r_parts + s_parts)   # 분할 결과 쓰기
    out = []
    for rp, sp in zip(r_parts, s_parts):
        assert len(pages(sp)) <= BUFFER - 2, "분할이 메모리에 들어가지 않는다"
        table = {}
        for c, d in sp:
            table.setdefault(c, []).append(d)
        out += [(a, b, d) for a, b in rp for d in table.get(b, [])]
        io += len(pages(rp)) + len(pages(sp))             # 분할을 다시 읽어 조인
    return out, io


def sort_merge(r, s):
    """조인 속성으로 정렬된 두 입력을 한 번씩 읽는다. s.cid 가 키이므로 되돌아가지 않는다."""
    r, s, out, j = sorted(r, key=lambda t: t[1]), sorted(s), [], 0
    for a, b in r:
        while s[j][0] < b:
            j += 1
        if s[j][0] == b:
            out.append((a, b, s[j][1]))
    return out, M + N


def sort_cost(n_pages):                                   # 외부 정렬: 패스마다 읽기와 쓰기 한 번씩
    runs, passes = ceil(n_pages / BUFFER), 1              # 0번 패스: 버퍼 크기의 런을 만든다
    while runs > 1:
        runs, passes = ceil(runs / (BUFFER - 1)), passes + 1   # (B−1)개씩 합병
    return 2 * n_pages * passes


print(f"R {len(R)}튜플 {M}페이지, S {len(S)}튜플 {N}페이지, 버퍼 {BUFFER}페이지")
page_nl, cost_page = block_nested_loop(R, S, 1)
block_nl, cost_block = block_nested_loop(R, S, BUFFER - 2)
hashed, cost_hash = grace_hash_join(R, S, BUFFER - 1)
merged, cost_merge = sort_merge(R, S)
cost_sm = sort_cost(M) + sort_cost(N) + cost_merge
print(f"페이지 중첩 루프  M + M·N        = {cost_page}")
print(f"블록 중첩 루프    M + ⌈M/(B−2)⌉·N = {cost_block}")
print(f"정렬 합병         정렬 {sort_cost(M)} + {sort_cost(N)}, 합병 {cost_merge} = {cost_sm}")
print(f"분할 해시 조인    3(M + N)       = {cost_hash}")
assert sorted(page_nl) == sorted(block_nl) == sorted(hashed) == sorted(merged) and len(hashed) == 200
assert (cost_page, cost_block, cost_sm, cost_hash) == (220, 70, 150, 90)

v_r, v_s = len({b for _, b in R}), len({c for c, _ in S})   # V(cid, R), V(cid, S): 서로 다른 값의 수
est_join = len(R) * len(S) // max(v_r, v_s)
est_sel, real_sel = len(R) / v_r, sum(b == 0 for _, b in R)
print(f"V(cid,R) = {v_r}, V(cid,S) = {v_s}: 조인 크기 추정 {est_join}, 실제 {len(hashed)}")
print(f"σ cid=0 (R): 추정 {est_sel:.1f}튜플, 실제 {real_sel}튜플 (균등 분포 가정이 깨진다)")
assert (v_r, est_join, real_sel) == (22, 200, 20) and round(est_sel, 1) == 9.1

# σ city=0 (R ⋈ S) = R ⋈ σ city=0 (S): 선택을 먼저 하면 조인에 들어가는 튜플이 줄어든다
late = [t for t in hashed if t[2] == 0]
s_small = [t for t in S if t[1] == 0]
early, _ = grace_hash_join(R, s_small, BUFFER - 1)
print(f"선택을 나중에: 중간 결과 {len(hashed)}튜플 → {len(late)}튜플 / 먼저: S {len(S)}→{len(s_small)}튜플, 결과 {len(early)}튜플")
assert sorted(late) == sorted(early) and (len(s_small), len(late)) == (20, 40)
print("PASS 네 알고리즘의 결과가 같고 페이지 입출력은 220, 70, 150, 90 이다")
