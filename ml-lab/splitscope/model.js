// SplitScope: a deterministic synthetic experiment. All distances use scaled sensor units.
function run(seed=42, jitter=4) {
  let state=seed>>>0
  const rand=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296)
  const shuffle=arr=>{
    for(let i=arr.length-1;i>0;i--){
      const j=Math.floor(rand()*(i+1))
      ;[arr[i],arr[j]]=[arr[j],arr[i]]
    }
    return arr
  }
  const labels=shuffle(Array.from({length:100},(_,i)=>i%2))
  const held=new Set([0,1].flatMap(y=>shuffle(labels.flatMap((a,i)=>a===y?[i]:[])).slice(0,10)))
  const rows=[]
  for(let motor=0;motor<100;motor++){
    const y=labels[motor]
    const base=Array.from({length:4},()=>rand())
    base[0]+=y*0.25
    const test=Math.floor(rand()*5)
    for(let j=0;j<5;j++){
      const x=base.map(v=>v+(rand()-.5)*jitter/50)
      rows.push({motor,y,x,id:rows.length,sample:j,rowTest:j===test,groupTest:held.has(motor)})
    }
  }
  function evaluate(key){
    const train=rows.filter(r=>!r[key]),test=rows.filter(r=>r[key])
    const groups=new Set(train.map(r=>r.motor))
    const overlap=new Set(test.filter(r=>groups.has(r.motor)).map(r=>r.motor)).size
    const predictions=test.map(t=>{
      let dist=Infinity,nearest
      for(const r of train){
        let d=0
        for(let i=0;i<4;i++)d+=(t.x[i]-r.x[i])**2
        if(d<dist){nearest=r;dist=d}
      }
      return {id:t.id,motor:t.motor,nearest:nearest.id,source:nearest.motor,pred:nearest.y,actual:t.y,correct:nearest.y===t.y}
    })
    return {hits:predictions.filter(p=>p.correct).length,overlap,predictions}
  }
  return {rows,reading:evaluate('rowTest'),motor:evaluate('groupTest')}
}
if(typeof module!=='undefined')module.exports=run
