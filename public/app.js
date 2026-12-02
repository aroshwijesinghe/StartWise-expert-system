"use strict";

const panel = document.querySelector("#panel");
const historyPanel = document.querySelector("#history");
const error = document.querySelector("#error");
let answers = {};
let revision = 0;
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
    const options = add(panel, "div", undefined, "options");
    for (const [value, label] of data.question.options) {
      const option = button(options, label, () => update({...answers, [data.question.id]:value}), "option");
      const arrow = add(option, "span", "›");
      arrow.setAttribute("aria-hidden", "true");
    }
    add(details(panel, "Why this question?"), "p", data.question.reason);
  } else {
    add(panel, "p", data.message);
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
    });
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

async function update(next, focus = true) {
  const request = ++revision;
  error.textContent = "";
  panel.setAttribute("aria-busy", "true");
  panel.querySelectorAll("button").forEach(control => control.disabled = true);
  try {
    const response = await fetch("/api/consult", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(next)
    });
    const data = await response.json();
    if (request !== revision) return;
    if (!response.ok) throw new Error(data.error);
    answers = next;
    render(data, focus);
  } catch (problem) {
    if (request === revision) error.textContent = "Could not update the consultation. " + problem.message;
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
update({}, false);
