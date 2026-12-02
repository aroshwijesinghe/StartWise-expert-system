"use strict";

const panel = document.querySelector("#panel");
const historyPanel = document.querySelector("#history");
const error = document.querySelector("#error");
let answers = {};
let revision = 0;
const sessionKey = "startwise-consultation-v6";
function add(container, tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  container.append(element);
  return element;
}

function button(container, label, action, className = "quiet") {
  const control = add(container, "button", label, className);
  control.type = "button";
  control.addEventListener("click", action);
  return control;
}

function details(container, label) {
  const disclosure = add(container, "details");
  add(disclosure, "summary", label);
  return disclosure;
}

function formatFacts(evidence) {
  return Object.entries(evidence || {}).map(([key, value]) => key + " = " + value).join(", ");
}

function fillResult(pane, item) {
  pane.replaceChildren();
  const card = add(pane, "article", undefined, "result");
  card.setAttribute("data-enter", "");
  const rank = item.rank || 1;
  const leading = item.leading ?? rank === 1;
  const likelihood = item.likelihood != null ? item.likelihood : null;
  const share = likelihood != null ? ` · ${likelihood}%` : "";
  add(card, "span",
    `#${rank} ${leading ? "Leading assumption" : "Alternative assumption"}${share}`,
    "badge");
  add(card, "h3", item.label);
  if (likelihood != null) {
    const chance = add(card, "p", undefined, "likelihood");
    add(chance, "strong", likelihood + "%");
    chance.append(document.createTextNode(
      " relative likelihood among the ranked assumptions (advisory share of evidence, not a calibrated probability)."));
    const meter = add(card, "div", undefined, "likelihood-meter");
    meter.setAttribute("role", "img");
    meter.setAttribute("aria-label", likelihood + " percent relative likelihood");
    const fill = add(meter, "span");
    fill.style.width = Math.max(6, Math.min(100, likelihood)) + "%";
  }
  add(card, "p", item.check);
  if (item.support && Object.keys(item.support).length) {
    const total = Object.values(item.support).reduce((sum, weight) => sum + weight, 0) || 1;
    const groups = add(card, "p", "Evidence share: ", "support");
    Object.entries(item.support).forEach(([group, weight], index) => {
      if (index) groups.append(document.createTextNode(" · "));
      groups.append(document.createTextNode(`${group} ${Math.round(100 * weight / total)}%`));
    });
  }
  const why = details(card, "Why this assumption?");
  const list = add(why, "ul");
  (item.why || []).forEach(step => {
    const facts = step.evidence ? formatFacts(step.evidence) : "";
    add(list, "li", step.why + " (" + step.id + ")" + (facts ? " · matched: " + facts : ""));
  });
  const verify = details(card, "How to verify");
  (item.verification || []).forEach(text => add(verify, "p", text));
}

