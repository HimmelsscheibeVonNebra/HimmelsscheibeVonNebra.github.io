const indexURL = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";

self.onmessage = async ({ data: source }) => {
  const write = text => self.postMessage({ text });
  try {
    importScripts(indexURL + "pyodide.js");
    const pyodide = await loadPyodide({
      indexURL,
      stdout: write,
      stderr: write,
    });
    self.postMessage({ running: true });
    const namespace = pyodide.toPy({ __name__: "__main__" });
    try {
      pyodide.runPython(source, { globals: namespace });
    } finally {
      namespace.destroy();
    }
    self.postMessage({ exit: 0 });
  } catch (error) {
    self.postMessage({ error: String(error) });
  }
};
