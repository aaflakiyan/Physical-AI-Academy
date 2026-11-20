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
      title: "Lab 01 · Control a real UR10e model",
      subtitle: "Move a six-joint Universal Robots UR10e in MuJoCo with feedback control.",
      question: "How does a UR10e reach a target?",
      intro: "The robot repeatedly measures its tool-centre point, calculates error and commands six bounded joint-position references.",
      goal: "Identify the six revolute joints, the base/world frame, the tool-centre point (TCP) and the measured 3D position error. Observe the effect of control gain.",
      prediction: "With gain = 0, the robot should hold its current position. With a moderate gain, will the TCP error decrease?",
      theory: "The simulator computes the TCP and the 3×6 translational Jacobian from real joint positions. A damped least-squares velocity command is converted into limited joint-position references. The MuJoCo position actuators then produce the physical motion.",
      equation: "Δq̇ = Jᵀ (J Jᵀ + λ² I)⁻¹ · k · (p_target − p_TCP)",
      note: "All positions and offsets are in metres; joints are in radians, commanded joint velocities are capped at 0.38 rad/s. This is position feedback only, not full six-dimensional pose control.",
      criterion: "Aim for < 3.5 cm actual TCP error. Report initial and final error, simulation time and whether joint motion appears smooth.",
      failure: "Negative control: set gain to zero and run the same steps. The TCP should not converge. A target too far from the home pose may fail local IK.",
      quiz: "What does the 3×6 Jacobian map in this exercise?",
      choices: ["Six joint velocities to three TCP linear velocities", "RGB pixels to object labels", "Forces to motor temperature"],
      answer: 0,
      answerWhy: "The translational Jacobian relates the UR10e's six joint rates to the TCP's 3D linear velocity.",
      original: "/blob/academy/ur10e-learning-path-2026-11/docs/UR10E_LEARNING_PATH.md#lab-01--3d-feedback-reaching",
    },
    "02": {
      title: "Lab 02 · UR10e perception and uncertainty",
      subtitle: "Use the same six-joint robot with deliberately imperfect target observations.",
      question: "What happens when perception is uncertain?",
      intro: "The underlying robot and its physics are unchanged; only the target observation can be noisy or missing.",
      goal: "Distinguish the true MuJoCo target from the robot's synthetic measurement. Measure tracking error, observation count, and the effect of lost observations.",
      prediction: "Increase noise from 0 to 2 cm. Does the tracking error become less stable? At 100% observation loss, should the arm hold position?",
      theory: "For a controlled experiment, the observed 3D target is the true simulated target plus seeded Gaussian noise. An occluded observation is rejected and the last measured joint pose is held. This isolates sensing effects before students implement camera geometry.",
      equation: "p_observed = p_target + ε,   ε ∼ N(0, σ² I)",
      note: "This lab uses synthetic Cartesian measurements, NOT detections from a rendered MuJoCo camera. The real 3D Studio view shows robot geometry, not evidence of vision model inference.",
      criterion: "Compare three equal-duration runs with σ = 0, 0.01 and 0.03 m. Report real TCP error and how many observations were missed.",
      failure: "Negative control: use 100% occlusion. No new observation reaches the controller, so it should hold. Do not equate the visual target marker with a perception model.",
      quiz: "What is the ground-truth position in this experiment?",
      choices: ["The noisy sampled target", "The target stored in MuJoCo's world state", "The current motor command"],
      answer: 1,
      answerWhy: "The MuJoCo target site provides truth for evaluation; the controller receives a separately corrupted measurement.",
      original: "/blob/academy/ur10e-learning-path-2026-11/docs/UR10E_LEARNING_PATH.md#lab-02--perception-errors-same-ur10e",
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
      original: "/blob/academy/ur10e-learning-path-2026-11/docs/UR10E_LEARNING_PATH.md#lab-03--obstacle-and-bounded-waypoint-planning",
    },
  };
  const cfg = lessons[lesson];
  let playing = false, busy = false, state = null;
  $("nav-" + lesson)?.classList.add("active");
  $("lab-title").textContent = cfg.title;
  $("lab-subtitle").textContent = cfg.subtitle;
  $("lesson-question").textContent = cfg.question;
  $("lesson-intro").textContent = cfg.intro;
  $("learning-goal").textContent = cfg.goal;
  $("prediction").textContent = cfg.prediction;
  $("theory").textContent = cfg.theory;
  $("equation").textContent = cfg.equation;
  $("theory-note").textContent = cfg.note;
  $("success-criterion").textContent = cfg.criterion;
  $("failure-case").textContent = cfg.failure;
  $("quiz-question").textContent = cfg.quiz;
  $("full-lesson").href = "https://github.com/aaflakiyan/Physical-AI-Academy" + cfg.original;
  $("vision-controls").hidden = lesson !== "02";
  $("plan").hidden = lesson !== "03";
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
  function render(data) {
    state = data;
    $("metric-error").textContent = (100 * data.error_m).toFixed(1) + " cm";
    $("metric-success").textContent = data.success ? "Target reached" : "Moving / pending";
    $("metric-time").textContent = data.time_s.toFixed(2) + " s";
    $("metric-contacts").textContent = String(data.obstacle_contact_steps);
    $("joint-values").textContent = data.q_rad.map(x => fmt(x, 2)).join(", ");
    $("tcp-values").textContent = data.tcp_xyz_m.map(x => fmt(x)).join(", ");
    $("target-values").textContent = data.target_xyz_m.map(x => fmt(x)).join(", ");
    $("visual-mode").textContent = data.mesh_assets_verified
      ? "Verified official UR10e mesh assets"
      : "UR10e collision-geometry fallback";
    if (data.stopped_on_contact) message("Contact stop: the UR10e has stopped because the simulated obstacle registered contact.");
    if (lesson === "03" && data.plan.planned) {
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
      playing = false;
      $("play").textContent = "Play";
      await perform(() => request(endpoint + "/config", {
        method: "POST", body: JSON.stringify(config()),
      }));
    });
  }
  $("step").addEventListener("click", () =>
    perform(() => request(endpoint + "/step", {method: "POST", body: JSON.stringify({steps: 100})}))
  );
  $("reset").addEventListener("click", async () => {
    playing = false; $("play").textContent = "Play";
    await perform(() => request(endpoint + "/reset", {method: "POST"}));
  });
  $("plan").addEventListener("click", async () => {
    playing = false;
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
        const result = await request(endpoint + "/step", {
          method: "POST", body: JSON.stringify({steps: 60}),
        });
        render(result);
        if (result.success || result.stopped_on_contact) playing = false;
      } catch (error) {
        playing = false; message(error.message);
      } finally { busy = false; }
      await wait(90);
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
      $("studio-frame").hidden = false;
      $("viewer-placeholder").hidden = true;
      $("viewer-message").textContent =
        "Studio has started on port " + data.port +
        ", but browser access to 3D is not yet confirmed. " +
        "If this panel says 'localhost refused to connect', check " +
        "http://localhost:" + data.port +
        "/ directly and use Open 3D in separate tab. " +
        "The Academy tutorial remains at http://localhost:8000/.";
    } catch (error) {
      $("viewer-message").textContent =
        "Studio unavailable: " + error.message + ". The Python physics lab can still run.";
    } finally { $("start-viewer").disabled = false; }
  });
  sliderText();
  initialise();
})();
