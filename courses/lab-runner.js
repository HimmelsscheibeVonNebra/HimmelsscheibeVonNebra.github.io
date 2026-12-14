const panel = document.querySelector("[data-lab-source]");
if (panel) {
  const run = panel.querySelector("[data-run]");
  const stop = panel.querySelector("[data-stop]");
  const status = panel.querySelector("[role=status]");
  const output = panel.querySelector("pre");
  const editor = panel.querySelector("[data-editor]");
  panel.querySelector("[data-reset]")?.addEventListener("click", () => {
    editor.value = editor.defaultValue;
    editor.focus();
  });
  let active;
  let count = 0;

  const onStatus = text => { status.textContent = text; };
  const onOutput = text => {
    if (++count <= 600) output.append(text + "\n");
    if (count === 601) output.append("출력 600줄 이후는 생략합니다.\n");
  };

  run.addEventListener("click", async () => {
    const controller = new AbortController();
    const { signal } = controller;
    active = controller;
    const runner = panel.dataset.runner;
    const timeout = setTimeout(() => controller.abort(new Error("실행 시간이 초과되었습니다. 다시 실행해 주세요.")),
                               runner === "python" ? 60000 : 210000);
    output.textContent = "";
    count = 0;
    run.disabled = true;
    stop.disabled = false;
    onStatus(runner === "python" ? "브라우저 Python 환경 준비 중…" : "기존 실습실의 Linux 부팅 중…");
    try {
      let source = editor?.value;
      if (!editor) {
        const response = await fetch(panel.dataset.labSource, { signal });
        if (!response.ok) throw new Error("실습 코드를 불러오지 못했습니다.");
        source = await response.text();
      }
      const exit = runner === "python"
        ? await runPython(source, { onOutput, onStatus, signal })
        : await (await import("./guest-runner.js?v=2")).runGuest(runner, source, { onOutput, onStatus, signal });
      onStatus(exit === 0 ? "실행 완료" : `실행 종료 · 종료 상태 ${exit}`);
    } catch (error) {
      onStatus(error.message || String(error));
    } finally {
      clearTimeout(timeout);
      active = null;
      run.disabled = false;
      stop.disabled = true;
    }
  });

  stop.addEventListener("click", () => active?.abort(new Error("실행을 중지했습니다.")));
}

function runPython(source, { onOutput, onStatus, signal }) {
  signal.throwIfAborted();
  const worker = new Worker(new URL("./python-worker.js", import.meta.url));
  return new Promise((resolve, reject) => {
    signal.addEventListener("abort", () => reject(signal.reason), { once: true });
    worker.onmessage = ({ data }) => {
      if (data.text !== undefined) onOutput(data.text);
      if (data.running) onStatus("Python 코드 실행 중…");
      if (data.error) {
        onOutput(data.error);
        reject(new Error("Python 실행 중 오류가 발생했습니다."));
      }
      if (data.exit !== undefined) resolve(data.exit);
    };
    worker.onerror = () => reject(new Error("브라우저 Python을 시작하지 못했습니다."));
    worker.postMessage(source);
  }).finally(() => worker.terminate());
}
