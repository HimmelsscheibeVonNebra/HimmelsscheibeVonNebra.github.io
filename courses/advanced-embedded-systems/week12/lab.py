# 12주차: 부트 흐름 — U-Boot 환경 변수 스크립트를 실행해 적재 주소를 검사하고, systemd 유닛의 시작 순서를 구한다
import re
from graphlib import TopologicalSorter

MIB = 1024 * 1024
FILE_SIZE = {"Image": 18 * MIB, "board.dtb": 48 * 1024}            # 부트 파티션의 파일 크기
ENV = {
    "kernel_addr_r": "0x40200000", "fdt_addr_r": "0x41000000", "console": "ttyAMA0,115200", "rootdev": "/dev/mmcblk0p2",
    "loadkernel": "load mmc 0:1 ${kernel_addr_r} Image", "loadfdt": "load mmc 0:1 ${fdt_addr_r} board.dtb",
    "setargs": "setenv bootargs console=${console} root=${rootdev} rootwait ro",
    "bootcmd": "run loadkernel; run loadfdt; run setargs; booti ${kernel_addr_r} - ${fdt_addr_r}",
}
# 유닛: After= (이 유닛들이 시작된 뒤에 시작한다)
UNITS = {"sysinit.target": [], "basic.target": ["sysinit.target"], "network.target": ["basic.target"],
         "dropbear.service": ["network.target"], "sensor-logger.service": ["network.target", "basic.target"],
         "multi-user.target": ["basic.target", "dropbear.service", "sensor-logger.service"]}


def run(env, name, memory, log):
    """env[name] 을 ; 로 나눠 한 명령씩 실행한다.  ${변수} 는 실행 직전에 푼다."""
    for command in env[name].split(";"):
        words = re.sub(r"\$\{(\w+)\}", lambda m: env[m.group(1)], command).split()
        if words[0] == "run":
            run(env, words[1], memory, log)
        elif words[0] == "load":                                   # load <장치> <파티션> <주소> <파일>
            start = int(words[3], 16)
            memory[words[4]] = (start, start + FILE_SIZE[words[4]])
            log.append(f"load   {words[4]:10} -> {start:#x} ~ {memory[words[4]][1]:#x}")
        elif words[0] == "setenv":
            env[words[1]] = " ".join(words[2:])
            log.append(f"setenv {words[1]}=\"{env[words[1]]}\"")
        elif words[0] == "booti":                                  # booti <커널> <initrd 또는 -> <dtb>
            (a0, a1), (b0, b1) = memory["Image"], memory["board.dtb"]
            overlap = a0 < b1 and b0 < a1
            log.append("booti  " + ("실패: 커널과 dtb 의 영역이 겹친다" if overlap else f"커널 시작, bootargs=\"{env['bootargs']}\""))
            return not overlap
    return False


def boot(env):
    env, memory, log = dict(env), {}, []
    ok = run(env, "bootcmd", memory, log)
    for line in log:
        print("  " + line)
    return ok, memory, env.get("bootargs")


print("[fdt_addr_r = 0x41000000]")
ok_bad, memory_bad, _ = boot(ENV)
print("[fdt_addr_r = 0x43000000]")
ok, memory, bootargs = boot(ENV | {"fdt_addr_r": "0x43000000"})
order = list(TopologicalSorter(UNITS).static_order())
print("systemd 시작 순서:", " -> ".join(order))

assert not ok_bad and memory_bad["Image"] == (0x40200000, 0x41400000)
assert ok and memory["board.dtb"] == (0x43000000, 0x4300C000)
assert bootargs == "console=ttyAMA0,115200 root=/dev/mmcblk0p2 rootwait ro"
assert order.index("network.target") < order.index("sensor-logger.service") < order.index("multi-user.target")
assert order[0] == "sysinit.target" and order[-1] == "multi-user.target"
print("PASS 18M 커널은 0x41400000 까지 차지하므로 dtb 를 0x41000000 에 두면 겹치고, 0x43000000 이면 부팅한다")
