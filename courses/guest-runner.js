const configurations = {
  c: {
    root: "/c-lab/",
    filename: "course-add8.c",
    program: 'gcc -std=c11 -Wall -Wextra -Werror /mnt/host/course-add8.c -o /tmp/course-add8 && /tmp/course-add8',
  },
  network: {
    root: "/python-lab/",
    filename: "course-trace.py",
    program: `set -eu
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
printf 'course lab\n' > "$dir/index.html"
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$dir" > "$dir/server.log" 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true; wait "$server" 2>/dev/null || true; rm -rf "$dir"' EXIT
python3 - <<'PY'
import socket
import time

for attempt in range(40):
    try:
        with socket.create_connection(("127.0.0.1", 8000), timeout=0.5):
            break
    except OSError:
        time.sleep(0.1)
else:
    raise SystemExit("실습 HTTP 서버 시작 실패")
PY
echo '=== 경로 / · 예상 HTTP 200 ==='
python3 /mnt/host/course-trace.py /
echo '=== 없는 경로 · 예상 HTTP 404 ==='
python3 /mnt/host/course-trace.py /missing-example
kill "$server"
wait "$server" 2>/dev/null || true
echo '=== 서버 종료 후 · 예상 TCP 연결 거부 ==='
if python3 /mnt/host/course-trace.py /; then
  echo '오류: 종료된 서버에 연결되었습니다.'
  exit 1
fi
`,
  },
};

export async function runGuest(kind, source, { onOutput, onStatus, signal }) {
  const { root, filename, program } = configurations[kind];
  const script = document.createElement("script");
  script.src = root + "build/libv86.js";
  if (!globalThis.V86) {
    await new Promise((resolve, reject) => {
      script.addEventListener("load", resolve, { once: true });
      script.addEventListener("error", () => reject(new Error("기존 실습실의 v86을 불러오지 못했습니다.")), { once: true });
      signal.addEventListener("abort", () => reject(signal.reason), { once: true });
      document.head.append(script);
    });
  }
  signal.throwIfAborted();
  const emulator = new V86({
    wasm_path: root + "build/v86.wasm",
    memory_size: 256 * 1024 * 1024,
    vga_memory_size: 2 * 1024 * 1024,
    bios: { url: root + "bios/seabios.bin" },
    vga_bios: { url: root + "bios/vgabios.bin" },
    bzimage: { url: root + "images/bzImage" },
    initrd: { url: root + "images/rootfs.cpio.gz" },
    cmdline: "console=ttyS0 rdinit=/init loglevel=1",
    filesystem: {
      basefs: root + "images/9p/fs.json",
      baseurl: root + "images/9p/base/",
    },
    disable_keyboard: true,
    disable_mouse: true,
    autostart: true,
  });
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();
  const marker = "COURSE_" + crypto.randomUUID().replaceAll("-", "");
  const prompt = /student@(?:c|python)-lab:[^\n]*\$ $/;
  let line = "";
  let started = false;
  let capture = false;
  try {
    return await new Promise((resolve, reject) => {
      signal.addEventListener("abort", () => reject(signal.reason), { once: true });
      emulator.add_listener("serial0-output-byte", byte => {
        const char = decoder.decode(Uint8Array.of(byte), { stream: true });
        if (char === "\r") return;
        if (char !== "\n") {
          line += char;
          if (!started && prompt.test(line.replace(/\x1b\[[\d;?]*[A-Za-z]/g, ""))) {
            started = true;
            launch().catch(reject);
          }
          return;
        }
        const completed = line;
        line = "";
        if (completed === marker + "_START") {
          capture = true;
        } else if (completed.startsWith(marker + "_EXIT=")) {
          resolve(Number(completed.split("=")[1]));
        } else if (capture) {
          onOutput(completed);
        }
      });

      async function launch() {
        await emulator.create_file("/host/" + filename, encoder.encode(source));
        await emulator.create_file("/host/course-run.sh", encoder.encode(program));
        signal.throwIfAborted();
        onStatus(kind === "c" ? "가상 머신에서 C 컴파일 및 실행 중…" : "가상 머신에서 로컬 HTTP 요청 실행 중…");
        // Full markers occur only in program output, never in the echoed command.
        const command = `printf '%s%s\\n' '${marker}' '_START'; sh /mnt/host/course-run.sh; rc=$?; printf '%s%s=%s\\n' '${marker}' '_EXIT' "$rc"\n`;
        emulator.serial_send_bytes(0, encoder.encode(command));
      }
    });
  } finally {
    await emulator.destroy();
  }
}
