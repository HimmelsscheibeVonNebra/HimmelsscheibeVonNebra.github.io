"use strict";

// 실습 페이지(courses/<과목>/weekNN/session2_lab.html)의 가상 머신.
// 같은 도메인에 공개된 실습실(Python Lab, C Lab)의 v86 게스트를 부팅하고,
// 그 주차의 실습 파일을 게스트의 ~/weekNN 에 넣은 뒤 터미널(xterm.js)에 연결한다.
//
//   <body data-vm='{ "root": "/python-language/", "ready": "Lab -- ", "prompt": "…",
//                    "dir": "week03", "files": ["lab.py"], "bootSeconds": "5–15" }'>
//
// 페이지 구조와 동작은 Python Lab 의 js/lab.js 를 따른다: ▶ 버튼은 명령을 터미널에
// 입력하고, 터미널에서 고친 파일은 아래 "소스" 목록에 반영된다(게스트의 lab-srcwatch).
(function () {
  const vm = JSON.parse(document.body.dataset.vm || "{}");
  const statusEl = document.getElementById("status");
  const runButtons = Array.from(document.querySelectorAll("button[data-cmd]"));
  const home = "/home/student";
  let ready = false;

  function setStatus(text) {
    statusEl.dataset.state = ready ? "ready" : "booting";
    statusEl.textContent = text;
  }
  runButtons.forEach((b) => { b.disabled = true; });

  // ---------------------------------------------------------------- 예제 고르기
  const panels = Array.from(document.querySelectorAll(".ex-panel"));
  const sourceSets = Array.from(document.querySelectorAll(".ex-sources"));
  const pickButtons = Array.from(document.querySelectorAll("button[data-pick]"));
  const hashExample = () => {
    const m = location.hash.match(/[#&]ex=([^&]+)/);
    return m ? decodeURIComponent(m[1]) : null;
  };
  const panelOf = (id) => panels.find((p) => p.dataset.ex === id) || null;
  function showPanel(panel) {
    const id = panel.dataset.ex;
    panels.forEach((p) => { p.hidden = p !== panel; });
    sourceSets.forEach((s) => { s.hidden = s.dataset.ex !== id; });
    pickButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.pick === id)));
  }
  function pick(id, scroll) {
    const panel = panelOf(id);
    if (!panel) return;
    showPanel(panel);
    if (scroll) document.getElementById("run-lab").scrollIntoView();
  }
  if (panels.length) showPanel(panelOf(hashExample()) || panels[0]);
  pickButtons.forEach((b) => b.addEventListener("click", () => {
    pick(b.dataset.pick, false);
    history.replaceState(null, "", "#ex=" + encodeURIComponent(b.dataset.pick));
  }));
  window.addEventListener("hashchange", () => {
    const id = hashExample();
    if (id) pick(id, true);
  });

  if (typeof V86 === "undefined" || typeof Terminal === "undefined") {
    setStatus("가상 머신을 불러오지 못했습니다. 네트워크 연결을 확인하고 새로고침하세요. 아래 소스는 내려받아 python3 로 실행할 수 있습니다.");
    return;
  }

  // ---------------------------------------------------------------- 터미널과 머신
  // 크기는 게스트 프로필의 "stty rows 30 cols 100" 과 같아야 한다.
  const term = new Terminal({
    cols: 100,
    rows: 30,
    fontSize: 14,
    fontFamily: '"SF Mono", Menlo, Consolas, "DejaVu Sans Mono", "D2Coding", monospace',
    cursorBlink: true,
    scrollback: 5000,
    theme: { background: "#0f141b", foreground: "#d6dbe4" },
  });
  term.open(document.getElementById("terminal"));

  const r = (rel) => vm.root + rel;
  const emulator = new V86({
    wasm_path: r("build/v86.wasm"),
    memory_size: 256 * 1024 * 1024,
    vga_memory_size: 2 * 1024 * 1024,
    bios: { url: r("bios/seabios.bin") },
    vga_bios: { url: r("bios/vgabios.bin") },
    bzimage: { url: r("images/bzImage") },
    initrd: { url: r("images/rootfs.cpio.gz") },
    cmdline: "console=ttyS0 rdinit=/init loglevel=1",
    filesystem: { basefs: r("images/9p/fs.json"), baseurl: r("images/9p/base/") },
    disable_keyboard: true,
    disable_mouse: true,
    autostart: true,
  });
  window.labEmulator = emulator;          // 브라우저 콘솔에서 진단할 때 쓴다

  const encoder = new TextEncoder();
  const decoder = new TextDecoder();
  const promptRe = new RegExp(vm.prompt);
  const plain = (s) => s.replace(/\x1b\[[0-9;?]*[A-Za-z]/g, "");
  const pause = (ms) => new Promise((res) => setTimeout(res, ms));
  const send = (text) => emulator.serial_send_bytes(0, encoder.encode(text));
  const atPrompt = () => promptRe.test(plain(recent));
  const BOOTING = `부팅 중… (${vm.bootSeconds}초)`;

  let pending = [];
  let recent = "";              // 마지막 출력: 셸이 프롬프트에서 기다리는지 본다
  let tail = "";
  let booted = false;           // 게스트의 로그인 프로필이 끝났다
  let quiet = false;            // 실습 파일을 넣는 명령은 터미널에 그리지 않는다

  emulator.add_listener("serial0-output-byte", (byte) => {
    recent = (recent + String.fromCharCode(byte)).slice(-400);
    if (!quiet) {
      if (pending.length === 0) {
        requestAnimationFrame(() => {
          term.write(new Uint8Array(pending));
          pending = [];
        });
      }
      pending.push(byte);
    }
    if (!booted) {
      tail = (tail + String.fromCharCode(byte)).slice(-64);
      if (tail.includes(vm.ready)) {
        booted = true;
        install().catch((err) => setStatus("실습 파일을 넣지 못했습니다: " + (err.message || err)));
      }
    }
  });
  term.onData((data) => { if (ready) send(data); });

  async function waitPrompt(ms) {
    for (let waited = 0; waited < ms; waited += 100) {
      if (atPrompt()) return true;
      await pause(100);
    }
    return false;
  }

  // 실습 파일: 페이지 → 9p 공유 폴더(/mnt/host) → ~/<dir>.  원본은 /mnt/host 에 남는다.
  async function install() {
    setStatus("실습 파일을 넣는 중…");
    for (const name of vm.files) {
      const response = await fetch(name);
      if (!response.ok) throw new Error(name);
      await emulator.create_file("/host/" + name, new Uint8Array(await response.arrayBuffer()));
    }
    await waitPrompt(20000);
    const copies = vm.files.map((name) => "/mnt/host/" + name).join(" ");
    recent = "";
    quiet = true;
    pending = [];
    send(` mkdir -p ~/${vm.dir} && cp ${copies} ~/${vm.dir}/ && cd ~/${vm.dir} && clear\n`);
    await pause(300);
    await waitPrompt(20000);
    quiet = false;
    term.reset();
    term.write(`\x1b[2m# ${vm.dir} 실습 파일: ${vm.files.join(" ")}  (원본은 /mnt/host)\x1b[0m\r\n`);
    send("\n");
    ready = true;
    runButtons.forEach((b) => { b.disabled = false; });
    setStatus("준비됨 — 터미널에 입력하거나 ▶ 버튼을 누르세요");
  }

  runButtons.forEach((button) => {
    button.addEventListener("click", () => {
      if (!ready) return;
      send(button.dataset.cmd + "\n");
      term.focus();
    });
  });

  emulator.add_listener("download-progress", (e) => {
    if (booted) return;
    const name = (e.file_name || "").split("/").pop();
    setStatus(e.total ? `내려받는 중: ${name} ${Math.floor((e.loaded / e.total) * 100)}%` : `내려받는 중: ${name}`);
  });
  emulator.add_listener("download-error", (e) => setStatus(`파일을 내려받지 못했습니다: ${e.file_name}`));
  emulator.add_listener("emulator-started", () => { if (!ready) setStatus(BOOTING); });

  document.getElementById("reset").addEventListener("click", () => {
    ready = false;
    booted = false;
    quiet = false;
    tail = "";
    recent = "";
    pending = [];
    runButtons.forEach((b) => { b.disabled = true; });
    term.reset();
    setStatus(BOOTING);
    emulator.restart();
    term.focus();
  });

  // ---------------------------------------------------------------- 파일 올리기/받기
  document.getElementById("upload").addEventListener("change", async (ev) => {
    const files = Array.from(ev.target.files);
    ev.target.value = "";
    try {
      for (const file of files) {
        await emulator.create_file("/host/" + file.name, new Uint8Array(await file.arrayBuffer()));
      }
      setStatus("올림: " + files.map((f) => "/mnt/host/" + f.name).join(", "));
    } catch (err) {
      setStatus("파일을 올리지 못했습니다: " + (err.message || err));
    }
  });
  document.getElementById("download-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const input = document.getElementById("download-name");
    const name = input.value.trim().replace(/^\/?mnt\/host\//, "").replace(/^\/+/, "");
    if (!name) {
      setStatus("받을 파일 이름을 입력하세요 (먼저 cp 파일 /mnt/host/)");
      input.focus();
      return;
    }
    try {
      const data = await emulator.read_file("/host/" + name);
      const url = URL.createObjectURL(new Blob([data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = name.split("/").pop();
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      setStatus(`받음: /mnt/host/${name}`);
    } catch (err) {
      setStatus(`/mnt/host/${name} 파일이 없습니다 — 터미널에서 cp ${name.split("/").pop()} /mnt/host/ 후 다시 받으세요`);
    }
  });

  // ---------------------------------------------------------------- 살아 있는 소스
  // 터미널에서 파일을 고치면(nano 등) 게스트의 lab-srcwatch 가 공유 폴더에 사본을 두고,
  // 여기서 "소스" 목록을 다시 그린다.
  //   /host/.srcwatch     지금 보이는 목록의 경로   (페이지가 쓴다)
  //   /host/.src/index    "<N> <mtime>.<size>|missing <경로>"  (게스트가 쓴다)
  //   /host/.src/f<N>     N 번째 파일의 사본          (게스트가 쓴다)
  const sourceEls = Array.from(document.querySelectorAll("details.source[data-file]"));
  if (sourceEls.length) {
    const escText = (x) => x.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const pathOf = (el) => `${home}/${vm.dir}/${el.dataset.file}`;
    const keyOf = (text) => text.replace(/\n$/, "").split("\n").map((l) => l || " ").join("\n");
    const originals = new Map(sourceEls.map((el) => {
      const code = el.querySelector("pre.code code");
      const lines = Array.from(code.querySelectorAll(".ln"), (ln) => ln.textContent);
      return [el, { html: code.innerHTML, key: lines.join("\n"), count: lines.length }];
    }));
    const applied = new Map();
    let lastWatch = null;
    let lastIndex = null;

    const setCount = (el, n) => { el.querySelector(".src-lines").textContent = `${n}줄`; };
    function draw(el, text) {
      const code = el.querySelector("pre.code code");
      const badge = el.querySelector(".src-edited");
      const orig = originals.get(el);
      if (text !== null && keyOf(text) === orig.key) {
        if (badge.hidden) return;
        code.innerHTML = orig.html;
        badge.hidden = true;
        setCount(el, orig.count);
      } else {
        const lines = text === null ? ["(터미널에서 지워짐)"] : text.replace(/\n$/, "").split("\n");
        code.innerHTML = lines.map((l) => `<span class="ln">${escText(l) || " "}</span>`).join("\n");
        badge.hidden = false;
        setCount(el, text === null ? 0 : lines.length);
      }
      el.classList.remove("flash");
      void el.offsetWidth;
      el.classList.add("flash");
    }
    document.getElementById("reset").addEventListener("click", () => {
      sourceEls.forEach((el) => {
        const orig = originals.get(el);
        el.querySelector("pre.code code").innerHTML = orig.html;
        el.querySelector(".src-edited").hidden = true;
        setCount(el, orig.count);
      });
      applied.clear();
      lastWatch = null;
      lastIndex = null;
    });

    (async function watchSources() {
      for (;;) {
        await pause(1500);
        if (!ready) continue;
        const list = sourceEls.filter((el) => !el.closest("[hidden]")).map(pathOf).join("\n") + "\n";
        if (list !== lastWatch) {
          try {
            await emulator.create_file("/host/.srcwatch", encoder.encode(list));
            lastWatch = list;
          } catch (e) {
            continue;
          }
        }
        let index;
        try {
          index = decoder.decode(await emulator.read_file("/host/.src/index"));
        } catch (e) {
          continue;
        }
        if (index === lastIndex) continue;
        lastIndex = index;
        for (const line of index.split("\n")) {
          const m = line.match(/^(\d+) (\S+) (.+)$/);
          if (!m || applied.get(m[3]) === m[2]) continue;
          let text = null;
          if (m[2] !== "missing") {
            try {
              text = decoder.decode(await emulator.read_file(`/host/.src/f${m[1]}`));
            } catch (e) {
              continue;
            }
          }
          applied.set(m[3], m[2]);
          sourceEls.filter((el) => pathOf(el) === m[3]).forEach((el) => draw(el, text));
        }
      }
    })();
  }
})();
