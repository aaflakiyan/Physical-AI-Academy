/* Six-joint UR10e lessons. Studio is official MuJoCo 3D, not a fake animation.
 * Robot commands and metrics come only from the Academy's measured Python API.
 */
(() => {
  "use strict";
  const lesson = location.pathname === "/lab02" ? "02"
    : location.pathname === "/lab03" ? "03" : "01";
  const $ = id => document.getElementById(id);
  const scene = "ur10e" + lesson;
  const endpoint = "/api/ur10e/" + lesson;
  const wait = milliseconds => new Promise(resolve => setTimeout(resolve, milliseconds));
  const lessons = {
    "01": {
      title: "Lab 01 · Your first Physical AI robot",
      subtitle: "Make a six-joint UR10e track an inspection point. Real MuJoCo physics; no hardware.",
      question: "How can a robot follow a moving goal?",
      intro: "A robot must measure where its tool really is, compare it with the goal and correct its motion. Watch this happen in one MuJoCo experiment.",
      goal: "Understand the goal → measured state → error → controller → physics → feedback loop. Send a Follow command and compare two measured trajectories.",
      prediction: "The orange goal moves even if the robot does not. What should happen when you set the feedback gain to zero?",
      theory: "Subtract current tool-centre point (TCP) from goal to get a 3D error in metres. MuJoCo calculates a 3×6 Jacobian: how six joint rates affect TCP velocity. Damped least squares turns that error into bounded joint commands; MuJoCo integrates the resulting motion.",
      equation: "e = p_goal − p_TCP   ·   q̇ = Jᵀ(JJᵀ + λ²I)⁻¹ k e",
      note: "World-frame positions: metres (m). Joint positions: radians (rad). Joint velocity limit: 0.38 rad/s. The loop commands 3D tool position, not wrist orientation or force.",
      criterion: "For a fixed goal, success means measured TCP error below 3.5 cm. For a moving goal, compare orange and teal paths and the error over the same simulated duration; lag is expected.",
      failure: "Set gain = 0. The target continues moving, but the robot receives no feedback correction. A fast or unreachable goal can also cause lag or failure to converge.",
      quiz: "What does the 3×6 Jacobian map in this exercise?",
      choices: ["Six joint velocities to three TCP linear velocities", "RGB pixels to object labels", "Forces to motor temperature"],
      answer: 0,
      answerWhy: "The translational Jacobian relates the UR10e's six joint rates to the TCP's 3D linear velocity.",
    },
    "02": {
      title: "Lab 02 · Can a robot trust what it sees?",
      subtitle: "Same UR10e, real MuJoCo scene, and separate true versus noisy target markers. Learn what happens when measurements fail.",
      question: "What if the robot believes the wrong position?",
      intro: "Watch the orange ground-truth object, green simulated observation and actual UR10e tool in MuJoCo. Change noise and lost measurements, then compare measured tracking errors.",
      goal: "Distinguish simulator truth from a noisy or missing sensor estimate. Measure observation RMSE, true TCP error and the effect of missed observations.",
      prediction: "Increase noise from 0 to 2 cm. Does the tracking error become less stable? At 100% observation loss, should the arm hold position?",
      theory: "The observed XYZ is the true MuJoCo target plus seeded Gaussian noise in metres. An observation may be dropped; then no new IK correction is computed and the previous persistent joint-position reference is held. We evaluate the actual TCP against MuJoCo truth, not the noisy estimate.",
      equation: "p_observed = p_target + ε,   ε ∼ N(0, σ² I)",
      note: "The MuJoCo RGB camera displays the robot and coloured markers, but no camera image is processed by the controller. Observation noise is synthetic world-frame XYZ data.",
      criterion: "Compare clean, 1 cm and 3 cm observation noise plus complete dropout at the same simulated duration. Record received/missed counts, observation RMSE and mean true TCP error. Do not assume every noisy run must be worse.",
      failure: "Negative control: set 100% observation loss. No new target estimate reaches the controller; it retains its prior position-servo reference. The visible green marker is not a perception model.",
      quiz: "What is the ground-truth position in this experiment?",
      choices: ["The noisy sampled target", "The target stored in MuJoCo's world state", "The current motor command"],
      answer: 1,
      answerWhy: "The MuJoCo target site provides truth for evaluation; the controller receives a separately corrupted measurement.",
    },
    "03": {
      title: "Lab 03 · UR10e collision-aware motion",
      subtitle: "Plan motion for the same robot with a real MuJoCo obstacle.",
      question: "Can the UR10e avoid an obstacle?",
      intro: "Compute local inverse kinematics, sample joint-space motion, and reject planned configurations that contact the obstacle.",
      goal: "Compare a direct joint interpolation with a bounded waypoint search. Distinguish planning-time contact checks from actual dynamic contact events.",
      prediction: "Will the direct joint-space path always be safe simply because the target is reachable? Check the planned path before pressing Play.",
      theory: "MuJoCo forward kinematics evaluates discrete joint configurations. The planner tests contact against the obstacle at sampled points. If direct interpolation collides, it tries a few alternative intermediate joint configurations. It refuses to execute if none pass.",
      equation: "valid(q(t)) ⇔ no MuJoCo obstacle contact in sampled q(t)",
      note: "This is a small teaching planner, not A*, RRT*, trajectory optimisation or certified continuous collision detection. Self-collision, velocity bounds and real safety need additional checks.",
      criterion: "Create a plan first. Record whether direct interpolation was clear, waypoints used, actual obstacle contact steps, final TCP error and any safety stop.",
      failure: "Negative control: attempt to run before planning. The API must reject it. The planner must reject paths it cannot verify instead of inventing a successful route.",
      quiz: "What is an important limitation of checking only discrete joint configurations?",
      choices: ["It proves continuous-time safety", "A collision can occur between sampled configurations", "It removes the need for real robot limits"],
      answer: 1,
      answerWhy: "Discrete sampling can miss collisions between configurations. This is a controlled demonstration, not certified protection.",
    },
  };
  const codeSnippets = {
    "01": `# UR10eLab._dls(): convert TCP error to joint rates
jac = self._jacobian(data)
damping = 0.08
velocity = jac.T @ np.linalg.solve(
    jac @ jac.T + damping**2 * np.eye(3),
    float(self.gain if gain is None else gain) * error,
)
return np.clip(velocity, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S)`,
    "02": `observed = self.target.copy()
if self.lesson == "02" and self.noise_m:
    observed += self.rng.normal(0, self.noise_m, 3)
self._command(self._dls(observed - self._tcp()), 10 * dt)`,
    "03": `return all(
    not self._collision_at(a + float(t) * (b - a), probe)
    for t in np.linspace(0, 1, samples)
)`,
  };
  const cfg = lessons[lesson];
  const isFeedbackLab = lesson === "01";
  const isPerceptionLab = lesson === "02";
  const isTrackingLab = isFeedbackLab || isPerceptionLab;
  const isCameraLab = isTrackingLab || lesson === "03";
  let playing = false, busy = false, state = null;
  let pendingConfiguration = null;
  $("nav-" + lesson)?.classList.add("active");
  $("lab-title").textContent = cfg.title;
  $("lab-subtitle").textContent = cfg.subtitle;
  $("lesson-question").textContent = cfg.question;
  $("lesson-intro").textContent = cfg.intro;
  $("feedback-visual").hidden = !isFeedbackLab;
  $("math-fundamentals").hidden = !isFeedbackLab;
  $("code-study").hidden = !isFeedbackLab;
  $("code-study-other").hidden = isFeedbackLab;
  $("code-other").textContent = codeSnippets[lesson];
  $("guided-lab").hidden = !isFeedbackLab;
  $("lab02-guided").hidden = !isPerceptionLab;
  $("lab02-perception-panel").hidden = !isPerceptionLab;
  $("lab02-explanation").hidden = !isPerceptionLab;
  $("lesson-fast-track").hidden = !isFeedbackLab;
  $("lesson-takeaways").hidden = !isFeedbackLab;
  $("camera-view-tools").hidden = !isCameraLab;
  $("controller-walkthrough").hidden = !isFeedbackLab;
  $("lab01-story").hidden = !isFeedbackLab;
  $("lab01-steps").hidden = !isFeedbackLab;
  $("metric-contacts-panel").hidden = lesson !== "03";
  // Show real source excerpts in a short highlighted form, never a
  // fabricated runnable script or a wall of unrelated controller code.
  function renderSourceHighlights(source) {
    const code = $("real-code");
    code.replaceChildren();
    source.split("\n").forEach(line => {
      const span = document.createElement("span");
      span.className = /jac =|jac\.T|np\.linalg\.solve|return np\.clip|_command\(|observed \+=/.test(line)
        ? "code-focus-line" : "code-normal-line";
      span.textContent = line;
      code.appendChild(span);
    });
  }
  renderSourceHighlights(codeSnippets[lesson]);
  $("learning-goal").textContent = cfg.goal;
  $("prediction").textContent = cfg.prediction;
  $("theory").textContent = cfg.theory;
  $("equation").textContent = cfg.equation;
  $("theory-note").textContent = cfg.note;
  $("success-criterion").textContent = cfg.criterion;
  $("failure-case").textContent = cfg.failure;
  $("quiz-question").textContent = cfg.quiz;
  $("vision-controls").hidden = lesson !== "02";
  $("plan").hidden = lesson !== "03";
  $("follow-command").hidden = !isTrackingLab;
  if (isPerceptionLab) {
    $("scene-legend").textContent =
      "Orange box: true MuJoCo object · Green sphere: synthetic observation · UR10e: simulated robot";
    $("follow-description").textContent =
      "The orange target moves in MuJoCo. The green marker shows a separately sampled noisy XYZ observation that guides the robot; missing samples provide no new goal.";
    $("jog-description").textContent =
      "Move the orange ground-truth object in world-frame XYZ; adjust noise or observation loss separately to change what the robot receives.";
    $("follow-start").textContent = "Follow with uncertain observations";
    $("follow-hold").textContent = "Hold true target";
    $("real-camera-label").textContent = "Actual MuJoCo RGB · truth (orange) / synthetic observation (green)";
    $("viewer-message").textContent = "Loading real Lab 02 MuJoCo camera and observation markers…";
    $("error-plot-caption").textContent =
      "This chart scores the actual UR10e TCP against MuJoCo ground truth, not against the noisy observation.";
  }
  if (lesson === "03") {
    $("scene-legend").textContent = "Orange sphere: target site · Red box: collision obstacle · UR10e: simulated robot";
    $("jog-description").textContent = "Move the target site in world-frame XYZ. Changing the target invalidates the current plan; create a new path before pressing Play.";
    $("real-camera-label").textContent = "Actual MuJoCo RGB · target and obstacle";
  }
  $("quiz-choices").replaceChildren(...cfg.choices.map((choice, index) => {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "check";
    input.value = index;
    label.append(input, document.createTextNode(choice));
    return label;
  }));
  $("quiz-check").addEventListener("click", () => {
    const checked = document.querySelector('input[name="check"]:checked');
    $("quiz-feedback").textContent = checked
      ? (Number(checked.value) === cfg.answer ? "Correct. " : "Not quite. ") + cfg.answerWhy
      : "Select an answer first.";
  });

  function fmt(value, decimals = 3) {
    return Number(value).toFixed(decimals);
  }
  function message(text) { $("action-message").textContent = text; }
  function status(text, stateName = "") {
    const badge = $("engine-badge");
    badge.textContent = text;
    badge.className = "engine-badge " + stateName;
  }
  async function request(url, options = {}) {
    const response = await fetch(url, {
      ...options,
      headers: { "Content-Type": "application/json", ...options.headers },
    });
    let result;
    try { result = await response.json(); }
    catch { throw Error(`HTTP ${response.status} returned no JSON`); }
    if (!response.ok) {
      const detail = result.detail;
      throw Error(typeof detail === "string" ? detail : JSON.stringify(detail || result));
    }
    return result;
  }
  // Schematic 3-D projection of real MuJoCo body poses. No animation or fake kinematics.
  // The official Studio viewer is optional; this works in a normal 2-D Canvas browser.
  const actualFrame = $("mujoco-frame");
  let actualCameraReady = false, cameraUnavailable = false;
  let cameraBusy = false, cameraDirty = false, lastCameraTime = -1;
  let lastCameraTarget = "";
  let cameraAzimuth = 135, cameraElevation = -30, cameraDistance = 2.4;
  let previousImageUrl = null;
    const stateCanvas = $("state-view");
  const stateCtx = stateCanvas && stateCanvas.getContext("2d");
  // No 8080 connection is needed: WebGL renders MuJoCo API state on 8000.
  const webglCanvas = $("webgl-view");
  const webglViewer = window.AcademyWebGLViewer?.create(webglCanvas) || null;
  if (webglViewer) {
    webglCanvas.hidden = false;
    stateCanvas.hidden = true;
    $("viewer-message").textContent = "Loading actual MuJoCo camera… the drawing is a schematic preview only.";
  } else {
    webglCanvas.hidden = true;
    stateCanvas.hidden = false;
    $("viewer-message").textContent = "Loading actual MuJoCo camera… Canvas preview is not MuJoCo rendering.";
  }
  let orbitAzimuth = -0.85, orbitElevation = 0.48, orbitZoom = 1.15;
  let lastPointer = null;
  // Only samples returned by MuJoCo API, not interpolated/fabricated paths.
  let measuredTargetTrail = [], measuredTcpTrail = [];
  let lastTrailTime = -1, trailActive = false;
  function captureMeasuredTrail(data) {
    if (data.time_s < lastTrailTime) {
      measuredTargetTrail = []; measuredTcpTrail = []; trailActive = false;
    }
    if (data.tracking_enabled) trailActive = true;
    if (trailActive && data.time_s !== lastTrailTime) {
      measuredTargetTrail.push(data.target_xyz_m.slice());
      measuredTcpTrail.push(data.tcp_xyz_m.slice());
      if (measuredTargetTrail.length > 180) measuredTargetTrail.shift();
      if (measuredTcpTrail.length > 180) measuredTcpTrail.shift();
    }
    lastTrailTime = data.time_s;
  }

  function drawStateView(data) {
    if (!stateCtx || !data || !Array.isArray(data.links_xyz_m)) return;
    const w = stateCanvas.clientWidth || 800, h = stateCanvas.clientHeight || 450;
    if (w < 2 || h < 2) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    if (stateCanvas.width !== Math.round(w * ratio) || stateCanvas.height !== Math.round(h * ratio)) {
      stateCanvas.width = Math.round(w * ratio);
      stateCanvas.height = Math.round(h * ratio);
    }
    const ctx = stateCtx;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const gradient = ctx.createLinearGradient(0, 0, 0, h);
    gradient.addColorStop(0, "#e6f4f7"); gradient.addColorStop(1, "#c8e0e8");
    ctx.fillStyle = gradient; ctx.fillRect(0, 0, w, h);
    const pts = data.links_xyz_m;
    const tcp = data.tcp_xyz_m, target = data.target_xyz_m;
    if (!Array.isArray(tcp) || !Array.isArray(target) || pts.length < 7) return;
    const focus = [tcp[0] * 0.35, tcp[1] * 0.35, Math.max(0.28, tcp[2] * 0.55)];
    const ca = Math.cos(orbitAzimuth), sa = Math.sin(orbitAzimuth);
    const ce = Math.cos(orbitElevation), se = Math.sin(orbitElevation);
    const scale = Math.max(135, Math.min(w, h) * 0.50) * orbitZoom;
    function project(p) {
      const x = p[0] - focus[0], y = p[1] - focus[1], z = p[2] - focus[2];
      const horizontal = -sa * x + ca * y;
      const vertical = -se * ca * x - se * sa * y + ce * z;
      return [w * .51 + horizontal * scale, h * .55 - vertical * scale];
    }
    function line(a, b, color, width = 2, dashed = false) {
      const p = project(a), q = project(b);
      ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]);
      ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = "round";
      ctx.setLineDash(dashed ? [6, 7] : []); ctx.stroke(); ctx.setLineDash([]);
    }
    function dot(p, radius, fill, border = null) {
      const v = project(p); ctx.beginPath(); ctx.arc(v[0], v[1], radius, 0, Math.PI * 2);
      ctx.fillStyle = fill; ctx.fill();
      if (border) { ctx.strokeStyle = border; ctx.lineWidth = 2; ctx.stroke(); }
    }
    function text(label, p, fill, dx = 0, dy = 0) {
      const v = project(p); ctx.font = "700 12px system-ui"; ctx.fillStyle = fill;
      ctx.fillText(label, Math.min(w - 96, Math.max(10, v[0] + dx)),
        Math.min(h - 18, Math.max(19, v[1] + dy)));
    }
    for (let n = -5; n <= 5; n++) {
      line([n * .25, -1.25, 0], [n * .25, 1.25, 0], "#9fc4cb", .8);
      line([-1.25, n * .25, 0], [1.25, n * .25, 0], "#9fc4cb", .8);
    }
    line([0, 0, 0], [.3, 0, 0], "#b46860", 2);
    line([0, 0, 0], [0, .3, 0], "#438e85", 2);
    line([0, 0, 0], [0, 0, .3], "#567fbe", 2);
    text("X", [.32, 0, 0], "#9a3936");
    text("Y", [0, .32, 0], "#1a665c");
    text("Z", [0, 0, .32], "#385c92");
    function drawMeasuredTrace(samples, color) {
      if (samples.length < 2) return;
      ctx.beginPath();
      samples.forEach((point, i) => {
        const p = project(point);
        if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
      });
      ctx.strokeStyle = color; ctx.lineWidth = 2.6; ctx.lineJoin = "round"; ctx.stroke();
    }
    drawMeasuredTrace(measuredTargetTrail, "#e27e39");
    drawMeasuredTrace(measuredTcpTrail, "#159681");
    for (let i = 1; i < pts.length; i++) {
      // A thick schematic link joins consecutive MuJoCo frame origins.
      line(pts[i - 1], pts[i], "#284f62", 19 - Math.min(i, 6) * 1.2);
      line(pts[i - 1], pts[i], "#82b5c0", 12 - Math.min(i, 6) * .8);
    }
    pts.slice(1, -1).forEach(p => dot(p, 7, "#34768b", "#d8f1f3"));
    line([target[0], target[1], 0], target, "#ce875e", 1.5, true);
    line(tcp, target, "#cd764d", 2, true);
    dot(target, 8, "#f18c4c", "#ffffff");
    dot(tcp, 7, "#149c81", "#ffffff");
    text("TARGET", target, "#904725", 11, -13);
    text("TCP", tcp, "#116a58", 11, 17);
    ctx.font = "12px system-ui"; ctx.fillStyle = "#3b6e7a";
    ctx.fillText("MEASURED MUJOCO STATE · METRES", 15, 23);
    if (trailActive) ctx.fillText("Orange = target path   Teal = actual TCP path", 15, 43);
    ctx.fillText("Drag to orbit · Scroll to zoom", 15, h - 24);
  }
  if (stateCanvas && stateCtx) {
    stateCanvas.addEventListener("pointerdown", e => {
      lastPointer = {x: e.clientX, y: e.clientY};
      stateCanvas.setPointerCapture(e.pointerId);
    });
    stateCanvas.addEventListener("pointermove", e => {
      if (!lastPointer) return;
      orbitAzimuth += (e.clientX - lastPointer.x) * .009;
      orbitElevation = Math.max(-.1, Math.min(1.53, orbitElevation + (e.clientY - lastPointer.y) * .008));
      lastPointer = {x: e.clientX, y: e.clientY};
      drawStateView(state);
    });
    stateCanvas.addEventListener("pointerup", () => { lastPointer = null; });
    stateCanvas.addEventListener("pointercancel", () => { lastPointer = null; });
    stateCanvas.addEventListener("wheel", e => {
      e.preventDefault(); orbitZoom = Math.max(.5, Math.min(2.1, orbitZoom * Math.exp(-e.deltaY * .001)));
      drawStateView(state);
    }, {passive: false});
    window.addEventListener("resize", () => drawStateView(state));
  }
  // Plot ONLY observed MuJoCo API snapshots; never invent interpolated physics.
  const errorPlot = $("error-plot"), errorContext = errorPlot.getContext("2d");
  let errorTrace = [], previousPlotTime = -1, previousTargetKey = "", previousTracking = false;
  function drawErrorPlot() {
    if (!errorContext) return;
    const w = errorPlot.clientWidth || 640, h = errorPlot.clientHeight || 155;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    errorPlot.width = Math.round(w * ratio);
    errorPlot.height = Math.round(h * ratio);
    const ctx = errorContext;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const left = 44, right = w - 12, top = 12, bottom = h - 29;
    const maxError = Math.max(0.05, ...errorTrace.map(p => p.error_m * 1.12));
    const minTime = errorTrace[0]?.time_s || 0;
    const maxTime = errorTrace[errorTrace.length - 1]?.time_s || (minTime + 1);
    const x = t => left + (t - minTime) / Math.max(0.001, maxTime - minTime) * (right - left);
    const y = error_m => bottom - error_m / maxError * (bottom - top);
    ctx.font = "11px system-ui";
    ctx.fillStyle = "#637e8b";
    ctx.strokeStyle = "#d9e7eb";
    ctx.lineWidth = 1;
    for (const frac of [0, 0.5, 1]) {
      const yPx = bottom - frac * (bottom - top);
      ctx.beginPath(); ctx.moveTo(left, yPx); ctx.lineTo(right, yPx); ctx.stroke();
      ctx.fillText((maxError * 100 * frac).toFixed(0), 6, yPx + 4);
    }
    ctx.fillText("cm", 6, 12);
    ctx.fillText(minTime.toFixed(1) + " s", left, h - 8);
    ctx.fillText(maxTime.toFixed(1) + " s", Math.max(left, right - 44), h - 8);
    const thresholdY = y(0.035);
    ctx.setLineDash([5, 5]); ctx.strokeStyle = "#c47b4c";
    ctx.beginPath(); ctx.moveTo(left, thresholdY); ctx.lineTo(right, thresholdY); ctx.stroke(); ctx.setLineDash([]);
    if (errorTrace.length) {
      ctx.strokeStyle = "#1c7d90"; ctx.lineWidth = 2.5;
      ctx.beginPath();
      errorTrace.forEach((p, i) => {
        const px = errorTrace.length === 1 ? left : x(p.time_s);
        if (i === 0) ctx.moveTo(px, y(p.error_m)); else ctx.lineTo(px, y(p.error_m));
      });
      ctx.stroke();
      const last = errorTrace[errorTrace.length - 1];
      ctx.beginPath(); ctx.arc(errorTrace.length === 1 ? left : x(last.time_s), y(last.error_m), 4, 0, Math.PI * 2);
      ctx.fillStyle = "#13788c"; ctx.fill();
    }
  }
  function recordMeasuredError(data) {
    const key = data.target_xyz_m.join(",");
    const following = Boolean(data.tracking_enabled);
    if (data.time_s < previousPlotTime || following !== previousTracking ||
        (!following && key !== previousTargetKey)) errorTrace = [];
    previousTracking = following;
    previousPlotTime = data.time_s;
    previousTargetKey = key;
    if (Number.isFinite(data.error_m) && Number.isFinite(data.time_s)) {
      const last = errorTrace[errorTrace.length - 1];
      if (!last || last.time_s !== data.time_s || last.error_m !== data.error_m) {
        errorTrace.push({time_s: data.time_s, error_m: data.error_m});
        if (errorTrace.length > 180) errorTrace.shift();
      }
    }
    drawErrorPlot();
    const sampleCount = errorTrace.length;
    const meanErrorCm = sampleCount ? 100 * errorTrace.reduce((sum,p) => sum+p.error_m,0)/sampleCount : 0;
    const peakErrorCm = sampleCount ? 100 * Math.max(...errorTrace.map(p => p.error_m)) : 0;
    $("error-plot-caption").textContent =
      sampleCount + " measured API samples · mean " + meanErrorCm.toFixed(1) +
      " cm · peak " + peakErrorCm.toFixed(1) + " cm · current " +
      (100 * data.error_m).toFixed(1) +
      " cm. Orange dashed line = 3.5 cm positional tolerance.";
  }
  window.addEventListener("resize", drawErrorPlot);
  function render(data) {
    state = data;
    captureMeasuredTrail(data);
    const targetKey = Array.isArray(data.target_xyz_m)
      ? data.target_xyz_m.map(Number).join(",") : "";
    if (isCameraLab && (data.time_s !== lastCameraTime ||
                          targetKey !== lastCameraTarget || cameraDirty)) {
      lastCameraTime = data.time_s;
      lastCameraTarget = targetKey;
      requestMuJoCoFrame();
    }
    if (webglViewer && !webglCanvas.hidden) {
      webglViewer.render(data, measuredTargetTrail, measuredTcpTrail);
    } else {
      drawStateView(data);
    }
    recordMeasuredError(data);
    $("metric-error").textContent = (100 * data.error_m).toFixed(1) + " cm";
    if (isFeedbackLab) updateGuidedMeasurement(data);
    if (isPerceptionLab) updateLab02Perception(data);
    if (isFeedbackLab) {
      const fmtPoint = point => point.map(value => Number(value).toFixed(2)).join(", ") + " m";
      $("loop-target").textContent = fmtPoint(data.target_xyz_m);
      $("loop-tcp").textContent = fmtPoint(data.tcp_xyz_m);
      $("loop-error").textContent = (100 * data.error_m).toFixed(1) + " cm";
      $("loop-gain").textContent = "Gain " + Number(data.gain).toFixed(1);
      $("loop-result").textContent = data.tracking_enabled
        ? "FOLLOW command: compare orange target path and teal measured TCP path."
        : data.success
          ? "Target reached: instantaneous TCP error is below 3.5 cm."
          : Number(data.gain) === 0
            ? "Gain = 0: no feedback correction; the servos may still settle."
            : "Compare measured error before and after the next 100 physics steps.";
    }
    $("metric-success").textContent = data.tracking_enabled
      ? "Follow command active"
      : data.success ? "Target reached" : "Moving / pending";
    if (isTrackingLab) {
      $("follow-start").disabled = Boolean(data.tracking_enabled);
      $("follow-hold").disabled = !data.tracking_enabled;
      $("follow-status").textContent = data.tracking_enabled
        ? (isPerceptionLab
            ? "FOLLOW: orange truth moves; green observations may be wrong or absent. Measure actual TCP error."
            : "Follow requested. Compare the orange object with the measured TCP and error to check whether the robot actually follows.")
        : "HOLD command: the true target is stationary. Press Play to finish reaching it, or Follow to resume tracking.";
    }
    $("metric-time").textContent = data.time_s.toFixed(2) + " s";
    $("metric-contacts").textContent = String(data.obstacle_contact_steps);
    $("joint-values").textContent = data.q_rad.map(x => fmt(x, 2)).join(", ");
    $("tcp-values").textContent = data.tcp_xyz_m.map(x => fmt(x)).join(", ");
    $("target-values").textContent = data.target_xyz_m.map(x => fmt(x)).join(", ");
    $("visual-mode").textContent = isCameraLab
      ? actualCameraReady
        ? (data.mesh_assets_verified ? "MuJoCo camera · UR10e meshes" : "MuJoCo camera · collision geoms")
         : cameraUnavailable ? "Schematic fallback — not MuJoCo camera" : "Waiting for real MuJoCo camera…"
      : (data.mesh_assets_verified ? "Verified UR10e mesh assets" : "UR10e collision geometry");
    if (data.stopped_on_contact) message("Contact stop: the UR10e has stopped because the simulated obstacle registered contact.");
    else if (lesson === "03" && data.plan.planned) {
      message(`Plan ready: ${data.plan.waypoint_count} waypoint(s). Direct collision-free: ${data.plan.direct_collision_free}.`);
    }
    status("MuJoCo ready · UR10e 6 DOF", "ready");
  }
  async function perform(fn) {
    if (busy) return;
    busy = true;
    try { render(await fn()); }
    catch (error) { message(error.message); if (!state) status("MuJoCo unavailable", "failed"); }
    finally { busy = false; }
  }
  async function initialise() {
    try {
      const health = await request("/api/ur10e/health");
      if (health.status !== "ok") throw Error("UR10e physics was not initialised");
      render(await request(endpoint + "/state"));
    } catch (error) {
      status("Engine unavailable", "failed");
      message(error.message + " — run the Academy diagnostics or use Docker / WSL2.");
    }
  }
  // Actual MuJoCo images come from the same running MjModel/MjData as
  // the controller. Any WebGL drawing below is labelled as a fallback.
  async function requestMuJoCoFrame() {
    if (!isCameraLab || cameraUnavailable) return;
    if (cameraBusy) { cameraDirty = true; return; }
    cameraBusy = true;
    cameraDirty = false;
    try {
      const query = new URLSearchParams({
        azimuth: cameraAzimuth.toFixed(2),
        elevation: cameraElevation.toFixed(2),
        distance: cameraDistance.toFixed(2),
      });
      const response = await fetch(endpoint + "/frame.jpg?" + query, {cache:"no-store"});
      if (!response.ok) {
        let description = "HTTP " + response.status;
        try {
          const payload = await response.json();
          description = payload.detail || description;
        } catch (_) {}
        throw Error(description);
      }
      const blob = await response.blob();
      if (blob.type !== "image/jpeg") throw Error("Backend returned no MuJoCo JPEG frame");
      const nextUrl = URL.createObjectURL(blob);
      try {
        await new Promise((resolve,reject) => {
          actualFrame.onload = resolve;
          actualFrame.onerror = () => reject(Error("Browser cannot decode MuJoCo JPEG"));
          actualFrame.src = nextUrl;
        });
      } catch(error) {
        URL.revokeObjectURL(nextUrl);
        throw error;
      }
      if (previousImageUrl) URL.revokeObjectURL(previousImageUrl);
      previousImageUrl = nextUrl;
      actualFrame.hidden = false;
      stateCanvas.hidden = true;
      webglCanvas.hidden = true;
      actualCameraReady = true;
      $("real-camera-label").hidden = false;
      $("retry-camera").hidden = true;
      $("viewer-message").textContent =
        "Actual MuJoCo RGB camera · stable CPU renderer · drag to orbit, scroll to zoom.";
      if (state) $("visual-mode").textContent = state.mesh_assets_verified
        ? "Actual MuJoCo · UR10e visual meshes"
        : "Actual MuJoCo · UR10e collision geometry";
    } catch (error) {
      cameraUnavailable = true;
      actualCameraReady = false;
      actualFrame.hidden = true;
      $("real-camera-label").hidden = true;
      $("retry-camera").hidden = false;
      webglCanvas.hidden = !webglViewer;
      stateCanvas.hidden = !!webglViewer;
      if (state) {
        if (webglViewer) webglViewer.render(state,measuredTargetTrail,measuredTcpTrail);
        else drawStateView(state);
      }
      $("visual-mode").textContent = "Schematic fallback — not MuJoCo camera";
      $("viewer-message").textContent =
        "Real MuJoCo RGB camera unavailable: " + error.message +
        ". Showing a labelled schematic only. Check Docker OSMesa setup.";
    } finally {
      cameraBusy = false;
      if (cameraDirty && !cameraUnavailable) requestMuJoCoFrame();
    }
  }
  $("retry-camera").addEventListener("click", () => {
    cameraUnavailable = false;cameraDirty = true;requestMuJoCoFrame();
  });
  for (const control of document.querySelectorAll("[data-camera-view]")) {
    control.addEventListener("click", () => {
      if (!isCameraLab) return;
      const view=control.dataset.cameraView;
      if (view==="front") { cameraAzimuth=135;cameraElevation=-25; }
      if (view==="side") { cameraAzimuth=45;cameraElevation=-28; }
      if (view==="top") { cameraAzimuth=135;cameraElevation=-80; }
      cameraUnavailable=false;cameraDirty=true;requestMuJoCoFrame();
    });
  }
  let cameraPointer=null;
  actualFrame.addEventListener("pointerdown", event=>{
    cameraPointer=[event.clientX,event.clientY];
    actualFrame.setPointerCapture(event.pointerId);
  });
  actualFrame.addEventListener("pointermove", event=>{
    if (!cameraPointer) return;
    cameraAzimuth=Math.max(-360,Math.min(360,cameraAzimuth+0.45*(event.clientX-cameraPointer[0])));
    cameraElevation=Math.max(-85,Math.min(-5,cameraElevation+0.35*(event.clientY-cameraPointer[1])));
    cameraPointer=[event.clientX,event.clientY];
    cameraDirty=true;requestMuJoCoFrame();
  });
  actualFrame.addEventListener("pointerup",()=>{cameraPointer=null;});
  actualFrame.addEventListener("pointercancel",()=>{cameraPointer=null;});
  actualFrame.addEventListener("wheel",event=>{
    event.preventDefault();
    cameraDistance=Math.max(1.0,Math.min(4.0,cameraDistance*Math.exp(event.deltaY*0.001)));
    cameraDirty=true;requestMuJoCoFrame();
  },{passive:false});

  // This is the complete controller file loaded from the current Academy
  // source, not a clipped or manually copied example.
  // The guided lesson never generates fake robot results. All notebook
  // measurements are copied directly from the existing MuJoCo state API.
  const guideStages = {
    observe: {
      title: "See a closed-loop robot in action",
      description: "Press Follow moving target. The orange object is a commanded MuJoCo prop; the robot tool position comes from actual MuJoCo kinematics.",
      task: "Jog X or Z by 1 cm next to the scene. Does the measured TCP position change after physics steps?"
    },
    predict: {
      title: "Predict the failure before you test",
      description: "The controller uses a 3D target minus measured TCP position. What should happen if gain is reduced to zero?",
      task: "Change gain from 2.5 to 0, press Reset, then run the same moving-target experiment. Predict the TCP error first."
    },
    explain: {
      title: "Find the reason in the controller",
      description: "The 3×6 Jacobian maps six joint rates to 3D TCP velocity. Damped least squares converts the error into bounded joint rates.",
      task: "Locate _jacobian(), _dls() and _command() in the linked Python source. Explain why damping and velocity limits are needed."
    },
    measure: {
      title: "Prove it with two measured runs",
      description: "Treat gain 2.5 as feedback and gain 0 as a negative control. Results must use equal simulated duration and the same goal settings.",
      task: "Record a result for each gain using the notebook below. Check time, target settings and measured error before comparing."
    },
  };
  const recordedMeasurements = [];
  function showGuide(id) {
    const stage = guideStages[id];
    if (!stage) return;
    document.querySelectorAll("[data-guided-step]").forEach(button => {
      const selected = button.dataset.guidedStep === id;
      button.classList.toggle("current", selected);
      button.setAttribute("aria-pressed", String(selected));
    });
    $("guided-step-title").textContent = stage.title;
    $("guided-step-description").textContent = stage.description;
    $("guided-step-task").textContent = stage.task;
    // Keep first steps short: expose the real measurement notebook only
    // when learners reach the comparison experiment.
    $("experiment-notebook").hidden = id !== "measure";
  }
  document.querySelectorAll("[data-guided-step]").forEach(button => {
    button.addEventListener("click", () => showGuide(button.dataset.guidedStep));
  });
  function updateGuidedMeasurement(data) {
    const seconds = Number(data.time_s);
    const errorCm = 100 * Number(data.error_m);
    $("guided-live-value").textContent = seconds > 0
      ? errorCm.toFixed(1) + " cm TCP error · gain " +
        Number(data.gain).toFixed(1) + " · " + seconds.toFixed(2) + " s simulated"
      : "0.00 s · run the real MuJoCo physics to collect a result";
  }
  function showNotebook() {
    const body = $("notebook-rows");
    body.replaceChildren();
    if (!recordedMeasurements.length) {
      const row=document.createElement("tr"), cell=document.createElement("td");
      cell.colSpan=3; cell.textContent="No measurements recorded yet.";
      row.appendChild(cell); body.appendChild(row);
    }
    recordedMeasurements.forEach(sample => {
      const row=document.createElement("tr");
      [sample.gain.toFixed(1),sample.time.toFixed(2)+" s",
       (sample.error*100).toFixed(1)+" cm"].forEach(value => {
        const cell=document.createElement("td");
        cell.textContent=value; row.appendChild(cell);
      });
      body.appendChild(row);
    });
    const zero=[...recordedMeasurements].reverse().find(m => m.gain === 0);
    const feedback=[...recordedMeasurements].reverse().find(m => m.gain > 0);
    if(!zero || !feedback) {
      $("notebook-summary").textContent =
        "Record a result at gain 2.5 and another at gain 0 to compare measured control performance.";
      return;
    }
    const timeGap=Math.abs(zero.time-feedback.time);
    if (timeGap>0.1 || zero.goal!==feedback.goal || zero.moving!==feedback.moving) {
      $("notebook-summary").textContent =
        "These runs are not directly comparable. Use the same target offsets, moving/held mode and simulated time (within 0.1 s). Current time difference: " +
        timeGap.toFixed(2)+" s.";
      return;
    }
    $("notebook-summary").textContent =
      "At comparable simulated times: gain " + feedback.gain.toFixed(1) +
      " error " + (feedback.error*100).toFixed(1) +
      " cm; gain 0 error " + (zero.error*100).toFixed(1) +
      " cm. Difference (zero minus feedback): " +
      ((zero.error-feedback.error)*100).toFixed(1) +
      " cm. These are measured single-run outcomes, not statistical evidence.";
  }
  $("record-sample").addEventListener("click", () => {
    if (!isFeedbackLab) return;
    if (!state || Number(state.time_s) <= 0) {
      $("notebook-summary").textContent =
        "Run the actual MuJoCo simulation before recording a result.";
      return;
    }
    recordedMeasurements.push({
      gain:Number(state.gain), time:Number(state.time_s),
      error:Number(state.error_m),
      goal:(state.target_offset_xyz_m || []).join(","),
      moving:Boolean(state.tracking_enabled)
    });
    if (recordedMeasurements.length > 8) recordedMeasurements.shift();
    showNotebook();
  });
  $("clear-samples").addEventListener("click", () => {
    recordedMeasurements.length=0;
    showNotebook();
  });
  if(isFeedbackLab) showGuide("observe");

  // Lab 02: orange is MuJoCo truth; green is a visualisation of synthetic
  // Cartesian measurement. No RGB detector is run or claimed in this lab.
  const lab02Stages = {
    see: ["See the true target",
      "The orange box is a real kinematic MuJoCo body. The robot knows only a sampled 3D observation.",
      "Choose Clean, press Follow, and compare the green observation with the orange truth."],
    noise: ["Add measurement uncertainty",
      "We sample three independent Gaussian errors with standard deviation σ in metres. Increasing σ changes the controller input, not the underlying robot.",
      "Select Noise · 1 cm or Noise · 3 cm, press Follow, and compare the observation RMSE with the clean case."],
    drop: ["What if the observation never arrives?",
      "A missed sample supplies no new target coordinate. The green marker disappears and the robot retains its last servo reference.",
      "Select Missing · 100%, press Follow, and inspect received/missed counts and true tracking error."],
    compare: ["Measure, don't guess",
      "Use the recorded experiment notebook. The error metric is computed from the robot's true TCP, not from the corrupted observations.",
      "Run each preset for the same simulated time after Reset. Record Clean first, then one degraded condition."],
    camera: ["Build a real RGB perception pipeline",
      "A fixed MuJoCo camera produces pixels. A colour threshold detects the orange box. A calibrated ray intersects an assumed-height plane to estimate XYZ.",
      "Go to the RGB camera workshop under the real 3D viewer. Press Capture & detect, then jog Z and capture again. Watch 3D localisation error grow when the height assumption fails."]
  };
  const perceptionPresets = {
    clean:{noise:0, loss:0}, mild:{noise:0.01, loss:0},
    strong:{noise:0.03, loss:0}, missing:{noise:0.008, loss:1}
  };
  const lab02Records = [];
  const observationPlot = $("observation-error-plot");
  const observationCtx = observationPlot.getContext("2d");
  let observationHistory=[], observationLastTime=-1, observationLastCount=-1;
  function lab02Stage(name) {
    const stage=lab02Stages[name];
    if (!stage) return;
    document.querySelectorAll("[data-lab02-step]").forEach(button => {
      const current=button.dataset.lab02Step===name;
      button.classList.toggle("current",current);
      button.setAttribute("aria-pressed",String(current));
    });
    $("lab02-stage-title").textContent=stage[0];
    $("lab02-stage-description").textContent=stage[1];
    $("lab02-stage-task").textContent=stage[2];
    $("lab02-notebook").hidden=name!=="compare";
    if (name==="camera") {
      $("lab02-rgb-workshop").scrollIntoView({behavior:"smooth",block:"center"});
    }
  }
  document.querySelectorAll("[data-lab02-step]").forEach(button => {
    button.addEventListener("click",()=>lab02Stage(button.dataset.lab02Step));
  });
  function drawObservationError() {
    const ctx=observationCtx,w=observationPlot.width,h=observationPlot.height;
    ctx.clearRect(0,0,w,h);
    ctx.fillStyle="#f8fbfa"; ctx.fillRect(0,0,w,h);
    const left=49,right=w-15,top=16,bottom=h-25;
    const observed=observationHistory.filter(p=>p.e!==null);
    const maxError=Math.max(1,5,...observed.map(p=>p.e));
    const maxTime=Math.max(1,...observationHistory.map(p=>p.t));
    const x=t=>left+t/maxTime*(right-left);
    const y=e=>bottom-e/maxError*(bottom-top);
    ctx.strokeStyle="#dce8e5";ctx.lineWidth=1;
    for(let i=0;i<=3;i++) {
      const yy=bottom-i/3*(bottom-top);
      ctx.beginPath();ctx.moveTo(left,yy);ctx.lineTo(right,yy);ctx.stroke();
      ctx.fillStyle="#7d9590";ctx.font="11px system-ui";
      ctx.fillText((maxError*i/3).toFixed(0)+" cm",5,yy+4);
    }
    ctx.fillText("Simulated time  "+maxTime.toFixed(2)+" s",left,bottom+19);
    let prev=null;
    for (const point of observationHistory) {
      if (point.e===null) {prev=null;continue;}
      ctx.fillStyle="#189889";
      ctx.beginPath();ctx.arc(x(point.t),y(point.e),2.4,0,2*Math.PI);ctx.fill();
      if(prev) {
        ctx.strokeStyle="#158b7e";ctx.lineWidth=2;ctx.beginPath();
        ctx.moveTo(x(prev.t),y(prev.e));ctx.lineTo(x(point.t),y(point.e));ctx.stroke();
      }
      prev=point;
    }
  }
  function updateLab02Perception(data) {
    const point=p=>Array.isArray(p)
      ? p.map(n=>Number(n).toFixed(3)).join(", ") : "Not received";
    const count=Number(data.observation_count)||0;
    const received=Number(data.observations_received)||0;
    const missed=Number(data.missed_observations)||0;
    const latest=data.last_observation_xyz_m;
    $("perception-truth").textContent=point(data.target_xyz_m);
    $("perception-estimate").textContent=point(latest);
    $("perception-residual").textContent=data.observation_error_m===null || data.observation_error_m===undefined
      ? "No new sample" : (100*Number(data.observation_error_m)).toFixed(2)+" cm";
    $("perception-counts").textContent=received+" / "+missed;
    $("perception-rmse").textContent=data.observation_rmse_m===null || data.observation_rmse_m===undefined
      ? "No accepted samples" : (100*Number(data.observation_rmse_m)).toFixed(2)+" cm";
    $("perception-tracking-mean").textContent=data.tracking_mean_error_m===null || data.tracking_mean_error_m===undefined
      ? "No physics samples" : (100*Number(data.tracking_mean_error_m)).toFixed(2)+" cm";
    $("lab02-live-value").textContent=Number(data.time_s).toFixed(2)+" s · "+
      received+" received / "+missed+" missed · true TCP error "+
      (100*Number(data.error_m)).toFixed(1)+" cm";
    if(data.time_s<observationLastTime || count<observationLastCount) {
      observationHistory=[];observationLastCount=-1;
    }
    if(count!==observationLastCount && count>0) {
      observationHistory.push({t:Number(data.time_s),
        e:latest && data.observation_error_m!==null
          ?100*Number(data.observation_error_m):null});
      if(observationHistory.length>160)observationHistory.shift();
      observationLastCount=count;
    }
    observationLastTime=Number(data.time_s);
    drawObservationError();
  }
  function lab02Table() {
    const rows=$("lab02-records");
    rows.replaceChildren();
    if(!lab02Records.length) {
      const tr=document.createElement("tr"),td=document.createElement("td");
      td.colSpan=5;td.textContent="No experiment recorded yet.";
      tr.appendChild(td);rows.appendChild(tr);
    }
    for(const r of lab02Records){
      const tr=document.createElement("tr");
      [Math.round(r.noise*100)+" cm",Math.round(r.loss*100)+"%",
       r.time.toFixed(2)+" s",
       r.observationRmse===null ? "No samples" : (100*r.observationRmse).toFixed(2)+" cm",
       (100*r.mean).toFixed(2)+" cm"].forEach(value=>{
         const td=document.createElement("td");td.textContent=value;tr.appendChild(td);
       });
      rows.appendChild(tr);
    }
    const baseline=[...lab02Records].reverse().find(r=>r.noise===0&&r.loss===0);
    const altered=[...lab02Records].reverse().find(r=>r.noise!==0||r.loss!==0);
    if(!baseline||!altered) {
      $("lab02-comparison").textContent="Record one clean run and one degraded run, both after Reset, to compare measured results.";
      return;
    }
    const deltaT=Math.abs(baseline.time-altered.time);
    if(deltaT>0.1 || baseline.target!==altered.target ||
       baseline.gain!==altered.gain || baseline.moving!==altered.moving) {
      $("lab02-comparison").textContent=
        "Not directly comparable: match target offsets, gain, moving/held mode, and simulated duration (within 0.1 s). Time gap: "+
        deltaT.toFixed(2)+" s.";
      return;
    }
    $("lab02-comparison").textContent=
      "Measured mean true TCP error: clean "+(baseline.mean*100).toFixed(2)+
      " cm, degraded "+(altered.mean*100).toFixed(2)+
      " cm. Change (degraded − clean): "+
      ((altered.mean-baseline.mean)*100).toFixed(2)+
      " cm. These are two seeded runs, not a statistical guarantee.";
  }
  $("lab02-record").addEventListener("click",()=>{
    if(!isPerceptionLab)return;
    if(!state || state.tracking_mean_error_m===null || Number(state.time_s)<=0) {
      $("lab02-comparison").textContent="Run real MuJoCo physics first, then record its measured values.";
      return;
    }
    lab02Records.push({
      noise:Number(state.noise_m),loss:Number(state.occlusion_probability),
      time:Number(state.time_s),mean:Number(state.tracking_mean_error_m),
      observationRmse:state.observation_rmse_m===null ? null : Number(state.observation_rmse_m),
      target:(state.target_offset_xyz_m||[]).join(","),
      gain:Number(state.gain),moving:Boolean(state.tracking_enabled)
    });
    if(lab02Records.length>8)lab02Records.shift();
    lab02Table();
  });
  $("lab02-clear").addEventListener("click",()=>{
    lab02Records.length=0;lab02Table();
  });
  for(const button of document.querySelectorAll("[data-perception-preset]")) {
    button.addEventListener("click",async()=>{
      if(!isPerceptionLab)return;
      const preset=perceptionPresets[button.dataset.perceptionPreset];
      if(!preset)return;
      playing=false;$("play").textContent="Play";
      while(busy)await wait(35);
      busy=true;
      try{
        $("noise").value=String(preset.noise);
        $("occlusion").value=String(preset.loss);
        sliderText();
        await request(endpoint+"/config",{
          method:"POST",body:JSON.stringify(config())
        });
        // Reset hides the old green estimate. Refresh the real camera even
        // if the reset occurs while MuJoCo time is still at zero.
        cameraDirty = true;
        render(await request(endpoint+"/reset",{method:"POST"}));
        $("lab02-preset-status").textContent=
          "Preset applied; MuJoCo reset to seed 42. σ="+
          (preset.noise*100).toFixed(1)+" cm, loss="+
          (preset.loss*100).toFixed(0)+"%. Press Follow, then record at a fixed simulation time.";
      }catch(error){
        $("lab02-preset-status").textContent="Could not apply preset: "+error.message;
      }finally{busy=false}
    });
  }
  if(isPerceptionLab)lab02Stage("see");

  // An independent IMAGE-BASED perception exercise: capture a real RGB
  // frame from a named MuJoCo camera and process its pixels on the server.
  // It does not replace the core Lab 02 synthetic XYZ feedback controller.
  $("rgb-capture").addEventListener("click", async () => {
    if (!isPerceptionLab) return;
    const button = $("rgb-capture");
    button.disabled = true;
    $("rgb-status").textContent = "Rendering the fixed MuJoCo RGB camera and detecting orange pixels…";
    try {
      const report = await request(endpoint + "/rgb-inspect");
      if (!report.uses_rgb_pixels || !report.rgb_jpeg_base64)
        throw Error("The camera returned no real RGB image");
      const picture = $("rgb-photo");
      const mask = $("rgb-mask");
      picture.src = "data:image/jpeg;base64," + report.rgb_jpeg_base64;
      mask.src = "data:image/png;base64," + report.segmentation_png_base64;
      picture.hidden = false;
      mask.hidden = false;
      $("rgb-photo-empty").hidden = true;
      $("rgb-mask-empty").hidden = true;
      const detection = report.detection;
      $("rgb-uv").textContent = detection
        ? detection.centroid_uv_px.map(v => Number(v).toFixed(1)).join(", ") + " px"
        : "Not detected";
      $("rgb-count").textContent = detection
        ? String(detection.pixel_count) + " pixels" : "0";
      $("rgb-xyz").textContent = report.estimated_target_xyz_m
        ? report.estimated_target_xyz_m.map(v => Number(v).toFixed(3)).join(", ")
        : "Unknown";
      $("rgb-error").textContent = report.localisation_error_m !== null
        ? (100 * report.localisation_error_m).toFixed(2) + " cm" : "Not measurable";
      $("rgb-plane").textContent =
        "Assumed target plane Z = " + report.assumed_plane_z_m.toFixed(3) +
        " m. The detector uses RGB pixels only; the simulator's true XYZ is used only for evaluation. " +
        "Moving the target along Z violates this plane assumption.";
      $("rgb-status").textContent =
        (report.status === "detected" ? "Detected" : "No detection") +
        " · MuJoCo simulation time " + report.simulation_time_s.toFixed(2) +
        " s (snapshot, not a live camera stream). " + report.detail;
    } catch (error) {
      $("rgb-status").textContent =
        "Real MuJoCo RGB perception unavailable: " + error.message +
        ". The rest of Lab 02 and the UR10e remain usable.";
    } finally {
      button.disabled = false;
    }
  });

  function sliderText() {
    for (const id of ["dx", "dy", "dz"]) {
      const value = Number($(id).value);
      $(id + "-out").textContent = (value > 0 ? "+" : "") + value.toFixed(2) + " m";
    }
    $("gain-out").textContent = Number($("gain").value).toFixed(1);
    $("noise-out").textContent = Number($("noise").value).toFixed(3) + " m";
    $("occlusion-out").textContent = Math.round(Number($("occlusion").value) * 100) + "%";
  }
  function config() {
    return {
      dx_m: Number($("dx").value), dy_m: Number($("dy").value),
      dz_m: Number($("dz").value), gain: Number($("gain").value),
      noise_m: lesson === "02" ? Number($("noise").value) : 0,
      occlusion: lesson === "02" ? Number($("occlusion").value) : 0,
    };
  }
  for (const id of ["dx", "dy", "dz", "gain", "noise", "occlusion"]) {
    $(id).addEventListener("input", sliderText);
    $(id).addEventListener("change", async () => {
      // Let learners issue target-centre commands while MuJoCo is following.
      // Only the Play loop sends API updates, avoiding competing physics requests.
      if (isTrackingLab && playing) {
        pendingConfiguration = config();
        message("New user target queued; continuing real MuJoCo tracking.");
        return;
      }
      playing = false;
      $("play").textContent = "Play";
      await perform(() => request(endpoint + "/config", {
        method: "POST", body: JSON.stringify(config()),
      }));
      // A user jog is a real command, so resume the physics feedback loop
      // even when the goal moves by only 1 cm (within the teaching tolerance).
      if (isTrackingLab && ["dx", "dy", "dz"].includes(id) && !playing) {
        $("play").click();
      }
    });
  }
  // A 1 cm nudge updates the same bounded XYZ slider and API route.
  // No direct manipulation of rendered geometry: only MuJoCo state can move it.
  for (const control of document.querySelectorAll("[data-jog]")) {
    control.addEventListener("click", () => {
      const [axis, direction] = control.dataset.jog.split(":");
      const slider = $(axis);
      const next = Math.min(Number(slider.max), Math.max(
        Number(slider.min), Number(slider.value) + Number(direction) * 0.01
      ));
      if (next === Number(slider.value)) {
        message("Jog limit reached. Change direction or Reset.");
        return;
      }
      slider.value = next.toFixed(2);
      slider.dispatchEvent(new Event("input", {bubbles:true}));
      slider.dispatchEvent(new Event("change", {bubbles:true}));
    });
  }
  async function commandFollow(enabled) {
    if (!isTrackingLab) return;
    // Serialize Follow/Hold against the outstanding physics request.
    while (busy) await wait(35);
    busy = true;
    try {
      const result = await request(endpoint + "/follow", {
        method: "POST", body: JSON.stringify({enabled}),
      });
      render(result);
      message(enabled
        ? "FOLLOW accepted: robot tracking the moving simulated target. Change XYZ sliders to steer its centre."
        : "HOLD accepted: the target marker is now frozen; the robot can finish reaching it.");
    } catch (error) {
      message("Robot command rejected: " + error.message);
      return;
    } finally {
      busy = false;
    }
    if (enabled && !playing) $("play").click();
  }
  $("follow-start").addEventListener("click", () => commandFollow(true));
  $("follow-hold").addEventListener("click", () => commandFollow(false));
  $("step").addEventListener("click", () =>
    perform(() => request(endpoint + "/step", {method: "POST", body: JSON.stringify({steps: 100})}))
  );
  $("reset").addEventListener("click", async () => {
    playing = false; $("play").textContent = "Play";
    cameraDirty = true;
    await perform(() => request(endpoint + "/reset", {method: "POST"}));
  });
  $("plan").addEventListener("click", async () => {
    playing = false; $("play").textContent = "Play";
    await perform(() => request(endpoint + "/plan", {method: "POST"}));
    if (state && !state.plan.planned) message(state.plan.reason || "Planner could not verify a path.");
  });
  $("play").addEventListener("click", async () => {
    if (playing) {
      playing = false; $("play").textContent = "Play"; return;
    }
    playing = true; $("play").textContent = "Pause";
    while (playing) {
      if (busy) { await wait(80); continue; }
      busy = true;
      try {
        if (pendingConfiguration) {
          const update = pendingConfiguration;
          pendingConfiguration = null;
          render(await request(endpoint + "/config", {
            method: "POST", body: JSON.stringify(update),
          }));
        }
        const result = await request(endpoint + "/step", {
          method: "POST", body: JSON.stringify({steps: isTrackingLab ? 30 : 60}),
        });
        render(result);
        // An instantaneous goal hit must not stop continuous target tracking.
        // In Lab 01 Play stays live even inside the 3.5 cm success zone:
        // otherwise a 1 cm goal jog would be ignored as "already reached".
        // Learners pause deliberately; other labs preserve stop-on-success.
        if (result.stopped_on_contact || (!isTrackingLab && result.success))
          playing = false;
      } catch (error) {
        playing = false; message(error.message);
      } finally { busy = false; }
      await wait(isTrackingLab ? 40 : 90);
    }
    $("play").textContent = "Play";
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) { playing = false; $("play").textContent = "Play"; }
  });

  function viewerUrl(port) {
    const url = new URL(location.href);
    if (url.hostname.endsWith(".app.github.dev")) {
      url.hostname = url.hostname.replace(/-8000\.app\.github\.dev$/, `-${port}.app.github.dev`);
      url.port = "";
    } else {
      url.port = String(port);
    }
    url.pathname = "/"; url.search = ""; url.hash = "";
    return url.toString();
  }
  $("start-viewer").addEventListener("click", async () => {
    $("start-viewer").disabled = true;
    $("viewer-message").textContent = "Starting official MuJoCo Studio 3D…";
    try {
      const data = await request("/api/studio/start", {
        method: "POST", body: JSON.stringify({scene}),
      });
      if (!data.available || data.scene !== scene) throw Error("Viewer did not accept this scene");
      const url = viewerUrl(data.port);
      $("open-viewer").href = url;
      $("open-viewer").hidden = false;
      $("studio-frame").src = url;
      if (stateCanvas) stateCanvas.style.display = "none";
      $("studio-frame").hidden = false;
      $("viewer-placeholder").hidden = true;
      $("viewer-message").textContent =
        "Studio has started on port " + data.port +
        ", but browser access to 3D is not yet confirmed. " +
        "If this panel says 'localhost refused to connect', check " +
        "http://localhost:" + data.port +
        "/ directly and use Open 3D in separate tab. " +
        "Your lesson, controls and built-in 3D remain together on this page (port 8000).";
    } catch (error) {
      $("viewer-message").textContent =
        "Studio unavailable: " + error.message + ". The built-in 3D view is still showing measured MuJoCo physics; the tutorial works without Studio.";
    } finally { $("start-viewer").disabled = false; }
  });
  sliderText();
  initialise();
})();
