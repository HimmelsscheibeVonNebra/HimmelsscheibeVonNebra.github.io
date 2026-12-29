# 10주차 실습: 브리지 · veth 쌍 · IPAM 을 딕셔너리로 만든 모형
import ipaddress

class Bridge:
    def __init__(self, name, subnet):
        self.name, self.net, self.used = name, ipaddress.ip_network(subnet), set()
        self.ports = {}                      # 브리지에 꽂힌 호스트 쪽 veth -> 컨테이너 이름
        self.gateway = self.allocate()       # 첫 주소는 브리지 자신(게이트웨이)

    def allocate(self):                      # 모형의 IPAM: 비어 있는 가장 낮은 주소
        address = next(ip for ip in self.net.hosts() if ip not in self.used)
        self.used.add(address)
        return address

containers, veth_count = {}, 0

def run(name, bridge=None):
    """컨테이너의 네트워크 namespace 를 만들고, bridge 가 있으면 veth 쌍으로 잇는다."""
    global veth_count
    netns = {"lo": ipaddress.ip_address("127.0.0.1")}
    if bridge is not None:
        veth_count += 1
        host_end = f"veth{veth_count}"       # 한쪽 끝은 호스트 namespace 에 남아 브리지에 꽂힌다
        bridge.ports[host_end] = name
        netns.update(eth0=bridge.allocate(), peer=host_end, bridge=bridge, gateway=bridge.gateway)
    containers[name] = netns
    return netns

def send(src, dst_ip):
    """src 컨테이너에서 dst_ip 로 가는 패킷이 지나는 장치를 돌려준다."""
    netns, dst = containers[src], ipaddress.ip_address(dst_ip)
    if dst in (netns["lo"], netns.get("eth0")):
        return ["lo"]
    if "eth0" not in netns:
        return None                          # --network none: lo 뿐이라 갈 길이 없다
    bridge = netns["bridge"]
    path = [f"{src}:eth0", netns["peer"], bridge.name]
    if dst == bridge.gateway:
        return path
    if dst in bridge.net:                    # 같은 서브넷: 브리지가 상대 veth 로 넘긴다
        for port, name in bridge.ports.items():
            if containers[name]["eth0"] == dst:
                return path + [port, f"{name}:eth0"]
        return None
    for other in containers.values():        # 다른 브리지의 컨테이너: 모형에서는 차단
        if other.get("eth0") == dst:
            return path + ["차단(다른 브리지)"]
    return path + ["호스트 라우팅"]             # 기본 경로 -> 게이트웨이 -> 호스트 (NAT 는 11주차)
docker0, appnet = Bridge("docker0", "172.17.0.0/16"), Bridge("br-app", "172.18.0.0/16")
run("web", docker0), run("db", docker0), run("api", appnet), run("job")
print("브리지   게이트웨이      꽂힌 veth")
for bridge in (docker0, appnet):
    print(f"{bridge.name:8} {str(bridge.gateway):15} {bridge.ports}")
for name, netns in containers.items():
    print(f"{name:4} 인터페이스 {[k for k in netns if k in ('lo', 'eth0')]} 주소 {netns.get('eth0', '-')}")
CASES = [("web", "172.17.0.3"), ("web", "172.17.0.1"), ("web", "172.18.0.2"), ("web", "192.0.2.50"),
         ("web", "127.0.0.1"), ("job", "172.17.0.2")]
paths = {}
for src, dst in CASES:
    paths[(src, dst)] = send(src, dst)
    print(f"{src} -> {dst:11}: {paths[(src, dst)]}")
assert (str(docker0.gateway), str(containers["web"]["eth0"]), str(containers["db"]["eth0"])) == \
    ("172.17.0.1", "172.17.0.2", "172.17.0.3")
assert paths[("web", "172.17.0.3")] == ["web:eth0", "veth1", "docker0", "veth2", "db:eth0"]
assert paths[("web", "192.0.2.50")][-1] == "호스트 라우팅" and paths[("job", "172.17.0.2")] is None
assert paths[("web", "172.18.0.2")][-1] == "차단(다른 브리지)" and str(containers["api"]["eth0"]) == "172.18.0.2"
free = docker0.net.num_addresses - 2 - len(docker0.used)
print("172.17.0.0/16 에 남은 주소:", free)
assert free == 65531
print("PASS web 172.17.0.2 -> db 172.17.0.3 은 veth1, docker0, veth2 를 지난다 (장치 5개)")