function renderAssessment(panel, data) {
  const layout = add(panel, "div", undefined, "assessment-layout");
  const copy = add(layout, "div", undefined, "assessment-copy");
  add(copy, "p", data.message);
  if (data.results.length) {
    add(copy, "p", data.certainty_policy ||
      "Each percentage is that cause’s share of the total evidence weight among the ranked assumptions. Advisory relative likelihood, not a calibrated probability.",
      "certainty-key");
  }
  if (data.coverage) {
    add(copy, "p", data.coverage[0] + " of " + data.coverage[1] + " follow-up observations available.", "support");
  }

  if (data.results.length) {
    const board = add(layout, "div", undefined, "assessment-board");
    const tabs = add(board, "div", undefined, "result-tabs");
    tabs.setAttribute("role", "tablist");
    tabs.setAttribute("aria-label", "Ranked assumptions");
    const pane = add(board, "div", undefined, "result-pane");
    pane.setAttribute("role", "tabpanel");
    const tabButtons = [];
    data.results.forEach((item, index) => {
      const rank = item.rank || index + 1;
      const leading = item.leading ?? rank === 1;
      const tab = add(tabs, "button", undefined, "rank-tab");
      tab.type = "button";
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-selected", String(index === 0));
      const meta = add(tab, "span", undefined, "rank-meta");
      add(meta, "span", `#${rank} · ${leading ? "Leading" : "Alternative"}`, "rank-label");
      add(meta, "span", item.label, "rank-title");
      if (item.likelihood != null) add(tab, "span", item.likelihood + "%", "rank-pct");
      tab.addEventListener("click", () => {
        tabButtons.forEach((control, i) => control.setAttribute("aria-selected", String(i === index)));
        fillResult(pane, item);
      });
      tabButtons.push(tab);
    });
    fillResult(pane, data.results[0]);
  }

  if (data.unknowns?.length) {
    const unknown = details(layout, "Incomplete information (" + data.unknowns.length + ")");
    unknown.className = "engine-trace";
    add(unknown, "p", "Missing answers stay unknown. The engine does not invent equipment or symptoms.");
    const list = add(unknown, "ul");
    data.unknowns.forEach(prompt => add(list, "li", prompt));
  }

  if (data.trace?.length) {
    const trace = details(layout, "How the engine reasoned");
    trace.className = "engine-trace";
    add(trace, "p", "Highest-priority matching rule fires first. Heuristic rules use provisional weights.");
    const list = add(trace, "ol", undefined, "trace");
    data.trace.forEach(step => {
      const facts = formatFacts(step.evidence);
      const heuristic = step.heuristic ? " · heuristic" : "";
      const line = add(list, "li", step.id + " · priority " + step.priority + heuristic + " · " + facts +
        " → " + step.conclusion + (step.alternatives?.length ? " · Also on agenda " + step.alternatives.join(", ") : ""));
      if (step.source && data.sources?.[step.source]) {
        add(line, "br");
        const [label, url] = data.sources[step.source];
        add(line, "a", label).href = url;
      }
    });
  }

  const actions = add(layout, "div", undefined, "actions");
  button(actions, "Start over", () => {
    try { sessionStorage.removeItem(sessionKey); } catch {}
    update({});
  });
}

function picklist(container, question) {
  const wrap = add(container, "div", undefined, "picklist");
  const title = add(wrap, "label", question.id === "year" ? "Manufacturing year" : "Model / version");
  title.htmlFor = "pick-search";
  const search = add(wrap, "input");
  search.type = "search";
  search.id = "pick-search";
  search.className = "pick-search";
  search.placeholder = "Type to filter models…";
  search.autocomplete = "off";
  const scroll = add(wrap, "div", undefined, "pick-scroll");
  scroll.setAttribute("role", "listbox");
  scroll.setAttribute("aria-label", title.textContent);
  const empty = add(wrap, "p", "No matches. Try another word, or choose I don’t know.", "pick-empty");
  empty.hidden = true;
  const meta = add(wrap, "p", "", "pick-count");

  function paint(filter = "") {
    const needle = filter.trim().toLowerCase();
    scroll.replaceChildren();
    let shown = 0;
    question.options.forEach(([value, label]) => {
      if (needle && !label.toLowerCase().includes(needle)) return;
      shown += 1;
      const option = button(scroll, label, () => update({...answers, [question.id]: value}), "pick-item");
      option.setAttribute("role", "option");
      const arrow = add(option, "span", "›");
      arrow.setAttribute("aria-hidden", "true");
    });
    empty.hidden = shown > 0;
    meta.textContent = shown + " of " + question.options.length + " options";
  }

  paint();
  search.addEventListener("input", () => paint(search.value));
  if (!question.options.some(([value]) => value === "unknown")) {
    button(wrap, "I don’t know", () => update({...answers, [question.id]: "unknown"}));
  }
  return search;
}

function setStage(data) {
  const stage = !data.question ? "assessment"
    : data.history.length ? "consulting"
    : "start";
  document.body.dataset.stage = stage;
}

