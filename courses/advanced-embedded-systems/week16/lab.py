# 16주차: A/B 갱신 상태 기계 — 비활성 슬롯에 쓰고, 검증하고, 부팅 횟수로 실패를 세어 되돌린다
import hashlib

BOOTLIMIT = 3
HEALTHY = {b"rootfs v1", b"rootfs v2"}             # 부팅해서 서비스까지 뜨는 이미지.  v3 은 뜨지 않는다


class Device:
    def __init__(self):
        self.slot = {"A": b"rootfs v1", "B": b""}
        self.env = {"active": "A", "bootcount": 0, "upgrade_available": 0}     # U-Boot 환경 변수

    def other(self):
        return "B" if self.env["active"] == "A" else "A"

    def install(self, image, digest, written=None):
        """갱신 클라이언트: 비활성 슬롯에만 쓴다.  written 은 전원이 나가기 전까지 쓴 바이트 수."""
        target = self.other()
        self.slot[target] = image[:written]
        if hashlib.sha256(self.slot[target]).hexdigest() != digest:
            return f"슬롯 {target} 검증 실패 -> 전환하지 않음"
        self.env.update(active=target, bootcount=0, upgrade_available=1)
        return f"슬롯 {target} 에 기록, 다음 부팅에 시험"

    def boot(self):
        """부트로더: 시험 중이면 bootcount 를 올리고, bootlimit 를 넘으면 altbootcmd 로 이전 슬롯을 고른다."""
        if self.env["upgrade_available"]:
            self.env["bootcount"] += 1
            if self.env["bootcount"] > BOOTLIMIT:
                self.env.update(active=self.other(), bootcount=0, upgrade_available=0)
        ok = self.slot[self.env["active"]] in HEALTHY
        if ok and self.env["upgrade_available"]:               # 사용자 공간의 상태 점검이 통과하면 확정한다
            self.env.update(bootcount=0, upgrade_available=0)
        return self.env["active"], ok


def update(device, label, image, written=None):
    digest = hashlib.sha256(image).hexdigest()                 # 서버가 서명해 보내는 값이라고 본다
    print(f"[{label}] {device.install(image, digest, written)}")
    boots = []
    while True:
        slot, ok = device.boot()
        boots.append((slot, ok))
        print(f"   부팅 {len(boots)}: 슬롯 {slot} {device.slot[slot].decode():10} {'정상' if ok else '실패'}  {device.env}")
        if ok:
            return boots


device = Device()
good = update(device, "v2: 정상 이미지", b"rootfs v2")
bad = update(device, "v3: 부팅하지 못하는 이미지", b"rootfs v3")
cut = update(device, "v2 를 다시 쓰다 전원이 나감", b"rootfs v2 new", written=6)

assert good == [("B", True)]
assert bad == [("A", False), ("A", False), ("A", False), ("B", True)]
assert cut == [("B", True)] and device.slot["A"] == b"rootfs"
assert device.env == {"active": "B", "bootcount": 0, "upgrade_available": 0}
assert device.slot["B"] == b"rootfs v2"
print("PASS 나쁜 이미지는 3번 실패한 뒤 4번째 부팅에서 슬롯 B 로 되돌아가고, 쓰다 만 이미지는 전환조차 되지 않는다")
