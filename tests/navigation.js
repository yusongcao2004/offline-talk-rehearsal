// Exercise the deck's own inline script against a small in-memory DOM.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { runInNewContext } = require("node:vm");

const html = readFileSync(join(__dirname, "..", "slides.html"), "utf8");
const notes = readFileSync(join(__dirname, "..", "click-script.md"), "utf8");
for (const landmark of ["gate", "bay", "stripe"]) {
  const mentioned = new RegExp("\\b" + landmark + "\\b", "i");
  if (mentioned.test(notes) || mentioned.test(html.replace(/<[^>]*>/g, ""))) {
    assert.ok(html.includes('class="' + landmark + '"'), "Missing diagram landmark: " + landmark);
  }
}
const slides = Array.from(html.matchAll(/<section\s+data-slide="\d+"/g), () => ({}));
assert.equal(slides.length, 3);
assert.doesNotMatch(html, /click-script\.md|timing\.tsv|rehearsal\.md/i);

function eventTarget() {
  const handlers = new Map();
  return {
    addEventListener(name, callback) { handlers.set(name, callback); },
    trigger(name, event) { handlers.get(name)(event); },
  };
}

const controls = new Map();
for (const id of ["previous", "next", "position"]) {
  assert.ok(html.includes('id="' + id + '"'));
  controls.set("#" + id, eventTarget());
}
assert.match(html, /<nav\b[^>]*\bhidden\b/);
controls.set("nav", { hidden: true });

const document = eventTarget();
document.querySelector = selector => controls.get(selector);
document.querySelectorAll = selector => {
  assert.equal(selector, "section[data-slide]");
  return slides;
};
runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], { document });

function verify(page) {
  assert.deepEqual(slides.map(slide => slide.hidden), slides.map((_, i) => i + 1 !== page));
  assert.equal(controls.get("#position").textContent, "Slide " + page + " of 3");
  assert.equal(controls.get("#previous").disabled, page === 1);
  assert.equal(controls.get("#next").disabled, page === 3);
}
function press(key) {
  document.trigger("keydown", { key, preventDefault() {} });
}

assert.equal(controls.get("nav").hidden, false);
verify(1);
press("ArrowLeft");
verify(1);
controls.get("#next").trigger("click");
verify(2);
press("ArrowRight");
verify(3);
press("ArrowRight");
verify(3);
controls.get("#previous").trigger("click");
verify(2);
press("ArrowLeft");
verify(1);
console.log("PASS: slide navigation in a simulated DOM");
