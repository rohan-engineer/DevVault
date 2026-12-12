/* Compare forecasts after a 24-hour synthetic heatwave. Run with node windows.cjs. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync(require('node:path').join(__dirname,'index.html'),'utf8')
const model={}
vm.runInNewContext(html.slice(html.indexOf('function radius('),html.indexOf('function draw(')),model)
console.log('shock_pct,window_hours,start_hour,hits_of_24,mean_width_MW')
for(const shock of [0,32]){
 const run=model.simulate(shock,.9)
 const errors=run.map(r=>Math.abs(r.actual-r.forecast))
 for(const n of [12,24,48]){
  const widths=[],hits=[]
  for(let t=48;t<72;t++){
   const prior=errors.slice(t-n,t).sort((a,b)=>a-b)
   const radius=prior[Math.ceil((n+1)*.9)-1]
   assert(Number.isFinite(radius))
   if(n===48)assert.equal(radius,run[t].rolling)
   widths.push(2*radius)
   hits.push(errors[t]<=radius)
  }
  console.log([shock,n,49,hits.filter(Boolean).length,(widths.reduce((a,b)=>a+b)/24).toFixed(1)].join(','))
 }
}
