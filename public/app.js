"use strict";

const panel = document.querySelector("#panel");
const historyPanel = document.querySelector("#history");
const error = document.querySelector("#error");
let answers = {};
let revision = 0;
let currentData;
const sessionKey = "startwise-consultation-v2";
const demos = {
  click: {brand:"unknown", fuel_system:"unknown", fuel_mark:"unknown", hazard:"no", starter:"electric",
    symptom:"click", clicks:"rapid", lights:"unknown", storage:"yes"},
  efi: {brand:"Yamaha", model:"fzv2", match:"yes", hazard:"no", starter:"electric",
    symptom:"crank", fuel:"present", efi_lamp:"yes"},
  carb: {brand:"Yamaha", model:"ray115", match:"yes", hazard:"no", starter:"electric",
    symptom:"stall", fuel:"present", cold:"yes"}
};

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

function render(data, focus) {
  currentData = data;
  const progress = document.querySelector("#progress");
  progress.replaceChildren();
  data.progress.labels.forEach((label, index) => {
    const step = add(progress, "li", `${index + 1}. ${label}`);
    if (index === data.progress.stage) step.setAttribute("aria-current", "step");
    if (index < data.progress.stage) step.className = "complete";
  });
  document.querySelector("#step-status").textContent = data.question
    ? `${data.history.length} answers recorded · Select an answer to continue`
    : "Assessment complete · Review the evidence and verification checks";
  panel.replaceChildren();
  const heading = add(panel, "h2", data.question?.prompt ?? "Your starting assessment");
  heading.tabIndex = -1;
  if (data.variant) {
    const {label, fuel, starting, reference} = data.variant;
    const card = add(panel, "div", undefined, "reference");
    add(card, "p", label);
    const fuelLabel = {efi:"Fuel injection", carb:"Carburettor"}[fuel] ?? "Fuel system unverified";
    const startLabel = {both:"Electric and kick start", electric:"Electric start"}[starting] ?? "Starting equipment unverified";
    add(card, "p", [fuelLabel, startLabel].join(" · "));
    const link = add(card, "a", reference[0]);
    link.href = reference[1];
  }
  if (data.question) {
    add(panel, "p", data.question.reason);
    const options = add(panel, "div", undefined, "options");
    for (const [value, label] of data.question.options) {
      const option = button(options, label, () => update({...answers, [data.question.id]:value}), "option");
      const arrow = add(option, "span", "›");
      arrow.setAttribute("aria-hidden", "true");
    }
    add(details(panel, "Why this question?"), "p", data.question.reason);
    if (data.history.length) button(panel, "Back to previous question", () =>
      update(Object.fromEntries(data.history.slice(0, -1).map(({id}) => [id, answers[id]]))));
  } else {
    add(panel, "p", data.message);
    if (data.results.length) add(panel, "p", "These are possible causes, not a confirmed fault. Evidence bands are rule weights, not probabilities.");
    if (data.outcome) {
      const outcome = add(panel, "div", undefined, "reference");
      add(outcome, "h3", "Your reported check outcome");
      add(outcome, "p", data.results.find(item => item.id === data.outcome.cause).label);
      add(outcome, "p", data.outcome.message);
    }
    if (data.coverage) {
      add(panel, "p", data.coverage[0] + " of " + data.coverage[1] + " follow-up observations available.");
    }
    data.results.forEach((item, index) => {
      const card = add(panel, "article", undefined, "result");
      add(card, "span", (index === 0 && data.results[1]?.points !== item.points ? "Leading possibility · " : "") +
        item.confidence + " evidence", "badge");
      add(card, "h3", item.label);
      add(card, "p", item.check);
      const why = details(card, "Why this result?");
      const list = add(why, "ul");
      item.why.forEach(step => add(list, "li", step.why + " (" + step.id + ")"));
      const verify = details(card, "How to verify this possibility");
      item.verification.forEach(text => add(verify, "p", text));
      add(verify, "p", "After this check has been completed, record what happened:");
      const outcomes = add(verify, "div", undefined, "options");
      for (const [value, label] of [["resolved", "Normal starting returned"], ["persists", "The problem remains"], ["unknown", "Not checked / I don’t know"]]) {
        button(outcomes, label, () => update({...answers, checked_cause:item.id, check_outcome:value}));
      }
    });
    if (data.unknowns.length) {
      const unknown = details(panel, "Information still unknown");
      const list = add(unknown, "ul");
      data.unknowns.forEach(prompt => add(list, "li", prompt));
    }
    if (data.trace.length) {
      const trace = details(panel, "View the rule trace");
      add(trace, "p", "Evidence bands use provisional rule weights. Higher-priority rules run first. Each evidence group contributes its strongest weight per cause.");
      const list = add(trace, "ol", undefined, "trace");
      data.trace.forEach(step => {
        const facts = Object.entries(step.evidence).map(([key, value]) => key + " = " + value).join(", ");
        const line = add(list, "li", step.id + " · priority " + step.priority + " · " + facts +
          " → " + step.conclusion + (step.alternatives.length ? " · Also on agenda " + step.alternatives.join(", ") : ""));
        if (step.source && data.sources[step.source]) {
          add(line, "br");
          const [label, url] = data.sources[step.source];
          add(line, "a", label).href = url;
        }
      });
    }
    button(panel, "Download assessment", downloadReport);
  }
  historyPanel.replaceChildren();
  historyPanel.hidden = !data.history.length;
  if (data.history.length) {
    const history = details(historyPanel, "Review or edit your answers");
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

function downloadReport() {
  const data = currentData;
  const lines = ["StartWise starting assessment", "", data.message, "", "OBSERVATIONS"];
  data.history.forEach(item => lines.push(`${item.prompt} ${item.label}`));
  lines.push("", "POSSIBLE CAUSES — not confirmed diagnoses");
  data.results.forEach(item => {
    lines.push("", `${item.label} (${item.confidence} evidence)`, item.check, ...item.verification);
    item.why.forEach(step => lines.push(`${step.id}: ${step.why}`));
  });
  if (data.outcome) lines.push("", "REPORTED CHECK OUTCOME", data.outcome.cause, data.outcome.message);
  const url = URL.createObjectURL(new Blob([lines.join("\n")], {type:"text/plain;charset=utf-8"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "StartWise-assessment.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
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
      panel.querySelectorAll("button").forEach(control => control.disabled = false);
    }
  }
}

document.querySelector("#reset").addEventListener("click", () => update({}));
document.querySelectorAll("[data-demo]").forEach(control =>
  control.addEventListener("click", () => update(demos[control.dataset.demo])));
let saved = {};
try {
  const value = JSON.parse(sessionStorage.getItem(sessionKey) || "{}");
  if (value && typeof value === "object" && !Array.isArray(value)) saved = value;
} catch {}
update(saved, false);