function render(data, focus) {
  setStage(data);
  const progress = document.querySelector("#progress");
  progress.replaceChildren();
  data.progress.labels.forEach((label, index) => {
    const step = add(progress, "li", `${index + 1}. ${label}`);
    if (index === data.progress.stage) step.setAttribute("aria-current", "step");
    if (index < data.progress.stage) step.className = "complete";
  });
  document.querySelector("#step-status").textContent = data.question
    ? `${data.history.length} answers recorded · Select an answer to continue`
    : "Assessment complete · Compare ranked possibilities in the board below";
  panel.replaceChildren();
  panel.setAttribute("data-enter", "");
  const heading = add(panel, "h2", data.question?.prompt ?? "Your starting assessment");
  heading.tabIndex = -1;
  if (data.variant) {
    const {label, fuel, starting, reference} = data.variant;
    const card = details(panel, "Catalogue · " + label);
    card.className = "reference";
    const fuelLabel = {efi:"Fuel injection", carb:"Carburettor", electric:"Battery electric"}[fuel] ?? "Multiple / unknown fuel systems";
    const startLabel = {both:"Electric and kick start", electric:"Electric start"}[starting] ?? "Starting equipment unverified";
    add(card, "p", "Catalogue lists: " + [fuelLabel, startLabel].join(" · "));
    add(card, "p", data.variant.verification);
    add(card, "p", data.variant.period);
    const link = add(card, "a", reference[0]);
    link.href = reference[1];
  }
  if (data.progress.stage > 0 && data.profile) {
    const fuel = {efi:"EFI", carb:"Carburettor", electric:"Battery electric", unknown:"Unknown"}[data.profile.fuel];
    const basis = {catalogue:"matched catalogue entry; model-year applicability is provisional", rider:"rider reported", observed_label:"observed FI / EFI label", unknown:"not established"}[data.profile.basis];
    if (fuel) add(panel, "p", `Fuel system: ${fuel} · ${basis}`, "profile");
  }
  if (data.question) {
    const options = add(panel, "div", undefined, "options");
    if (data.question.options.length > 12) {
      picklist(options, data.question);
    } else for (const [value, label] of data.question.options) {
      const option = button(options, label, () => update({...answers, [data.question.id]:value}), "option");
      const arrow = add(option, "span", "›");
      arrow.setAttribute("aria-hidden", "true");
    }
    add(details(panel, "Why this question?"), "p", data.question.reason);
    if (data.history.length) button(panel, "Back to previous question", () =>
      update(Object.fromEntries(data.history.slice(0, -1).map(({id}) => [id, answers[id]]))));
  } else {
    renderAssessment(panel, data);
  }
  historyPanel.replaceChildren();
  historyPanel.hidden = !data.history.length;
  if (data.history.length) {
    const history = details(historyPanel, "Review or edit your answers");
    history.open = data.history.length <= 4;
    const list = add(history, "ul", undefined, "history-list");
    data.history.forEach((step, index) => {
      const item = add(list, "li");
      add(item, "span", step.prompt + " " + step.label);
      const edit = button(item, "Change", () => update(Object.fromEntries(
        data.history.slice(0, index).map(({id}) => [id, answers[id]]))));
      edit.setAttribute("aria-label", "Change answer to " + step.prompt);
    });
  }
  if (focus) heading.focus();
}

async function update(next, focus = true) {
  const request = ++revision;
  error.textContent = "";
  panel.setAttribute("aria-busy", "true");
  panel.querySelectorAll("button").forEach(control => control.disabled = true);
  try {
    const response = await fetch("/api/consult", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(next),
      signal: AbortSignal.timeout(10000)
    });
    const data = await response.json();
    if (request !== revision) return;
    if (!response.ok) throw new Error(data.error);
    answers = data.answers;
    try { sessionStorage.setItem(sessionKey, JSON.stringify(answers)); } catch {}
    render(data, focus);
  } catch (problem) {
    if (request === revision) {
      error.replaceChildren();
      add(error, "span", "Could not continue. Check that python app.py is running and open http://127.0.0.1:8000. " + problem.message + " ");
      button(error, "Retry this answer", () => update(next, focus));
    }
  } finally {
    if (request === revision) {
      panel.setAttribute("aria-busy", "false");
      panel.querySelectorAll("button").forEach(control => { control.disabled = false; });
    }
  }
}

document.querySelector("#reset").addEventListener("click", () => update({}));
let saved = {};
try {
  const value = JSON.parse(sessionStorage.getItem(sessionKey) || "{}");
  if (value && typeof value === "object" && !Array.isArray(value)) saved = value;
} catch {}
update(saved, false);
