# 8주차 · 결정 트리: 엔트로피와 정보 이득으로 ID3 트리를 만든다 (잘 알려진 "테니스" 표)
import math

ATTRS = ["날씨", "기온", "습도", "바람"]
ROWS = [("맑음", "더움", "높음", "약함", "아니오"), ("맑음", "더움", "높음", "강함", "아니오"),
        ("흐림", "더움", "높음", "약함", "예"), ("비", "온화", "높음", "약함", "예"),
        ("비", "서늘", "보통", "약함", "예"), ("비", "서늘", "보통", "강함", "아니오"),
        ("흐림", "서늘", "보통", "강함", "예"), ("맑음", "온화", "높음", "약함", "아니오"),
        ("맑음", "서늘", "보통", "약함", "예"), ("비", "온화", "보통", "약함", "예"),
        ("맑음", "온화", "보통", "강함", "예"), ("흐림", "온화", "높음", "강함", "예"),
        ("흐림", "더움", "보통", "약함", "예"), ("비", "온화", "높음", "강함", "아니오")]


def probs(rows):
    labels = [r[-1] for r in rows]
    return [labels.count(c) / len(labels) for c in sorted(set(labels))]


def entropy(rows):                   # H = −Σ p·log2 p
    return 0.0 - sum(p * math.log2(p) for p in probs(rows))


def gini(rows):                      # G = 1 − Σ p²
    return 1 - sum(p * p for p in probs(rows))


def split(rows, a):
    groups = {}
    for r in rows:
        groups.setdefault(r[a], []).append(r)
    return groups


def gain(rows, a, impurity=entropy):  # 정보 이득 = 부모 불순도 − Σ (|S_v|/|S|)·자식 불순도
    return impurity(rows) - sum(len(g) / len(rows) * impurity(g) for g in split(rows, a).values())


def id3(rows, attrs, depth=0):
    labels = [r[-1] for r in rows]
    if len(set(labels)) == 1 or not attrs:                # 순수하거나 더 물을 속성이 없으면 잎
        return max(sorted(set(labels)), key=labels.count)
    best = max(attrs, key=lambda a: gain(rows, a))
    print("  " * depth + f"[{ATTRS[best]}] 이득 " + ", ".join(f"{ATTRS[a]} {gain(rows, a):.3f}" for a in attrs))
    return (best, {v: id3(g, [a for a in attrs if a != best], depth + 1) for v, g in split(rows, best).items()})


def predict(tree, row):
    while isinstance(tree, tuple):
        tree = tree[1][row[tree[0]]]
    return tree


def show(tree, indent=""):
    for value, sub in tree[1].items():
        if isinstance(sub, tuple):
            print(f"{indent}{ATTRS[tree[0]]}={value}:")
            show(sub, indent + "    ")
        else:
            print(f"{indent}{ATTRS[tree[0]]}={value} -> {sub}")


print(f"전체 14행: 예 9, 아니오 5 -> 엔트로피 {entropy(ROWS):.3f}, 지니 {gini(ROWS):.3f}")
for v, g in split(ROWS, 0).items():
    print(f"  날씨={v}: {len(g)}행, 엔트로피 {entropy(g):.3f}, 지니 {gini(g):.3f}")
print("지니 감소량: " + ", ".join(f"{ATTRS[a]} {gain(ROWS, a, gini):.3f}" for a in range(4)))
print("ID3 가 고르는 순서:")
tree = id3(ROWS, [0, 1, 2, 3])
print("완성된 트리:")
show(tree)

gains = [round(gain(ROWS, a), 3) for a in range(4)]
assert round(entropy(ROWS), 3) == 0.940 and gains == [0.247, 0.029, 0.152, 0.048]
assert tree[0] == 0 and tree[1]["흐림"] == "예" and tree[1]["맑음"][0] == 2 and tree[1]["비"][0] == 3
assert all(predict(tree, r) == r[-1] for r in ROWS)
print(f"PASS 뿌리는 날씨(이득 {gains[0]}), 맑음은 습도로, 비는 바람으로 나뉘고 14행을 모두 맞힌다")
