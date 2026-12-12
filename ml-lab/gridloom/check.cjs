const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const model = source.slice(source.indexOf('function radius('),source.indexOf('function draw('));
const context = {};
vm.runInNewContext(model,context);
const normal = context.simulate(0,.9);
const hot = context.simulate(32,.9);
assert.equal(hot.length,72);
assert.deepEqual(hot.slice(0,24),normal.slice(0,24));
assert.equal(hot[24].rolling,normal[24].rolling);
for (const [key,hits,width] of [['fixed',42,'20.2'],['rolling',57,'56.7']]) {
  assert.equal(hot.filter(r=>Math.abs(r.actual-r.forecast)<=r[key]).length,hits);
  assert.equal((hot.reduce((sum,r)=>sum+2*r[key],0)/72).toFixed(1),width);
}
for (let percent = 80; percent <= 97; percent++) {
  const target = percent / 100;
  for (const shock of [-35, 0, 50]) {
    const rows = context.simulate(shock, target);
    assert.equal(rows.length, 72);
    assert(rows.every(row => Object.values(row).every(Number.isFinite)));
    // Once the initial calibration data expires, reconstruct each interval from prior observations.
    for (let i = 48; i < rows.length; i++) {
      const errors = rows.slice(i - 48, i)
        .map(row => Math.abs(row.actual - row.forecast))
        .sort((a, b) => a - b);
      const rank = Math.ceil(49 * percent / 100);
      assert.equal(rows[i].rolling, errors[rank - 1], JSON.stringify({percent, shock, hour: i + 1}));
    }
  }
}
console.log('Gridloom numerical checks passed');
