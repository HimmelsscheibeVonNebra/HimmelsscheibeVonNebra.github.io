# 9주차: 이미지 조립 — IMAGE_INSTALL 과 IMAGE_FEATURES 를 RDEPENDS 로 닫고 루트 파일시스템 크기를 구한다
IMAGE_INSTALL = ["packagegroup-core-boot", "hello"]
IMAGE_FEATURES = ["ssh-server-dropbear"]
IMAGE_ROOTFS_SIZE = 8192            # KiB.  core-image-minimal 이 정하는 값
IMAGE_OVERHEAD_FACTOR = 1.3
IMAGE_ROOTFS_EXTRA_SPACE = 0        # KiB
FEATURE_PACKAGES = {"ssh-server-dropbear": ["packagegroup-core-ssh-dropbear"]}
# 패키지: (설치 크기 KiB, RDEPENDS)
PACKAGES = {
    "packagegroup-core-boot": (0, ["base-files", "base-passwd", "busybox", "netbase"]),
    "packagegroup-core-ssh-dropbear": (0, ["dropbear"]),
    "base-files": (60, []), "base-passwd": (20, []), "netbase": (16, []),
    "glibc": (2900, []), "busybox": (640, ["glibc"]), "zlib": (90, ["glibc"]),
    "dropbear": (240, ["glibc", "zlib"]), "libfoo": (180, ["glibc", "zlib"]), "hello": (24, ["glibc", "libfoo"]),
}
# 레시피: DEPENDS (빌드할 때 필요한 것)
DEPENDS = {"hello": ["libfoo", "cmake-native", "pkgconfig-native"], "libfoo": ["zlib", "cmake-native"],
           "zlib": [], "cmake-native": [], "pkgconfig-native": []}


def closure(roots, edges):
    """roots 에서 간선을 따라 닿는 모든 이름 (처음 만난 순서)."""
    seen, stack = [], list(reversed(roots))
    while stack:
        name = stack.pop()
        if name not in seen:
            seen.append(name)
            stack.extend(reversed(edges(name)))
    return seen


def rootfs_size(du, base=IMAGE_ROOTFS_SIZE, factor=IMAGE_OVERHEAD_FACTOR, extra=IMAGE_ROOTFS_EXTRA_SPACE):
    """참조 매뉴얼의 식: 내용물 x 여유 배율이 기본 크기보다 작으면 기본 크기를 쓴다."""
    return (base if du * factor < base else int(du * factor)) + extra


def assemble(install, features):
    roots = install + [p for f in features for p in FEATURE_PACKAGES[f]]
    packages = closure(roots, lambda name: PACKAGES[name][1])
    return packages, sum(PACKAGES[p][0] for p in packages)


sizes = {}
for label, install, features in (("부팅만", IMAGE_INSTALL[:1], []), ("+ ssh", IMAGE_INSTALL[:1], IMAGE_FEATURES),
                                 ("+ ssh + hello", IMAGE_INSTALL, IMAGE_FEATURES)):
    packages, du = assemble(install, features)
    sizes[label] = (len(packages), du, rootfs_size(du), rootfs_size(du, base=4096))
    print(f"{label:14} 패키지 {len(packages):>2}개  내용물 {du:>5}K  x1.3 = {int(du * 1.3):>5}K  "
          f"rootfs {sizes[label][2]}K (기본 크기 4096K 라면 {sizes[label][3]}K)")
packages, du = assemble(IMAGE_INSTALL, IMAGE_FEATURES)
print("설치 순서로 본 패키지:", " ".join(packages))
build = closure(["hello"], lambda name: DEPENDS[name])
only_build = [r for r in build if r not in packages]
print("hello 의 DEPENDS 닫힘:", " ".join(build), "| 이미지에 없는 것:", " ".join(only_build))

assert sizes == {"부팅만": (6, 3636, 8192, 4726), "+ ssh": (9, 3966, 8192, 5155), "+ ssh + hello": (11, 4170, 8192, 5421)}
assert "glibc" in packages and "glibc" not in IMAGE_INSTALL
assert only_build == ["cmake-native", "pkgconfig-native"]
assert rootfs_size(7000) == 9100 and rootfs_size(4170, extra=1024) == 9216
print("PASS 패키지 11개 4170K -> 5421K 가 8192K 보다 작아 rootfs 는 8192K, cmake-native 는 빌드에만 쓰이고 이미지에 없다")
