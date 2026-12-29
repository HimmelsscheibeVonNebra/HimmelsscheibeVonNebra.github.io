# 12주차 실습: 플러그인 초기화 순서와 참조 추적 가비지 컬렉션 (containerd 를 단순화한 모형)
from graphlib import TopologicalSorter

PLUGINS = {  # 플러그인 -> 먼저 초기화되어야 하는 플러그인 (이름은 모형용으로 줄였다)
    "content": [], "snapshotter": [], "metadata": ["content", "snapshotter"],
    "runtime v2": ["metadata"], "images 서비스": ["metadata"],
    "tasks 서비스": ["runtime v2", "metadata"], "gRPC 서버": ["images 서비스", "tasks 서비스"],
}
order = list(TopologicalSorter(PLUGINS).static_order())
print("초기화 순서:", " -> ".join(order))
assert all(order.index(dep) < order.index(p) for p, deps in PLUGINS.items() for dep in deps)
assert order[-1] == "gRPC 서버" and order.index("metadata") > 1

REFS = {  # 객체 -> 그 객체가 참조하는 객체
    "image:nginx": ["blob:manifest-nginx", "snap:nginx"],
    "blob:manifest-nginx": ["blob:config-nginx", "blob:layer-base", "blob:layer-nginx"],
    "image:app": ["blob:manifest-app", "snap:app"],
    "blob:manifest-app": ["blob:config-app", "blob:layer-base", "blob:layer-app"],
    "snap:nginx": ["snap:base"], "snap:app": ["snap:base"],          # 스냅샷은 부모를 참조한다
    "container:web": ["snap:web-rw"], "snap:web-rw": ["snap:nginx"],  # 컨테이너의 쓰기 계층
    "lease:pull-42": ["blob:layer-new"],                              # 내려받는 중인 blob
}
ROOT_KINDS = ("image:", "container:", "lease:")

def ref_count(refs, name):
    return sum(targets.count(name) for targets in refs.values())

def collect(refs, store):
    """루트에서 닿는 것을 표시(mark)하고, 닿지 않는 객체를 저장소에서 지운다(sweep)."""
    marked, stack = set(), [o for o in store if o.startswith(ROOT_KINDS)]
    while stack:
        current = stack.pop()
        if current not in marked:
            marked.add(current)
            stack.extend(refs.get(current, []))
    garbage = sorted(store - marked)
    for name in garbage:
        store.discard(name)
        refs.pop(name, None)
    return garbage

def remove(refs, store, root):             # docker rmi, docker rm, lease 만료: 루트 하나만 지운다
    store.discard(root)
    del refs[root]

STORE = set(REFS) | {target for targets in REFS.values() for target in targets}
print("객체", len(STORE), "개")
print("참조 수: layer-base", ref_count(REFS, "blob:layer-base"), "· snap:base", ref_count(REFS, "snap:base"),
      "· snap:nginx", ref_count(REFS, "snap:nginx"))
assert ref_count(REFS, "blob:layer-base") == 2 and ref_count(REFS, "snap:nginx") == 2
assert collect(REFS, STORE) == [] and len(STORE) == 16                 # 처음에는 지울 것이 없다
STEPS = [("image:app 삭제", "image:app"), ("lease 만료", "lease:pull-42"), ("image:nginx 삭제", "image:nginx"),
         ("container:web 삭제", "container:web")]
swept = {}
for label, root in STEPS:
    remove(REFS, STORE, root)
    swept[label] = collect(REFS, STORE)
    print(f"{label:18} -> 수거 {swept[label]}")
    print(f"{'':18}    남은 객체 {len(STORE)}개, layer-base 참조 {ref_count(REFS, 'blob:layer-base')}")
assert swept["image:app 삭제"] == ["blob:config-app", "blob:layer-app", "blob:manifest-app", "snap:app"]
assert swept["lease 만료"] == ["blob:layer-new"]
assert "snap:nginx" not in swept["image:nginx 삭제"] and "blob:layer-base" in swept["image:nginx 삭제"]
assert swept["container:web 삭제"] == ["snap:base", "snap:nginx", "snap:web-rw"] and STORE == set()
print("PASS 공유 layer 는 마지막 참조가 사라질 때 수거되고, lease 가 있는 동안 내려받는 blob 은 보호된다")
