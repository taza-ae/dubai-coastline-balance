(()=>{
'use strict';
const id=x=>document.getElementById(x),num=x=>x.toLocaleString('en-US'),signed=x=>(x<0?'−':x>0?'+':'')+num(Math.abs(x));
const atlas=JSON.parse(id('spans').textContent),raw=JSON.parse(id('facts').textContent);
const area=id('area'),grid=id('grid'),mode=id('mode'),canvas=id('coast'),ctx=canvas.getContext('2d');
const opts=Array.from(area.options,o=>o.value);
const key=x=>opts.indexOf(x)-2, name=()=>area.selectedOptions[0].textContent;
function select(){return raw.areas.find(r=>r.grid_m===grid.value && r.area===area.value)}
function choose(s,k){
 if([...s.options].some(o=>o.value===k))s.value=k;
}
function decode(d){
 if(d.view)return;
 const x=atob(d.span),b=new Uint8Array(x.length);
 for(let j=0;j<b.length;j++)b[j]=x.charCodeAt(j);
 d.view=new DataView(b.buffer);
}
const colors=[
 [41,76,92],[92,235,224],[255,148,92],[9,39,53],
 [54,72,80],[50,71,84],[33,45,53],[33,45,53],
 [255,255,255]];
function draw(){
 const d=atlas[grid.value],i=key(area.value);
 decode(d);
 let [x0,y0,x1,y1]=d.extents[Math.max(i,0)];
 // Uniform cell scale in both directions, with extra context around each individual zone.
 const full=i<=0;
 const size=full?Math.max(d.w,d.h):Math.ceil(Math.max(x1-x0,y1-y0)*1.18);
 const sw=full?d.w:size,sh=full?d.h:size;
 if(!full){x0=Math.max(0,Math.min(d.w-sw,Math.floor((x0+x1-sw)/2)));y0=Math.max(0,Math.min(d.h-sh,Math.floor((y0+y1-sh)/2)))}
 const w=1180,h=Math.round(sh*w/sw),s=w/sw;
 canvas.width=w;canvas.height=h;
 const state=new Uint8Array(w*h),v=d.view,m=mode.value,delta=m==='change';
 let y=0,prev=0;
 for(let k=0;k<v.byteLength;k+=3){
  const x=v.getUint16(k,true),c=v.getUint8(k+2),zone=c>>2,t=c&3;
  if(y>=y0&&y<y0+sh&&prev<x0+sw&&x>x0){
   const inArea=i===-2 || (i===-1?zone!==0:i===zone);
   const changed=delta&&inArea&&(t===1||t===2);
   const val=changed?t:((m==='2024'?t>>1:t&1)*3+(inArea?0:4));
   const left=Math.floor(Math.max(0,prev-x0)*s);
   const right=Math.min(w,Math.ceil((x-x0)*s));
   const bottom=Math.min(h,Math.ceil((y+1-y0)*s));
   for(let row=Math.floor((y-y0)*s);row<bottom;row++){
    for(let j=row*w+left,last=row*w+right;j<last;j++){
     const p=state[j];
     if(p===8)continue;
     if(p===1||p===2){if(changed&&p!==val)state[j]=8}
     else state[j]=val;
    }
   }
  }
  prev=x;if(x===d.w){prev=0;y++}
 }
 const im=ctx.createImageData(w,h);
 for(let j=0,k=0;j<state.length;j++,k+=4){
  const rgb=colors[state[j]];im.data[k]=rgb[0];im.data[k+1]=rgb[1];im.data[k+2]=rgb[2];im.data[k+3]=255;
 }
 ctx.putImageData(im,0,0);
 let metres=[10000,5000,2000,1000,500,200,100].find(n=>n<sw*d.size*.28)||50;
 id('scale-line').style.width=(metres*100/(sw*d.size))+'%';
 id('scale-text').textContent=metres>=1000?metres/1000+' km':metres+' m';
 id('map-hint').textContent=delta?'The background is the 2026 map. Dark blue marks the sea. White means changes in both directions share one map pixel.':m+' map. The counts compare 2024 with 2026 in both single-year views.';
 id('legend-diff').hidden=!delta;id('legend-mask').hidden=delta;
 id('context').hidden=i===-2;
 const r=select();
 canvas.setAttribute('aria-label',name()+', '+d.size+' m. '+(delta?
  num(+r.sea_to_nonsea)+' sea to non-sea cells and '+num(+r.nonsea_to_sea)+' in the opposite direction.':
  m+' classification. '+num(+r['nonsea_'+m])+' cells classed as non-sea.'));
}
function paint(share){
 const r=select(),p=+r.sea_to_nonsea,n=+r.nonsea_to_sea,top=Math.max(1,p,n);
 id('display-name').textContent=name();
 id('gain').textContent=num(p);id('loss').textContent=num(n);
 id('gain-bar').style.width=100*p/top+'%';id('loss-bar').style.width=100*n/top+'%';
 id('different').textContent=num(p+n);
 id('difference').textContent=signed(p-n);
 id('sq').textContent=(p-n>0?'+':'')+r.difference_km2.replace('-','−')+' km²';
 id('a24').textContent=num(+r.nonsea_2024);id('a26').textContent=num(+r.nonsea_2026);
 id('mesh').textContent=grid.value==='10'?'Sentinel-2 with Landsat fallback':'Landsat';
 id('scale-note').textContent='Each cell covers '+num(grid.value*grid.value)+' m².';
 id('map-title').textContent=(mode.value==='change'?'Change · 2024 to 2026':mode.value+' · classification');
 id('outcome').textContent=signed(p-n)+' non-sea cells. '+num(p+n)+' cells differ across the two maps.';
 draw();
 let hash='#area='+area.value+'&grid='+grid.value+'&show='+mode.value;
 id('state-link').href=hash;
 if(share)try{history.replaceState(null,'',hash)}catch(e){}
 document.querySelectorAll('[data-zone]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.zone===area.value)));
}
function showMap(){
 requestAnimationFrame(()=>id('map').scrollIntoView({block:'start',behavior:'instant'}));
}
function restore(){
 let p=new URLSearchParams(location.hash.slice(1));if(!p.has('area'))return;
 choose(area,p.get('area'));choose(grid,p.get('grid'));choose(mode,p.get('show'));paint(false);if(opts.includes(p.get('area')))showMap();
}
function pair(){
 const r=raw.pairs[+id('pair').value];
 id('dates').textContent=r.start+' and '+r.end;
 id('both').textContent=num(+r.different);id('residual').textContent=signed(+r.difference);
 id('rates').textContent=num(+r.sea_to_nonsea)+' left the sea class and '+num(+r.nonsea_to_sea)+' entered it.';
}
function windowTest(){
 let r=raw.windows.find(t=>t.grid_m===id('s-grid').value && t.window_cells===id('window').value);
 id('screen-total').textContent=num(+r.different);
 id('screen-net').textContent=signed(+r.difference);
 id('screen-note').textContent='Each square is '+r.window_width_m+' m wide. '+num(+r.sea_to_nonsea)+' centres went from sea to non-sea and '+num(+r.nonsea_to_sea)+' went the other way.';
}
for(let s of [area,grid,mode])s.addEventListener('change',()=>paint(true));
document.querySelectorAll('[data-zone]').forEach(b=>b.addEventListener('click',()=>{
 choose(area,b.dataset.zone);mode.value='change';paint(true);if(window.innerWidth<=875)showMap();
}));
id('pair').onchange=pair;
id('s-grid').onchange=id('window').onchange=windowTest;
window.addEventListener('hashchange',restore);
paint(false);restore();pair();windowTest();
id('fallback').hidden=true;document.querySelectorAll('.interactive').forEach(e=>e.hidden=false);
})();
