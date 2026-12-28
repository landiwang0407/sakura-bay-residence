import {views} from './views'
import {waves} from './audio'
import './style.css'

const paths={
 compass:'M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20 M16.7 7.3 14 14l-6.7 2.7L10 10Z',
 tune:'M3 7h5m4 0h9M3 17h10m4 0h4M10 4.7a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 1 1 0-4.6M15 14.7a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 1 1 0-4.6',
 moon:'M20.9 13A9 9 0 0 1 11 3a9 9 0 1 0 9.9 10Z',
 sound:'M4 10v4m4-8v12m4-15v18m4-14v10m4-8v6',
 expand:'M3 9V4h6m6 0h6v5m0 6v5h-6m-6 0H3v-5',
 close:'M5 5l14 14M5 19 19 5',
 right:'M9 6l6 6-6 6', left:'M15 6l-6 6 6 6',
 bulb:'M9 17c0-3-4-3-4-8a7 7 0 1 1 14 0c0 5-4 5-4 8H9Zm0 3h6m-5 2h4',
}
const icon=(id:keyof typeof paths)=>`<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[id]}"/></svg>`
export const el=(id:string)=>document.getElementById(id)!
const button=(id:keyof typeof paths,title:string)=>`<button id="${id}" aria-label="${title}" title="${title}">${icon(id)}</button>`
export const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0
export function setupUi(travel:(k:string)=>void,quality:(i:number)=>void){
 const keys=Object.keys(views)
 const blossom=`<svg class="flower" viewBox="-24 -24 48 48" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.35">${Array.from({length:5},(_,i)=>`<path transform="rotate(${72*i})" d="M0 -3 Q-11 -11 -3 -21 L0 -18 L3 -21 Q11 -11 0 -3Z"/>`).join('')}<circle r="2"/></svg>`
 document.body.insertAdjacentHTML('beforeend',`<main id="hud">
 <header>${blossom}<div>樱屿 · 海岸私邸<small>SAKURA BAY RESIDENCE</small></div></header>
 <aside>${button('moon','昼夜切换')}${button('bulb','室内灯')}${button('sound','海浪声')}${button('expand','全屏')}${button('tune','画质与操作')}</aside>
 <div id="tagline">一半是海，一半是我们。</div>
 <div id="dock">${button('left','上一个空间')}<button id="compass">${icon('compass')}<span id="where">海岸私邸</span><em>选景</em></button>${button('right','下一个空间')}</div>
 <div id="hint">${touch?'左侧摇杆行走 · 拖动画面环顾':'W A S D 行走　·　拖动环顾　·　E 互动　·　H 隐藏'}</div>
 <button id="action" hidden></button><div id="stick"><i></i></div>
 <section id="menu" hidden><button class="x" aria-label="关闭">${icon('close')}</button>
 <small>THE RESIDENCE　 /　 R01</small><h2>去哪里看看</h2>
 <nav>${keys.map((key,i)=>`<button data-view="${key}"><em>${String(i+1).padStart(2,'0')}</em>${views[key][0]}</button>`).join('')}</nav>
 </section>
 <section id="settings" hidden><button class="x" aria-label="关闭">${icon('close')}</button><small>SAKURA BAY　 /　 R01</small><h2>漫游设置</h2>
 <div id="qualities">${['自动','低','中','高'].map((q,i)=>`<button data-q="${i-1}">${q}</button>`).join('')}</div>
 <p id="measure"></p>
 <p>${touch?'左下摇杆行走，单指滑动环顾。':'WASD 行走，按住 Shift 快走。拖动或方向键环顾，E 互动，H 隐藏界面。'}点底部地名换房间。靠近门窗或楼梯时，点出现的按钮即可操作。</p>
 <p>画质保存在本机。刷新后恢复日间和初始陈设。</p>
 <p class="wechat">若微信里画面异常，请点右上角 ···，选择在浏览器打开。</p></section></main>
 <div id="notice" role="status" hidden></div>`)
 if(touch)document.body.classList.add('touch')
 const panel=(id='')=>{for(const k of ['menu','settings'])el(k).hidden=k!==id||!el(k).hidden}
 el('compass').onclick=()=>panel('menu')
 el('tune').onclick=()=>panel('settings')
 document.querySelectorAll<HTMLButtonElement>('.x').forEach(b=>b.onclick=()=>panel())
 document.querySelectorAll<HTMLButtonElement>('[data-view]').forEach(b=>b.onclick=()=>{panel();travel(b.dataset.view!)})
 document.querySelectorAll<HTMLButtonElement>('[data-q]').forEach(b=>b.onclick=()=>quality(Number(b.dataset.q)))
 addEventListener('keydown',e=>{
   if(e.code==='Escape')panel()
   if(e.code==='KeyH')el('hud').hidden=!el('hud').hidden
   if(e.code==='KeyE'&&!el('action').hidden)el('action').click()
   if(e.code==='KeyM')el('sound').click()
   if(e.code==='KeyN')el('moon').click()
   if(e.code==='KeyG')panel('menu')
   if(/^Digit[1-9]$/.test(e.code))travel(keys[Number(e.code.slice(-1))-1])
 })
 el('view').addEventListener('pointerdown',()=>panel())
 el('sound').onclick=async()=>{try{el('sound').classList.toggle('on',await waves())}catch{notify('当前浏览器暂时无法播放环境声')}}
 if(!document.fullscreenEnabled)el('expand').hidden=true
 el('expand').onclick=async()=>{try{
   if(document.fullscreenElement)await document.exitFullscreen()
   else await document.documentElement.requestFullscreen()
 }catch{notify('当前浏览器未允许全屏')}}
 setTimeout(()=>el('hint').classList.add('fade'),8700)
 return (name:string)=>{
   const i=keys.indexOf(name)
   el('tagline').hidden=name!=='bay'
   el('where').textContent=views[name][0]
   document.querySelectorAll<HTMLButtonElement>('[data-view]').forEach(b=>b.classList.toggle('chosen',b.dataset.view===name))
   el('left').onclick=()=>travel(keys[(i+keys.length-1)%keys.length])
   el('right').onclick=()=>travel(keys[(i+1)%keys.length])
 }
}
let timeout=0
export function notify(msg:string,delay=3000){
 el('notice').textContent=msg
 el('notice').hidden=false
 clearTimeout(timeout)
 timeout=window.setTimeout(()=>el('notice').hidden=true,delay)
}
export function input(look:(x:number,y:number)=>void,tap:(x:number,y:number)=>void) {
 const keys=new Set<string>()
 const joy={x:0,y:0}
 let cursor:number|null=null,stickId:number|null=null,x=0,y=0,delta=0
 const canvas=el('view'),stick=el('stick'),knob=stick.firstChild as HTMLElement
 addEventListener('keydown',e=>keys.add(e.code))
 addEventListener('keyup',e=>keys.delete(e.code))
 const release=()=>{stickId=null;joy.x=joy.y=0;knob.style.transform=''}
 addEventListener('blur',()=>{keys.clear();release();cursor=null})
 canvas.onpointerdown=e=>{if(cursor!==null)return;canvas.setPointerCapture(e.pointerId);cursor=e.pointerId;x=e.clientX;y=e.clientY;delta=0}
 canvas.onpointermove=e=>{
   if(cursor!==e.pointerId)return
   const dx=e.clientX-x,dy=e.clientY-y
   delta+=Math.abs(dx)+Math.abs(dy);look(dx,dy)
   x=e.clientX;y=e.clientY
 }
 canvas.onpointerup=e=>{if(cursor===e.pointerId){cursor=null;if(delta<6)tap(x,y)}}
 canvas.onpointercancel=()=>{cursor=null}
 stick.onpointerdown=e=>{stickId=e.pointerId;stick.setPointerCapture(stickId);drag(e)}
 function drag(e:PointerEvent) {
   if(e.pointerId!==stickId)return
   const box=stick.getBoundingClientRect(),r=box.width/2
   const x=e.clientX-box.x-r,y=e.clientY-box.y-r,m=Math.max(r*.65,Math.hypot(x,y))
   joy.x=x/m;joy.y=y/m
   knob.style.transform='translate('+joy.x*r*.59+'px,'+joy.y*r*.59+'px)'
 }
 stick.onpointermove=drag;stick.onpointerup=stick.onpointercancel=release
 return {keys,joy}
}
