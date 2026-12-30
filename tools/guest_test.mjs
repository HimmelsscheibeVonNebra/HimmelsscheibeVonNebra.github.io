#!/usr/bin/env node
// 모든 실습 예제를 실습 페이지와 같은 게스트(v86)에서 실제로 실행해 본다.
//
//   node tools/guest_test.mjs [과목 slug …]        # 인자가 없으면 전체
//   SHARD=0/3 node tools/guest_test.mjs             # 셋으로 나눈 것 중 첫째 (병렬로 돌릴 때)
//
// tools/build_course.py 가 남긴 tools/.build/manifest.json 을 읽는다.  게스트 이미지는
// 실습실 저장소의 사본에서 읽는다 (환경 변수로 바꾼다):
//   PYTHON_LAB=~/.cache/lab-kit-scratch/ref/python-lab   C_LAB=../c_lang/c-lab
// 통과 조건: 페이지의 ▶ 명령(편집·되돌리기 제외)이 시간 안에 끝나고, 원본 코드의 출력이
// 생성기가 구해 페이지에 실은 "실행 결과"와 같다.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const LABS = {
  python: { dir: process.env.PYTHON_LAB || path.join(os.homedir(), ".cache/lab-kit-scratch/ref/python-lab"), ready: "Lab -- " },
  c: { dir: process.env.C_LAB || path.join(here, "../../c_lang/c-lab"), ready: "C Lab -- " },
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const utf8 = (s) => Buffer.from(s, "latin1").toString("utf8").replace(/\r/g, "");

async function boot(kind) {
  const lab = LABS[kind];
  const p = (rel) => path.join(lab.dir, rel);
  const { V86 } = await import(pathToFileURL(p("build/libv86.mjs")).href);
  const emulator = new V86({
    wasm_path: p("build/v86.wasm"), memory_size: 256 << 20, vga_memory_size: 2 << 20,
    bios: { url: p("bios/seabios.bin") }, vga_bios: { url: p("bios/vgabios.bin") },
    bzimage: { url: p("images/bzImage") }, initrd: { url: p("images/rootfs.cpio.gz") },
    cmdline: "console=ttyS0 rdinit=/init loglevel=1",
    filesystem: { basefs: p("images/9p/fs.json"), baseurl: p("images/9p/base/") },
    autostart: true,
  });
  let serial = "";
  emulator.add_listener("serial0-output-byte", (b) => { serial += String.fromCharCode(b); });
  const waitFor = async (needle, ms, from = 0) => {
    const t = Date.now();
    for (;;) {
      const i = serial.indexOf(needle, from);
      if (i !== -1) return i;
      if (Date.now() - t > ms) throw new Error("timeout: " + needle);
      await sleep(20);
    }
  };
  await waitFor(lab.ready, 240000);
  await sleep(500);
  emulator.serial_send_bytes(0, Buffer.from("stty cols 250\n"));   // 긴 명령의 메아리가 줄바꿈되지 않게
  await sleep(500);
  let seq = 0;
  async function sh(cmd, ms = 120000) {
    const marker = `__DONE_${++seq}__`;
    const from = serial.length;
    emulator.serial_send_bytes(0, Buffer.from(`${cmd}${/&\s*$/.test(cmd) ? " " : "; "}echo ${marker}$?\n`, "utf8"));
    try {
      let idx;
      for (let at = from; ; at = idx + 1) {
        idx = await waitFor(marker, ms, at);
        await waitFor("\n", 5000, idx);
        if (/\d/.test(serial[idx + marker.length])) break;
      }
      // 프롬프트가 뜨기 전에 보낸 명령은 메아리가 두 번 찍힌다: 표식이 든 줄은 출력이 아니다.
      const out = utf8(serial.slice(from, idx)).split("\n").filter((l) => !l.includes(marker)).join("\n");
      return { out, status: parseInt(serial.slice(idx + marker.length), 10) };
    } catch (e) {
      emulator.serial_send_bytes(0, Buffer.from("\x03\n"));
      await sleep(1000);
      return { out: utf8(serial.slice(from)), status: -1, timedOut: true };
    }
  }
  return { emulator, sh };
}

// 1e-15 아래의 부동소수점 반올림 잡음(2.13e-16 과 3.35e-16)은 CPU·Python 판에 따라 달라도 같은 출력으로 본다.
const norm = (s) => s.trimEnd().replace(/\d\.\d+e-(1[5-9]|[2-9]\d)/g, "~0");
const same = (a, b) => norm(a) === norm(b);

const want = process.argv.slice(2);
let weeks = JSON.parse(fs.readFileSync(path.join(here, ".build/manifest.json"), "utf8"));
if (want.length) weeks = weeks.filter((w) => want.includes(w.course));
if (process.env.SHARD) {
  const [i, n] = process.env.SHARD.split("/").map(Number);
  const courses = [...new Set(weeks.map((w) => w.course))];
  weeks = weeks.filter((w) => courses.indexOf(w.course) % n === i);
}
let failed = 0, ran = 0;
for (const kind of Object.keys(LABS)) {
  const mine = weeks.filter((w) => w.machine === kind);
  if (!mine.length) continue;
  const guest = await boot(kind);
  for (const w of mine) {
    for (const f of w.files) await guest.emulator.create_file("/host/" + f, fs.readFileSync(path.join(w.dir, f)));
    const d = `${w.course}-${w.week}`;
    const setup = await guest.sh(`mkdir -p ~/${d} && cp ${w.files.map((f) => "/mnt/host/" + f).join(" ")} ~/${d}/ && cd ~/${d}`);
    for (const ex of w.examples) {
      let matched = ex.expect == null, log = "";
      const problems = setup.status ? ["실습 파일 복사 실패"] : [];
      for (const cmd of ex.cmds) {
        const t = Date.now();
        const r = await guest.sh(cmd);
        ran++;
        const secs = ((Date.now() - t) / 1000).toFixed(1);
        if (r.timedOut) problems.push(`시간 초과: ${cmd}`);
        if (ex.expect != null && r.status === 0 && same(r.out, ex.expect)) matched = true;
        log += `    $ ${cmd}   (${secs}s, 종료 상태 ${r.status})\n${r.out.trimEnd().split("\n").slice(-14).map((l) => "    | " + l).join("\n")}\n`;
      }
      if (!matched) problems.push("출력이 페이지의 실행 결과와 다르다");
      if (problems.length) {
        failed++;
        console.log(`FAIL ${w.course}/${w.week} ${ex.file} — ${problems.join(", ")}\n${log}`);
      } else if (process.env.VERBOSE || ex.expect == null || ex.cmds.length > 1) {
        console.log(`ok   ${w.course}/${w.week} ${ex.file}\n${log}`);
      }
    }
    await guest.sh(`cd ~ && rm -rf ~/${d}`);
  }
  await guest.emulator.destroy();
}
console.log(`명령 ${ran}개 실행, 실패한 예제 ${failed}개`);
process.exit(failed ? 1 : 0);
