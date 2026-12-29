/* Taza Research. Render local graphics in Chromium, with all network assets disabled. */
const fs = require('node:fs'), path = require('node:path')
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const [out,...posters] = process.argv.slice(2)
const main = async()=>{
 const browser = await chromium.launch({headless:true, ...(process.env.CHROME_CHANNEL ? {channel: process.env.CHROME_CHANNEL}: {})})
 try {
  const errors = []
  for (const p of posters) {
   if(!['main','detail','cover'].includes(p))throw Error('Unexpected graphic')
   const social = p==='cover', height = social?630:1500
   const page = await browser.newPage({viewport:{width:1200,height},deviceScaleFactor:social?1:2})
   await page.route(/^https?:/, route => {errors.push('Unexpected network request');return route.abort()})
   page.on('pageerror',e=>errors.push(e.message))
   const file = path.join(out,p+'.svg')
   await page.goto(pathToFileURL(file).href,{waitUntil:'load'})
   await page.evaluate(()=>document.fonts.ready)
   const report = await page.evaluate(({height,social})=>{
    const problems=[]
    if(document.documentElement.tagName!=='svg'||document.querySelectorAll('.taza-mast').length!==1)throw Error('Missing SVG or masthead')
    const mast=k=>document.querySelector('[data-mast="'+k+'"]').getBBox()
    const logo=mast('logo'),label=mast('label')
    if(logo.x+logo.width>255||label.x<902||label.x+label.width>1152)problems.push('Masthead outer limits')
    for(const key of ['title','detail']){
      const b=mast(key)
      if(b.x<287||b.x+b.width>label.x-20||b.y<0||b.y+b.height>80)problems.push('Masthead '+key)
      if(social && (b.x<285||b.x+b.width>915))problems.push('Square masthead crop')
    }
    const items=[...document.querySelectorAll('text')].filter(t=>!t.closest('.taza-mast'))
    for(const [i,t] of items.entries()){
     const b=t.getBoundingClientRect()
     if(b.left<44||b.right>1156||b.top<81||b.bottom>height-1)
        problems.push([t.textContent,'outside',Math.round(b.left),Math.round(b.right)])
     if(social&&((b.left<285&&b.right>285)||(b.left<915&&b.right>915)))
        problems.push([t.textContent,'intersects central crop'])
     for(let n=0;n<i;n++){
      const other=items[n].getBoundingClientRect()
      const dx=Math.min(other.right,b.right)-Math.max(other.left,b.left)
      const dy=Math.min(other.bottom,b.bottom)-Math.max(other.top,b.top)
      if(dx>2 && dy>3)problems.push([items[n].textContent,t.textContent,'overlap',Math.round(dx),Math.round(dy)])
     }
    }
    return problems
   },{height,social})
   if (report.length) throw new Error(p+' layout check failed '+JSON.stringify(report))
   await page.screenshot({path:path.join(out,p+'.png'),scale:'device'})
   if(process.env.PREVIEW) {
    await page.setViewportSize({width:600,height:height/2})
    await page.evaluate(h=>{const s=document.documentElement;s.setAttribute('width','600');s.setAttribute('height',h)},height/2)
    await page.screenshot({path:path.join(out,p+'-preview.png'),scale:'css'})
   }
   console.log(p+' exported')
   await page.close()
  }
  if(errors.length)throw new Error(errors.join('\n'))
 } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
