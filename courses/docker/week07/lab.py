# 7주차 실습: 내용 주소 저장소(콘텐츠 스토어)와 manifest (모형)
import hashlib, json
def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()

def pack(data):
    """압축의 대역: 같은 바이트의 연속을 (개수, 값)으로 줄인다. 실제 layer 는 gzip 등을 쓴다."""
    out, i = bytearray(), 0
    while i < len(data):
        j = i
        while j < len(data) and data[j] == data[i] and j - i < 255:
            j += 1
        out += bytes([j - i, data[i]])
        i = j
    return bytes(out)

class Store:
    def __init__(self):
        self.blobs, self.puts = {}, 0

    def put(self, data):                 # 이름은 내용에서 계산된다. 같은 내용은 한 번만 저장된다.
        self.puts += 1
        self.blobs.setdefault(digest(data), data)
        return digest(data)

    def get(self, name):
        if digest(self.blobs[name]) != name:
            raise ValueError("다이제스트 불일치 " + name[:19])
        return self.blobs[name]

def add_image(store, layers, cmd):
    diff_ids = [digest(layer) for layer in layers]              # 풀린 내용의 해시
    layer_digests = [store.put(pack(layer)) for layer in layers]  # 압축된 blob 의 해시
    config = json.dumps({"config": {"Cmd": cmd}, "rootfs": {"diff_ids": diff_ids}}, sort_keys=True).encode()
    manifest = {"schemaVersion": 2, "config": {"digest": store.put(config), "size": len(config)},
                "layers": [{"digest": d, "size": len(store.blobs[d])} for d in layer_digests]}
    return store.put(json.dumps(manifest, sort_keys=True).encode())

def normalize(ref):                      # 짧은 이름 -> 레지스트리/저장소:태그
    head = ref.split("/")[0]
    if "/" not in ref or not ("." in head or ":" in head or head == "localhost"):
        ref = "docker.io/" + ("library/" if "/" not in ref else "") + ref
    return ref if ":" in ref.split("/")[-1] else ref + ":latest"

BASE, NGINX, APP = b"A" * 4000 + b"base-os", b"nginx-binary" * 50, b"my-app" * 50
store = Store()
tags = {normalize("nginx"): add_image(store, [BASE, NGINX], ["nginx"]),
        normalize("ghcr.io/team/app:1.0"): add_image(store, [BASE, APP], ["/app"])}
for ref, name in tags.items():
    manifest = json.loads(store.get(name))
    print(f"{ref}\n  manifest {name[:19]}  config {manifest['config']['digest'][:19]}")
    for layer in manifest["layers"]:
        print(f"  layer    {layer['digest'][:19]}  {layer['size']}바이트")
print("put 호출", store.puts, "번, 저장된 blob", len(store.blobs), "개")
assert list(tags) == ["docker.io/library/nginx:latest", "ghcr.io/team/app:1.0"] and normalize("team/app") == "docker.io/team/app:latest"
assert store.puts == 8 and len(store.blobs) == 7            # 공통 base layer 는 한 번만 저장된다

manifest = json.loads(store.get(tags["docker.io/library/nginx:latest"]))
base_blob = manifest["layers"][0]["digest"]
config = json.loads(store.get(manifest["config"]["digest"]))
print("base layer: 압축 전", len(BASE), "바이트 diffID", config["rootfs"]["diff_ids"][0][:19],
      "/ 압축 후", len(store.blobs[base_blob]), "바이트 digest", base_blob[:19])
assert config["rootfs"]["diff_ids"][0] == digest(BASE) != base_blob
store.blobs[base_blob] = store.blobs[base_blob][:-1] + b"X"   # 디스크의 blob 이 1바이트 바뀌었다
try:
    store.get(base_blob)
    raise AssertionError("변조를 알아채야 한다")
except ValueError as error:
    print("변조된 blob 읽기:", error)
print("PASS 이미지 2개 blob 7개(base 공유), diffID 와 layer digest 는 다르고, 변조는 읽을 때 드러난다")
