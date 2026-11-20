// Official Studio 3D viewer: a separate browser tab, but the SAME MuJoCo
// model/data as the selected lesson's Python controller. No mocked animation.
(() => {
  "use strict";
  const panel = document.querySelector("[data-studio-scene]");
  if (!panel) return;
  const scene = panel.dataset.studioScene;
  const start = panel.querySelector("[data-studio-start]");
  const link = panel.querySelector("[data-studio-link]");
  const status = panel.querySelector("[data-studio-status]");

  function viewerUrl(port) {
    const url = new URL(window.location.href);
    if (url.hostname.endsWith(".app.github.dev")) {
      // Codespaces forwards each port to a distinct HTTPS origin.
      // e.g. <codespace>-8000.app.github.dev -> <codespace>-8080.app.github.dev
      url.hostname = url.hostname.replace(/-8000\.app\.github\.dev$/, `-${port}.app.github.dev`);
      url.port = "";
    } else {
      url.port = String(port);
    }
    url.pathname = "/";
    url.search = "";
    url.hash = "";
    return url.href;
  }

  function showReady(data) {
    if (!data.available || data.scene !== scene) return;
    link.href = viewerUrl(data.port);
    link.hidden = false;
    status.textContent =
      "3D shows this lesson's actual robot. Run, reset or change parameters here; " +
      "watch the same physics update in the Studio tab. In Codespaces, keep port 8080 PRIVATE.";
  }

  start.addEventListener("click", async () => {
    start.disabled = true;
    status.textContent = "Starting the official MuJoCo Studio viewer…";
    try {
      const response = await fetch("/api/studio/start", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({scene}),
      });
      const data = await response.json();
      if (!response.ok) throw Error(data.detail || `HTTP ${response.status}`);
      showReady(data);
      // Explicit second click avoids popup blockers and leaves the controls open.
      start.textContent = "Reconnect 3D";
    } catch (error) {
      link.hidden = true;
      status.textContent =
        `3D could not start: ${error.message}. Core 2D/MuJoCo physics still works. ` +
        'Install python -m pip install -e ".[dev,studio]" or use the WSL2/Codespaces route.';
    } finally {
      start.disabled = false;
    }
  });

  // If learner refreshes the page the bridge can still be running.
  fetch("/api/studio/status")
    .then(response => response.ok ? response.json() : null)
    .then(data => { if (data) showReady(data); })
    .catch(() => {});
})();
