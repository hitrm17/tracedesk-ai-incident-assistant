// Check the exported browser ranking against both Python evaluation sets.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const read = file => fs.readFileSync(file, 'utf8')
const html = read('docs/index.html')
const script = html.split('<script>')[1].split('</script>')[0]
const fixtures = JSON.parse(read('results.json'))
const ctx = {console}
vm.createContext(ctx)
vm.runInContext(script.split('const offline=')[0], ctx)
const tests = [...fixtures.details, ...fixtures.holdout.details]
for (const test of tests) {
  const result = ctx.calculate(test)
  assert.equal(result.status, test.status, test.query)
  if (result.hits.length) {
    assert.equal(result.hits[0].id, test.top, test.query)
    assert.ok(Math.abs(result.hits[0].score - test.score) < 0.00011)
  }
}
console.log('Verified offline decisions for', tests.length, 'queries.')

// Run the exported page's event handlers in a minimal simulated DOM.
const elements = {}
const element = () => ({
  value: '', checked: false, parentElement: {style: {}}, children: [],
  appendChild(child) { this.children.push(child) }, addEventListener() {}
})
const get = name => elements[name] ??= element()
get('q').value = 'IntegrityError: FOREIGN KEY constraint failed'
get('area').value = 'All'
const page = {document: {
  getElementById: get, querySelector: get, createElement: element,
  querySelectorAll: () => []
}}
vm.createContext(page)
vm.runInContext(script, page)
assert.match(get('result').innerHTML, /SQL02 \/ inspect/)
const outcomes = ['SQL02 / inspect', 'PY07 / inspect', 'PY01 / inspect',
                  'Needs clarification', 'No reliable match']
assert.equal(get('chips').children.length, outcomes.length)
get('chips').children.forEach((button, i) => {
  button.onclick()
  assert.ok(get('result').innerHTML.includes(outcomes[i]), button.textContent)
})
console.log('Verified all five example buttons in the simulated DOM.')
