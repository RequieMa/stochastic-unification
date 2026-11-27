/* Stochastic Unification — one drift field, eight equivalent representations. */

(() => {
  "use strict";

  const API_ROOT = "/api";
  const MAX_LATEX_LENGTH = 320;
  const KATEX_BASE = {
    throwOnError: true,
    strict: "ignore",
    trust: false,
    output: "htmlAndMathml",
  };
  const SOURCE_LABELS = {
    sde: "SDE",
    "euler-maruyama": "Euler–Maruyama",
    fpe: "FPE",
    "om-action": "OM Action",
    "msrjd-action": "MSRJD Action",
  };

  const state = {
    model: null,
    systemId: null,
    mode: null,
    modeInputs: {},
    editorRole: null,
    editorTrigger: null,
    editingDirty: false,
    pending: false,
    modeSwitching: false,
    toastTimer: 0,
    flashTimer: 0,
  };

  const el = {};
  document.addEventListener("DOMContentLoaded", init);

  async function init() {
    cacheElements();
    initTheme();
    bindGlobalEvents();

    if (!window.katex) {
      showLoadError("公式渲染器没有加载。", "KaTeX 静态资源缺失，请重新启动服务。");
      return;
    }

    await loadInitialModel();
  }

  function cacheElements() {
    el.grid = document.getElementById("equation-grid");
    el.themeToggle = document.getElementById("theme-toggle");
    el.toast = document.getElementById("toast");
    el.toastMessage = document.getElementById("toast-message");
    el.modelBar = document.querySelector(".model-bar");
    el.modeButtons = Array.from(document.querySelectorAll(".mode-button"));
  }

  /* ---------- Theme ------------------------------------------------------ */

  function initTheme() {
    syncThemeButton();
    el.themeToggle.addEventListener("click", () => {
      const current = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
      applyTheme(current === "dark" ? "light" : "dark", true);
    });
  }

  function applyTheme(theme, persist) {
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#101612" : "#f4f1e8");
    if (persist) {
      try {
        localStorage.setItem("su-theme", theme);
      } catch (_) {
        /* Storage can be unavailable in private contexts. */
      }
    }
    syncThemeButton();
  }

  function syncThemeButton() {
    const isDark = document.documentElement.dataset.theme === "dark";
    el.themeToggle.setAttribute("aria-pressed", isDark ? "true" : "false");
    el.themeToggle.setAttribute(
      "aria-label",
      isDark ? "切换到浅色模式" : "切换到深色模式"
    );
  }

  /* ---------- API -------------------------------------------------------- */

  class ApiError extends Error {
    constructor(message, status, detail) {
      super(message);
      this.name = "ApiError";
      this.status = status;
      this.detail = detail;
    }
  }

  async function fetchJSON(path, options = {}) {
    let response;
    try {
      response = await fetch(`${API_ROOT}${path}`, {
        headers: { Accept: "application/json", ...(options.headers || {}) },
        ...options,
      });
    } catch (error) {
      throw new ApiError("无法连接到转换服务。", 0, error);
    }

    let payload = null;
    try {
      payload = await response.json();
    } catch (_) {
      payload = null;
    }

    if (!response.ok) {
      throw new ApiError(
        extractErrorMessage(payload) || `请求失败（HTTP ${response.status}）。`,
        response.status,
        payload
      );
    }
    return payload;
  }

  function extractErrorMessage(payload) {
    if (!payload) return "";
    const detail = payload.detail ?? payload.error ?? payload;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      const first = detail[0];
      if (first && typeof first.msg === "string") {
        return first.msg.replace(/^Value error,\s*/i, "");
      }
      return "";
    }
    if (detail && typeof detail === "object" && typeof detail.message === "string") {
      return detail.message;
    }
    return "";
  }

  function friendlyApiError(error) {
    if (!(error instanceof ApiError)) return "出现了一个意外错误，请稍后再试。";
    if (error.status === 0) return "无法连接到服务。请确认后端正在运行，然后重试。";
    if (error.status === 422) return error.message || "这个 LaTeX 表达式没有通过校验。";
    if (error.status === 404) return "找不到这个方程系统，请刷新页面后重试。";
    if (error.status >= 500) return "服务端在重写方程时出错了，请稍后再试。";
    return error.message || "请求没有完成，请稍后再试。";
  }

  async function loadInitialModel() {
    refreshModeButtons();
    try {
      const manifest = await fetchJSON("/systems");
      const available = (manifest.systems || []).filter(
        (item) => item.status === "available"
      );
      const chosen =
        available.find((item) => item.id === manifest.default_system) || available[0];
      if (!chosen) throw new ApiError("目前没有可用的方程系统。", 404, manifest);

      state.systemId = chosen.id;
      const model = await fetchJSON(`/systems/${encodeURIComponent(chosen.id)}`);
      if (!model.drift?.mode || !Array.isArray(model.drift.modes)) {
        throw new ApiError(
          "服务端返回的是旧版数据。请重启后端服务后刷新页面。",
          409,
          model
        );
      }
      renderModel(model);
    } catch (error) {
      console.error(error);
      showLoadError("方程没有载入。", friendlyApiError(error), { retry: true });
    }
  }

  async function requestRender(mode, inputLatex, editedFrom = null) {
    return fetchJSON(`/systems/${encodeURIComponent(state.systemId)}/render`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode,
        input_latex: inputLatex,
        edited_from: editedFrom,
      }),
    });
  }

  /* ---------- Model rendering -------------------------------------------- */

  function renderModel(model, options = {}) {
    closeEditor({ restoreFocus: false });
    state.model = model;
    syncDriftState(model.drift);

    const equations = model.equations || [];
    const fragment = document.createDocumentFragment();
    equations.forEach((equation) => fragment.appendChild(buildCard(equation)));
    el.grid.replaceChildren(fragment);
    el.grid.setAttribute("aria-busy", "false");
    document.title = "Langevin Equation ⇄ Fokker–Planck Equation";

    refreshModeButtons();
    if (options.flash) flashCards();
    if (options.focusRole) {
      const token = el.grid.querySelector(
        `.drift-token[data-source="${options.focusRole}"]`
      );
      if (token) token.focus({ preventScroll: true });
    }
  }

  function syncDriftState(drift) {
    state.mode = drift.mode;
    (drift.modes || []).forEach((option) => {
      if (!(option.id in state.modeInputs)) {
        state.modeInputs[option.id] = option.default_latex;
      }
    });
    state.modeInputs[drift.mode] = drift.input_latex;
  }

  function refreshModeButtons() {
    const busy =
      !state.model || state.pending || state.modeSwitching;
    el.modeButtons.forEach((button) => {
      button.disabled = busy;
      button.setAttribute(
        "aria-pressed",
        String(button.dataset.mode === state.mode)
      );
    });
    if (el.modelBar) {
      el.modelBar.setAttribute("aria-busy", busy ? "true" : "false");
      el.modelBar.classList.toggle("is-switching", state.modeSwitching);
    }
  }

  function buildCard(equation) {
    const card = document.createElement("article");
    card.className = "equation-card";
    card.dataset.role = equation.role;
    card.dataset.accent = equation.accent;
    card.setAttribute("aria-labelledby", `card-title-${equation.role}`);

    const head = document.createElement("header");
    head.className = "card-head";

    if (equation.eyebrow) {
      const eyebrow = document.createElement("p");
      eyebrow.className = "card-eyebrow";
      eyebrow.textContent = equation.eyebrow;
      head.appendChild(eyebrow);
    }

    const title = document.createElement("h2");
    title.className = "card-title";
    title.id = `card-title-${equation.role}`;
    title.textContent = equation.title;
    head.appendChild(title);

    if (equation.subtitle) {
      const subtitle = document.createElement("p");
      subtitle.className = "card-subtitle";
      subtitle.textContent = equation.subtitle;
      head.appendChild(subtitle);
    }
    card.appendChild(head);

    const panel = document.createElement("div");
    panel.className = "formula-panel";
    const lines = document.createElement("div");
    lines.className = "formula-lines";

    (equation.lines || []).forEach((line) => {
      lines.appendChild(buildFormulaLine(line, equation.role));
    });
    panel.appendChild(lines);
    card.appendChild(panel);

    const editorHost = document.createElement("div");
    editorHost.className = "editor-slot";
    editorHost.id = `editor-host-${equation.role}`;
    editorHost.hidden = true;
    card.appendChild(editorHost);

    return card;
  }

  function buildFormulaLine(line, role) {
    const row = document.createElement("div");
    row.className = "formula-line";
    if (line.indent) row.classList.add("is-indented");

    if (line.label) {
      const label = document.createElement("span");
      label.className = "formula-label";
      label.textContent = line.label;
      row.appendChild(label);
    }

    const scroller = document.createElement("div");
    scroller.className = "formula-scroll";
    const formula = document.createElement("div");
    formula.className = "formula-math";

    (line.segments || []).forEach((segment) => {
      if (segment.kind === "drift") {
        formula.appendChild(buildDriftToken(segment.latex, role));
      } else {
        const span = document.createElement("span");
        span.className = "formula-segment";
        renderInlineMath(span, segment.latex);
        formula.appendChild(span);
      }
    });

    scroller.appendChild(formula);
    row.appendChild(scroller);
    return row;
  }

  function buildDriftToken(latex, role) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "drift-token";
    button.dataset.source = role;
    button.setAttribute("aria-controls", `editor-host-${role}`);
    button.setAttribute("aria-expanded", "false");
    button.setAttribute(
      "aria-label",
      `编辑漂移项，从 ${sourceLabel(role)} 修改`
    );
    button.title = `编辑漂移项 · ${sourceLabel(role)}`;

    const math = document.createElement("span");
    math.className = "drift-math";
    renderInlineMath(math, latex);
    button.appendChild(math);
    button.appendChild(icon("pencil", "drift-pencil"));

    button.addEventListener("click", () => openEditor(role, button));
    return button;
  }

  function renderInlineMath(target, latex) {
    try {
      window.katex.render(`\\displaystyle ${latex}`, target, KATEX_BASE);
      target.classList.remove("math-fallback");
      target.removeAttribute("data-raw");
    } catch (error) {
      console.error("Could not render LaTeX segment", latex, error);
      target.classList.add("math-fallback");
      target.dataset.raw = latex;
      target.textContent = latex;
    }
  }

  function icon(name, className = "") {
    const span = document.createElement("span");
    span.className = `icon-wrap ${className}`.trim();
    span.setAttribute("aria-hidden", "true");
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "icon");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", `#icon-${name}`);
    svg.appendChild(use);
    span.appendChild(svg);
    return span;
  }

  function sourceLabel(role) {
    return SOURCE_LABELS[role] || role;
  }

  /* ---------- Drift mode -------------------------------------------------- */

  async function switchMode(nextMode) {
    if (
      !state.model ||
      state.pending ||
      state.modeSwitching ||
      nextMode === state.mode
    ) {
      return;
    }

    if (state.editorRole) {
      if (state.editingDirty) {
        showToast("先应用或取消当前编辑，再切换漂移类型");
        const input = editorCard()?.querySelector(".latex-input");
        if (input) input.focus();
        return;
      }
      closeEditor({ restoreFocus: false });
    }

    const previousMode = state.mode;
    const inputLatex = state.modeInputs[nextMode] ?? "";
    state.mode = nextMode;
    state.modeSwitching = true;
    refreshModeButtons();

    try {
      const updated = await requestRender(nextMode, inputLatex, null);
      state.modeInputs[updated.drift.mode] = updated.drift.input_latex;
      renderModel(updated, { flash: true });
      showToast(`已切换到${updated.drift.label}`);
    } catch (error) {
      console.error(error);
      state.mode = previousMode;
      showToast(friendlyApiError(error));
    } finally {
      state.modeSwitching = false;
      refreshModeButtons();
    }
  }

  /* ---------- Inline editor ---------------------------------------------- */

  function openEditor(role, trigger) {
    if (state.pending || state.modeSwitching) return;

    const currentCard = editorCard();
    const targetCard = cardForRole(role);
    if (!targetCard) return;

    if (state.editorRole === role) {
      const input = targetCard.querySelector(".latex-input");
      if (input) {
        input.focus();
        input.setSelectionRange(input.value.length, input.value.length);
        return;
      }
    }

    if (
      state.editorRole &&
      state.editorRole !== role &&
      state.editingDirty &&
      currentCard
    ) {
      showToast("先完成当前编辑，或取消后再切换");
      const currentInput = currentCard.querySelector(".latex-input");
      if (currentInput) currentInput.focus();
      return;
    }

    if (currentCard) closeEditor({ restoreFocus: false });

    const host = targetCard.querySelector(".editor-slot");
    if (!host) return;

    state.editorRole = role;
    state.editorTrigger = trigger || null;
    state.editingDirty = false;
    targetCard.classList.add("is-editing");
    targetCard
      .querySelectorAll(".drift-token")
      .forEach((item) => item.setAttribute("aria-expanded", "true"));

    const form = buildEditor(role);
    host.replaceChildren(form);
    host.hidden = false;

    const input = form.querySelector(".latex-input");
    updateEditorPreview(form);
    requestAnimationFrame(() => {
      input.focus({ preventScroll: true });
      input.setSelectionRange(input.value.length, input.value.length);
      const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      host.scrollIntoView({
        block: "nearest",
        behavior: reduceMotion ? "auto" : "smooth",
      });
    });
  }

  function buildEditor(role) {
    const drift = state.model.drift;
    const source = sourceLabel(role);

    const form = document.createElement("form");
    form.className = "drift-editor";
    form.noValidate = true;
    form.setAttribute("aria-labelledby", `editor-title-${role}`);

    const head = document.createElement("div");
    head.className = "editor-head";
    const title = document.createElement("h3");
    title.className = "editor-title";
    title.id = `editor-title-${role}`;
    title.appendChild(icon("pencil"));
    title.appendChild(document.createTextNode(`编辑${drift.label}`));
    head.appendChild(title);

    const sourceBadge = document.createElement("span");
    sourceBadge.className = "editor-source";
    sourceBadge.textContent = `从 ${source} 编辑`;
    head.appendChild(sourceBadge);
    form.appendChild(head);

    const labelRow = document.createElement("div");
    labelRow.className = "editor-label-row";
    const label = document.createElement("label");
    label.className = "editor-label";
    label.htmlFor = `drift-input-${role}`;
    label.textContent = `${drift.label} · LaTeX`;
    labelRow.appendChild(label);
    const counter = document.createElement("span");
    counter.className = "char-count";
    labelRow.appendChild(counter);
    form.appendChild(labelRow);

    const input = document.createElement("input");
    input.type = "text";
    input.id = `drift-input-${role}`;
    input.className = "latex-input";
    input.name = "input_latex";
    input.value = drift.input_latex;
    input.autocomplete = "off";
    input.autocapitalize = "off";
    input.spellcheck = false;
    input.setAttribute("aria-describedby", `editor-message-${role}`);
    form.appendChild(input);

    const previewRow = document.createElement("div");
    previewRow.className = "preview-row";
    const previewLabel = document.createElement("span");
    previewLabel.className = "preview-label";
    previewLabel.textContent = "预览";
    previewRow.appendChild(previewLabel);
    const preview = document.createElement("div");
    preview.className = "preview-canvas";
    previewRow.appendChild(preview);
    form.appendChild(previewRow);

    const message = document.createElement("p");
    message.className = "editor-message";
    message.id = `editor-message-${role}`;
    message.setAttribute("role", "alert");
    form.appendChild(message);

    const actions = document.createElement("div");
    actions.className = "editor-actions";
    const keyboard = document.createElement("span");
    keyboard.className = "keyboard-hint";
    keyboard.textContent = "Enter 应用 · Esc 取消";
    actions.appendChild(keyboard);

    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.className = "btn btn-ghost";
    cancel.textContent = "取消";
    cancel.addEventListener("click", () => closeEditor({ restoreFocus: true }));
    actions.appendChild(cancel);

    const apply = document.createElement("button");
    apply.type = "submit";
    apply.className = "btn btn-primary";
    apply.textContent = "应用并同步";
    actions.appendChild(apply);
    form.appendChild(actions);

    input.addEventListener("input", () => {
      state.editingDirty = true;
      updateEditorPreview(form);
    });

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      submitEditor(form, role);
    });

    form.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        closeEditor({ restoreFocus: true });
      }
    });

    form._elements = { input, preview, message, counter, apply, cancel, previewRow };
    return form;
  }

  function updateEditorPreview(form) {
    if (!form || !form._elements) return;
    const { input, preview, counter, apply, previewRow } = form._elements;
    const rawLength = input.value.length;
    counter.textContent = `${rawLength} / ${MAX_LATEX_LENGTH}`;
    counter.classList.toggle("is-over", rawLength > MAX_LATEX_LENGTH);

    const latex = normalizeInput(input.value);
    let problem = "";

    if (!latex) {
      preview.replaceChildren(placeholder("输入 LaTeX 后在这里预览。"));
      apply.disabled = true;
      setEditorError(form, "");
      input.setAttribute("aria-invalid", "false");
      previewRow.classList.remove("is-invalid");
      return;
    }

    if (rawLength > MAX_LATEX_LENGTH) {
      problem = `表达式最多 ${MAX_LATEX_LENGTH} 个字符。`;
    } else if (latex.includes("&") || latex.includes("\\\\")) {
      problem = "表达式需要是单行，不能包含对齐或换行命令。";
    }

    let rendered = false;
    if (!problem) {
      try {
        preview.replaceChildren();
        window.katex.render(latex, preview, {
          ...KATEX_BASE,
          displayMode: true,
        });
        rendered = true;
      } catch (error) {
        problem = describeKatexError(error);
      }
    }

    if (!rendered) {
      preview.replaceChildren(placeholder("无法预览"));
    }

    apply.disabled = Boolean(problem);
    input.setAttribute("aria-invalid", problem ? "true" : "false");
    previewRow.classList.toggle("is-invalid", Boolean(problem));
    setEditorError(form, problem);
  }

  function describeKatexError(error) {
    const message = String(error?.message || "");
    if (!message) return "无法渲染这段公式，请检查 LaTeX 语法。";
    if (/Undefined control sequence: \\([A-Za-z]+)/.test(message)) {
      const command = message.match(/Undefined control sequence: \\([A-Za-z]+)/)?.[1];
      return `KaTeX 不认识命令 \\${command || ""}。`;
    }
    if (
      message.includes("Expected '}'") ||
      message.toLowerCase().includes("expected '}'")
    ) {
      return "花括号还没有闭合。";
    }
    if (message.includes("\\right")) {
      return "\\left 与 \\right 没有配对。";
    }
    if (
      message.includes("Unexpected end of input") ||
      message.includes("Expected end of input")
    ) {
      return "表达式还没有写完。";
    }
    if (/Too many|too long/i.test(message)) {
      return "表达式过于复杂。";
    }
    return "无法渲染这段公式，请检查 LaTeX 语法。";
  }

  function setEditorError(form, text) {
    const message = form?._elements?.message;
    if (message) message.textContent = text || "";
  }

  function placeholder(text) {
    const span = document.createElement("span");
    span.className = "preview-placeholder";
    span.textContent = text;
    return span;
  }

  async function submitEditor(form, role) {
    if (state.pending || state.modeSwitching) return;
    updateEditorPreview(form);
    const { input, message, apply } = form._elements;
    if (apply.disabled) {
      input.focus();
      return;
    }

    const mode = state.model.drift.mode;
    const latex = normalizeInput(input.value);
    setEditorError(form, "");
    setPending(form, true);

    try {
      const updated = await requestRender(mode, latex, role);
      state.modeInputs[updated.drift.mode] = updated.drift.input_latex;
      closeEditor({ restoreFocus: false });
      renderModel(updated, { flash: true, focusRole: role });
      showToast(`已从 ${sourceLabel(role)} 更新，全部表示同步`);
    } catch (error) {
      console.error(error);
      setPending(form, false);
      const friendly = friendlyApiError(error);
      setEditorError(form, friendly);
      message.textContent = friendly;
      input.setAttribute("aria-invalid", "true");
      input.focus();
    }
  }

  function setPending(form, pending) {
    state.pending = pending;
    form.classList.toggle("is-loading", pending);
    form.setAttribute("aria-busy", pending ? "true" : "false");
    if (form._elements) {
      form._elements.apply.disabled = pending;
      form._elements.apply.textContent = pending ? "正在同步…" : "应用并同步";
      form._elements.cancel.disabled = pending;
      form._elements.input.disabled = pending;
    }
    refreshModeButtons();
  }

  function closeEditor({ restoreFocus = true } = {}) {
    if (!state.editorRole) return;
    const card = editorCard();
    const trigger = state.editorTrigger;
    if (card) {
      card.classList.remove("is-editing");
      card
        .querySelectorAll(".drift-token")
        .forEach((item) => item.setAttribute("aria-expanded", "false"));
      const host = card.querySelector(".editor-slot");
      if (host) {
        host.hidden = true;
        host.replaceChildren();
      }
    }

    state.editorRole = null;
    state.editorTrigger = null;
    state.editingDirty = false;
    state.pending = false;
    refreshModeButtons();
    if (restoreFocus && trigger && trigger.isConnected) {
      trigger.focus({ preventScroll: true });
    }
  }

  function editorCard() {
    return state.editorRole ? cardForRole(state.editorRole) : null;
  }

  function cardForRole(role) {
    return Array.from(el.grid.querySelectorAll(".equation-card")).find(
      (card) => card.dataset.role === role
    );
  }

  /* ---------- Status and errors ------------------------------------------ */

  function showToast(message) {
    clearTimeout(state.toastTimer);
    el.toastMessage.textContent = message;
    el.toast.classList.add("is-visible");
    state.toastTimer = window.setTimeout(() => {
      el.toast.classList.remove("is-visible");
    }, 3400);
  }

  function flashCards() {
    clearTimeout(state.flashTimer);
    const cards = el.grid.querySelectorAll(".equation-card");
    cards.forEach((card) => card.classList.add("is-synced"));
    state.flashTimer = window.setTimeout(() => {
      cards.forEach((card) => card.classList.remove("is-synced"));
    }, 900);
  }

  function showLoadError(title, description, { retry = false } = {}) {
    state.model = null;
    refreshModeButtons();
    el.grid.setAttribute("aria-busy", "false");
    const box = document.createElement("div");
    box.className = "load-error";
    const heading = document.createElement("h2");
    heading.textContent = title;
    const copy = document.createElement("p");
    copy.textContent = description;
    box.appendChild(heading);
    box.appendChild(copy);

    if (retry) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn-primary";
      button.textContent = "重新载入";
      button.addEventListener("click", () => {
        button.disabled = true;
        button.textContent = "正在重试…";
        loadInitialModel().finally(() => {
          if (button.isConnected) {
            button.disabled = false;
            button.textContent = "重新载入";
          }
        });
      });
      box.appendChild(button);
    }

    el.grid.replaceChildren(box);
  }

  /* ---------- Helpers ---------------------------------------------------- */

  function normalizeInput(raw) {
    let value = String(raw ?? "").trim();
    const wrappers = [
      ["$$", "$$"],
      ["$", "$"],
      ["\\(", "\\)"],
      ["\\[", "\\]"],
    ];
    for (const [open, close] of wrappers) {
      if (
        value.length > open.length + close.length &&
        value.startsWith(open) &&
        value.endsWith(close)
      ) {
        value = value.slice(open.length, -close.length).trim();
        break;
      }
    }
    return value;
  }

  function bindGlobalEvents() {
    el.modeButtons.forEach((button) => {
      button.addEventListener("click", () => switchMode(button.dataset.mode));
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && state.editorRole && !state.pending) {
        closeEditor({ restoreFocus: true });
      }
    });
  }
})();
