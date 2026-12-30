// 카드 화면을 위에서 아래로 훑어 PPTX용 요소(상자·사진·도형·글줄)를 순서대로 적는다
(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>Promise.race([i.decode().catch(()=>{}),new Promise(r=>setTimeout(r,1500))])));
const card=document.querySelector('.card'),o=[],B=e=>{const b=e.getBoundingClientRect();return{x:b.left,y:b.top,w:b.width,h:b.height}};
const col=(c)=>{const m=c.match(/[\d.]+/g);if(!m)return null;return['#'+m.slice(0,3).map(n=>(+n).toString(16).padStart(2,'0')).join(''),m[3]===undefined?1:+m[3]]};
const sty=(e,f)=>{const c=getComputedStyle(e);return{size:parseFloat(c.fontSize),weight:parseInt(c.fontWeight),color:col(f?c.fill:c.color)[0],spacing:parseFloat(c.letterSpacing)||0}};
function lines(bl){let L=[],l=null,r=null;const w=document.createTreeWalker(bl,4);while(w.nextNode()){const n=w.currentNode,s=sty(n.parentElement);
 for(let i=0;i<n.length;i++){const g=document.createRange();g.setStart(n,i);g.setEnd(n,i+1);const b=g.getBoundingClientRect();if(!b.width)continue;
  if(!l||b.left<l.r-3){l={t:'text',l:b.left,r:b.right,top:b.top,bot:b.bottom,runs:[],al:getComputedStyle(bl).textAlign};L.push(l);r=null}
  if(!r||JSON.stringify(r.s)!=JSON.stringify(s)){r={x:'',s};l.runs.push(r)}r.x+=n.data[i];l.l=Math.min(l.l,b.left);l.r=Math.max(l.r,b.right);l.top=Math.min(l.top,b.top);l.bot=Math.max(l.bot,b.bottom)}}
 L.forEach(l=>{l.runs[0].x=l.runs[0].x.trimStart();l.runs.at(-1).x=l.runs.at(-1).x.trimEnd()});o.push(...L)}
for(const e of card.querySelectorAll('*')){if(e.closest('.card-frame'))continue;const c=getComputedStyle(e),s=e.closest('svg');
 if(s){const q=B(s),n=e.tagName;if(n=='svg'){o.push({t:'svg',...q});continue}if(e.closest('defs'))continue;
  const f=c.fill=='none'?null:col(c.fill),k=c.stroke=='none'?null:col(c.stroke);const p={fill:f&&[f[0],+c.fillOpacity],line:k&&[k[0],+c.strokeOpacity,parseFloat(c.strokeWidth)],dash:c.strokeDasharray!='none',arrow:e.hasAttribute('marker-end'),ox:q.x,oy:q.y};
  if(n=='text'){const b=B(e);o.push({t:'text',l:b.x,r:b.x+b.w,top:b.y,bot:b.y+b.h,al:{start:'left',middle:'center',end:'right'}[c.textAnchor],runs:[{x:e.textContent,s:sty(e,1)}]})}
  else if(n=='circle')o.push({t:'circle',cx:+e.getAttribute('cx'),cy:+e.getAttribute('cy'),rr:+e.getAttribute('r'),...p});
  else if(n=='polygon')o.push({t:'path',d:'M'+e.getAttribute('points').trim().replace(/ /g,'L').replace(/,/g,' ')+'Z',...p});
  else if(n=='path')o.push({t:'path',d:e.getAttribute('d'),...p});continue}
 const b=B(e),g=c.backgroundColor;
 if(e.tagName=='IMG'){const h=!e.classList.contains('brand-logo')&&getComputedStyle(e.parentElement).overflow=='hidden'?e.parentElement:e;o.push({t:'img',src:e.getAttribute('src'),b,c:B(h),rad:h==e?0:parseFloat(getComputedStyle(h).borderTopLeftRadius)||0,blend:c.mixBlendMode=='lighten',logo:e.classList.contains('brand-logo')})}
 else if(g!='rgba(0, 0, 0, 0)')o.push({t:'box',...b,fill:col(g)[0],rad:parseFloat(c.borderTopLeftRadius)||0,panel:e.classList.contains('panel')});
 if(parseFloat(c.borderBottomWidth)>0)o.push({t:'box',x:b.x,y:b.y+b.h-parseFloat(c.borderBottomWidth),w:b.w,h:parseFloat(c.borderBottomWidth),fill:col(c.borderBottomColor)[0],rad:0});
 if(e.matches('h1,p,.bub'))lines(e)}
const p=document.createElement('pre');p.id='out';p.textContent=JSON.stringify(o);document.body.append(p)})()
