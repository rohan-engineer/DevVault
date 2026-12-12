const run=require('./model.js')
const assert=require('node:assert/strict')
let scores=[0,0]
for(let seed=1;seed<=100;seed++){
  const d=run(seed)
  for(const [k,split] of ['reading','motor'].entries()){
    const {hits,overlap,predictions}=d[split]
    const flag=k?'groupTest':'rowTest'
    const train=d.rows.filter(r=>!r[flag])
    assert.equal(train.length,400)
    assert.equal(predictions.length,100)
    assert.equal(new Set(predictions.map(p=>p.id)).size,100)
    assert.equal(predictions.reduce((s,p)=>s+p.actual,0),50)
    assert.equal(overlap,k?0:100)
    assert.equal(hits,predictions.filter(p=>p.pred===p.actual).length)
    scores[k]+=hits
    for(const p of predictions){
      const a=d.rows[p.id],b=d.rows[p.nearest]
      assert(a[flag]&&!b[flag])
      assert.equal(b.y,p.pred)
      assert.equal(a.y,p.actual)
      if(k)assert.notEqual(a.motor,b.motor)
      if(seed===42){
        const distance=r=>Math.hypot(...r.x.map((v,i)=>v-a.x[i]))
        assert.equal(distance(b),Math.min(...train.map(distance)))
      }
    }
  }
}
assert.deepEqual(run(),run(42))
assert.deepEqual([run().reading.hits,run().motor.hits],[100,64])
assert.deepEqual(scores,[9984,5756])
assert.equal(run(42,0).reading.hits,100)
console.log('100 paired seeds passed. Mean accuracy:',scores.map(s=>s/100))