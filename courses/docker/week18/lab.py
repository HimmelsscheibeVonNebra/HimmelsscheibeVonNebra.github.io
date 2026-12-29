# 18주차 실습: 두 진입 경로의 합류 지점과 파드의 네트워크 namespace 공유 (모형)
PATHS = {
    "docker run": ["docker CLI", "dockerd", "containerd tasks 서비스", "containerd-shim-runc-v2", "runc"],
    "kubelet(CRI)": ["kubelet", "containerd CRI 플러그인", "containerd tasks 서비스",
                     "containerd-shim-runc-v2", "runc"],
    "kubelet(dockershim)": ["kubelet", "dockershim", "dockerd", "containerd tasks 서비스",
                            "containerd-shim-runc-v2", "runc"],
}
SPEC_OF = {"manifest·config·layer": "image-spec", "레지스트리와의 HTTP 통신": "distribution-spec",
           "번들의 config.json": "runtime-spec"}

def common_suffix(a, b):
    """두 경로가 끝에서부터 공유하는 구간."""
    shared = []
    while len(shared) < min(len(a), len(b)) and a[-1 - len(shared)] == b[-1 - len(shared)]:
        shared.append(a[-1 - len(shared)])
    return shared[::-1]

class NetNS:
    def __init__(self, owner, ip):
        self.owner, self.ip, self.ports = owner, ip, {}

    def listen(self, port, who):
        if port in self.ports:
            raise OSError(f"{self.ip}:{port} 는 {self.ports[port]} 가 이미 사용 중")
        self.ports[port] = who

def namespace_entry(netns, own):
    """OCI 스펙의 linux.namespaces 항목: 새로 만들거나, 경로로 기존 것에 들어간다."""
    return {"type": "network"} if own else {"type": "network", "path": f"/proc/<{netns.owner} 의 PID>/ns/net"}

for name, path in PATHS.items():
    print(f"{name:20} {len(path)}단계: " + " -> ".join(path))
shared = common_suffix(PATHS["docker run"], PATHS["kubelet(CRI)"])
print("합류 지점:", shared[0], "· 공유 구간", len(shared), "단계")
assert shared == ["containerd tasks 서비스", "containerd-shim-runc-v2", "runc"]
removed = [p for p in PATHS["kubelet(dockershim)"] if p not in PATHS["kubelet(CRI)"]]
print("dockershim 경로에서 빠진 것:", removed)
assert removed == ["dockershim", "dockerd"] and len(PATHS["kubelet(dockershim)"]) - len(PATHS["kubelet(CRI)"]) == 1
for artifact, spec in SPEC_OF.items():
    print(f"  {artifact:22} -> OCI {spec}")
assert len(set(SPEC_OF.values())) == 3

web_ns, sidecar_ns = NetNS("web", "172.17.0.2"), NetNS("sidecar", "172.17.0.3")     # Docker: 컨테이너마다 하나
web_ns.listen(80, "web"); sidecar_ns.listen(80, "sidecar")
print("Docker 컨테이너 둘:", web_ns.ip, web_ns.ports, "/", sidecar_ns.ip, sidecar_ns.ports, namespace_entry(web_ns, own=True))
pod_ns = NetNS("pause", "10.244.0.5")              # 파드: 샌드박스(pause)가 netns 하나를 붙들고 있다
entries = {"web": namespace_entry(pod_ns, own=False), "sidecar": namespace_entry(pod_ns, own=False)}
for name, entry in entries.items():
    print(f"  파드의 {name:8} {entry}")
pod_ns.listen(80, "web")
try:
    pod_ns.listen(80, "sidecar")
    raise AssertionError("포트 충돌이 나야 한다")
except OSError as error:
    print("파드 안에서 두 번째 80번:", error)
pod_ns.listen(9090, "sidecar")
print("파드의 주소 하나에 열린 포트:", pod_ns.ports)
assert "path" not in namespace_entry(web_ns, own=True) and entries["web"] == entries["sidecar"]
assert pod_ns.ports == {80: "web", 9090: "sidecar"} and len({web_ns.ip, sidecar_ns.ip}) == 2
print("PASS 두 경로는 tasks 서비스에서 만나 3단계를 공유하고, 파드의 컨테이너는 netns 하나를 나눠 쓴다")
