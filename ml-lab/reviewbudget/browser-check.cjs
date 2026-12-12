const fs=require('fs'),assert=require('assert/strict'),{chromium}=require('playwright')
async function test(url){
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage(), errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.setDefaultTimeout(8000)
 await page.goto(url,{timeout:90000,waitUntil:'domcontentloaded'})
 const find=s=>page.locator(s)
 const range=async(id,v)=>find('#'+id).fill(String(v))
 const pct=x=>(x*100).toFixed(1)+'%'
 for(const [seed,k] of [[17,160],[1,50],[99,400]]){
 await range('seed',seed);await range('budget',k)
 for(const rule of ['risk','uncertain','balanced']){
 await find('[value="'+rule+'"]').check()
 const [dl]=await Promise.all([page.waitForEvent('download'),find('#export').click()])
 const [header,...lines]=fs.readFileSync(await dl.path(),'utf8').trim().split(/\r?\n/)
 assert.equal(header,'id,group,predicted_risk,uncertainty,synthetic_label,selected')
 assert.equal(lines.length,900)
 const rows=lines.map(l=>l.split(','))
 assert.equal(new Set(rows.map(r=>r[0])).size,900)
 const score=r=>rule==='uncertain'?+r[3]:+r[2]+(rule==='balanced'?{A:.04,B:-.01,C:-.03}[r[1]]:0)
 rows.sort((a,b)=>score(b)-score(a))
 rows.forEach((r,i)=>assert.equal(+r[5],+(i<k)))
 const chosen=rows.slice(0,k),hits=rr=>rr.reduce((n,r)=>n+Number(r[4]),0),tp=hits(chosen)
 assert.equal(await find('#slots').innerText(),String(k))
 assert.equal(await find('#precision').innerText(),pct(tp/k))
 assert.equal(await find('#recall').innerText(),pct(tp/hits(rows)))
 assert.deepEqual(await find('#groups b').allInnerTexts(),['A','B','C'].map(g=>pct(chosen.filter(r=>r[1]===g).length/300)))
 console.log(seed,k,rule,tp,hits(rows),pct(tp/k),pct(tp/hits(rows)))
 }}
 await find('#reshuffle').click();assert.equal(await find('#seed').inputValue(),'1')
 for(const width of [320,390,1280]){
 await page.setViewportSize({width,height:850})
 console.log(width,await page.evaluate(()=>document.documentElement.scrollWidth))
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 assert.deepEqual(errors,[]);console.log('PASS',url)
 }finally{await browser.close()}
}
test(process.argv[2]||require('url').pathToFileURL(require('path').join(__dirname,'index.html')).href).catch(e=>{console.error(e);process.exitCode=1})
