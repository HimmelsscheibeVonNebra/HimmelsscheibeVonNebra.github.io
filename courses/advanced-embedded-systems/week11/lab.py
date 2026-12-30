# 11주차: 커널 설정 조각 병합과 디바이스 트리 — 드라이버가 붙으려면 CONFIG 와 노드가 둘 다 맞아야 한다
DEFCONFIG = {"CONFIG_SERIAL_OF_PLATFORM": "y", "CONFIG_I2C": "y", "CONFIG_USB": "n", "CONFIG_SPI": "n"}
# SRC_URI 에 적힌 순서대로 (.cfg 파일 이름, 내용)
FRAGMENTS = [
    ("usb.cfg", "CONFIG_USB=y\nCONFIG_USB_EHCI_HCD_PLATFORM=y"),
    ("sensor.cfg", "CONFIG_I2C_GPIO=y\nCONFIG_BMP280=m"),
    ("trim.cfg", "# CONFIG_I2C is not set"),
]
REQUIRES = {"CONFIG_USB_EHCI_HCD_PLATFORM": "CONFIG_USB", "CONFIG_I2C_GPIO": "CONFIG_I2C", "CONFIG_BMP280": "CONFIG_I2C"}
# SoC 의 .dtsi: 노드 -> 속성
SOC_DTSI = {"uart0": {"compatible": "ns16550a", "status": "okay"},
            "i2c0": {"compatible": "i2c-gpio", "status": "disabled"},
            "usb0": {"compatible": "generic-ehci", "status": "disabled"},
            "usb1": {"compatible": "generic-ehci", "status": "disabled"}}
# 보드의 .dts: 같은 노드의 속성을 덮어쓰고 자식 노드를 더한다
BOARD_DTS = {"i2c0": {"status": "okay"}, "usb0": {"status": "okay"},
             "i2c0/sensor@76": {"compatible": "bosch,bme280", "reg": "0x76"}}
DRIVER_OPTION = {"ns16550a": "CONFIG_SERIAL_OF_PLATFORM", "i2c-gpio": "CONFIG_I2C_GPIO",
                 "generic-ehci": "CONFIG_USB_EHCI_HCD_PLATFORM", "bosch,bme280": "CONFIG_BMP280"}


def merge_config(defconfig, fragments):
    """뒤 조각이 앞의 값을 덮어쓴다.  그다음 의존 옵션이 꺼진 항목은 Kconfig 처럼 떨어뜨린다."""
    config, requested = dict(defconfig), {}
    for name, text in fragments:
        for line in text.splitlines():
            option, value = (line.split()[1], "n") if line.endswith(" is not set") else line.split("=")
            config[option], requested[option] = value, (value, name)
    for option, need in REQUIRES.items():
        if config.get(option, "n") != "n" and config.get(need, "n") == "n":
            config[option] = "n"
    dropped = [(o, v, f) for o, (v, f) in requested.items() if config[o] != v]
    return config, dropped


def merge_dt(base, board):
    tree = {node: dict(props) for node, props in base.items()}
    for node, props in board.items():
        tree.setdefault(node, {}).update(props)
    return tree


def probe(tree, config):
    """노드와 그 부모가 okay 이고, compatible 에 맞는 드라이버 옵션이 y 나 m 이어야 드라이버가 붙는다."""
    result = {}
    for node, props in tree.items():
        chain = [node.rsplit("/", 1)[0], node] if "/" in node else [node]
        enabled = all(tree[n].get("status", "okay") == "okay" for n in chain)
        option = DRIVER_OPTION[props["compatible"]]
        built = config.get(option, "n") != "n" and all(result[n] == "붙음" for n in chain[:-1])
        result[node] = "꺼진 노드" if not enabled else "붙음" if built else "드라이버 없음"
        print(f"  {node:15} {props['compatible']:13} status={tree[node].get('status', 'okay'):9} {option}={config.get(option, 'n')}  -> {result[node]}")
    return result


tree = merge_dt(SOC_DTSI, BOARD_DTS)
print("[조각 셋 모두]")
config, dropped = merge_config(DEFCONFIG, FRAGMENTS)
print("  요청했지만 반영되지 않은 옵션:", [f"{o}={v} ({f})" for o, v, f in dropped])
bad = probe(tree, config)
print("[trim.cfg 를 뺀 뒤]")
config, dropped_fixed = merge_config(DEFCONFIG, FRAGMENTS[:2])
good = probe(tree, config)

assert [o for o, _, _ in dropped] == ["CONFIG_I2C_GPIO", "CONFIG_BMP280"] and dropped_fixed == []
assert bad == {"uart0": "붙음", "i2c0": "드라이버 없음", "usb0": "붙음", "usb1": "꺼진 노드", "i2c0/sensor@76": "드라이버 없음"}
assert good == {"uart0": "붙음", "i2c0": "붙음", "usb0": "붙음", "usb1": "꺼진 노드", "i2c0/sensor@76": "붙음"}
assert config["CONFIG_BMP280"] == "m" and tree["i2c0"] == {"compatible": "i2c-gpio", "status": "okay"}
print("PASS trim.cfg 가 CONFIG_I2C 를 끄면 옵션 둘이 조용히 사라져 i2c0 과 센서에 드라이버가 붙지 않는다")
