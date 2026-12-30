'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../docs/teamingneers-architecture.html'), 'utf8');

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.attributes = {};
    this.events = {};
    this.value = '';
    this.textContent = '';
    this.classes = new Set();
    this.classList = {toggle: (name, active) => active ? this.classes.add(name) : this.classes.delete(name)};
  }
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren(...nodes) { this.children = nodes; }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  removeAttribute(name) { delete this.attributes[name]; }
  addEventListener(name, handler) { this.events[name] = handler; }
  focus() { this.focused = true; }
  click() { if (!this.disabled) this.events.click(); }
}
const ids = new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(([,id]) => [id, new Element(id)]));
const get = id => ids.get(id);
const buttons = id => get(id).children.filter(node => node.tag === 'button');
assert.doesNotMatch(html, /<(?:script|link|iframe|img)\b[^>]*(?:src|href)=/i);
for (const [,id] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.has(id), id);
vm.runInNewContext(html.match(/<script>([\s\S]+)<\/script>/)[1], {
  document: {getElementById: get, createElement: tag => new Element(tag), createElementNS: (_, tag) => new Element(tag)}
});
for (const [name, count] of [['runtime', 7], ['memory', 9], ['future', 10]]) {
  const [diagram] = get(name + '-chart').children;
  assert.equal(diagram.tag, 'svg');
  assert.equal(diagram.children.filter(node => node.tag === 'path').length, count);
  const labels = diagram.children.filter(node => node.tag === 'text');
  assert.ok(labels.every(node => node.textContent.length <= 24));
}
assert.equal(buttons('runtime-graph').length, 6);
buttons('runtime-graph')[5].click();
assert.equal(get('runtime-detail').children[0].textContent, 'Git + SQLite');
assert.equal(get('agent-grid').children.length, 12);
get('agent-search').value = 'traceability';
get('agent-search').events.input();
assert.equal(get('agent-grid').children.length, 1);
get('agent-search').value = 'no matching worker';
get('agent-search').events.input();
assert.equal(get('agent-grid').children.length, 0);
const trace = buttons('trace-graph');
trace[4].click();
const direct = get('trace-edges').children.map(row => row.children[0]);
assert.ok(direct.some(link => link.textContent === 'Software req. → Test'));
direct.find(link => link.textContent === 'Software req. → Interface').click();
assert.equal(trace[5].attributes['aria-pressed'], 'true');
assert.ok(trace[5].focused);
assert.ok(trace[0].classes.has('up'));
assert.ok(!trace[5].classes.has('up'));
assert.ok(trace[8].classes.has('down'));
trace[0].click();
assert.ok(!trace[0].classes.has('up'));
assert.ok(trace[5].classes.has('down'));

const advance = get('advance'), fail = get('fail');
assert.ok(fail.disabled);
for (let attempt = 0; attempt < 4; attempt += 1) {
  advance.click();
  fail.click();
}
assert.ok(advance.disabled);
assert.match(get('loop-message').textContent, /held.*4\/4/);
get('reset').click();
advance.click();
advance.click();
assert.match(get('loop-message').textContent, /approval is required/);
advance.click();
assert.match(get('loop-message').textContent, /next stage is eligible/);
assert.ok(advance.disabled);
const [cycle] = get('workflow-stages').children;
const workflow = cycle.children.filter(node => node.tag === 'g');
assert.equal(workflow.length, 18);
const paths = cycle.children.filter(node => node.tag === 'path');
for (const role of ['trace', 'memory', 'context', 'approval']) {
  assert.ok(paths.some(path => path.attributes.class === 'v-edge ' + role));
}
workflow[6].click();
assert.match(get('workflow-output').children[1].textContent, /Coding agent.*source citations/);
workflow[14].events.keydown({key:'Enter', preventDefault() {}});
assert.equal(workflow[14].attributes['aria-pressed'], 'true');
assert.equal(get('workflow-output').children[0].textContent, 'Git memory');
get('workflow-change').click();
assert.ok(!workflow[0].classes.has('affected'));
assert.ok(workflow.slice(1,14).every(node => node.classes.has('affected')));
assert.ok(paths.some(path => path.classes.has('affected') && path.attributes['marker-end'].includes('impact')));
get('workflow-failure').click();
assert.ok(workflow.slice(0,8).every(node => node.classes.has('affected')));
assert.ok(workflow.slice(8).every(node => !node.classes.has('affected')));
assert.ok(paths.some(path => path.attributes['marker-start'] === 'url(#v-arrow-impact)'));
get('workflow-failure').click();
assert.ok(workflow.every(node => !node.classes.has('affected')));
assert.ok(paths.every(path => !path.attributes['marker-start']));
get('reference-link').click();
assert.equal(get('reference').open, true);
console.log('Architecture guide interactions passed');
