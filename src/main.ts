import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {shoreline} from './coast'
import {views} from './views'
import {load,moving,parts,luminous,release} from './assets'
import {Walk,H,type Block} from './walk'
import {setupUi,el,notify,input,touch} from './ui'
import {contact} from './ambient'
import blocks from './blocks.json'

const params=new URLSearchParams(location.search)
const targets:Record<string,[string,number,number,number,number]>={
  entry:['入户门',0,0,-8,2.02],salon:['海景推拉门',0,0,8,2.02],
  terrace:['茶厅露台门',8.75,0,8,1.51],balcony:['阳台门',8.75,H,8,1.51],
  casement:['衣帽间侧窗',13,H,-3.625,0],
  curtain:['主卧窗帘',8.85,H,7.72,0]
}
const labels=['低','中','高']
const first=params.get('view')||'bay'
const walk=new Walk(blocks as Block[])
const limit=T.MathUtils.clamp
const getPref=()=>{try{return Number(localStorage.getItem('sakura-bay.quality')??-1)}catch{return -1}}
const clicks=new T.Raycaster()
async function start(){
 const renderer=new T.WebGLRenderer({canvas:el('view'),antialias:!touch,powerPreference:'high-performance'})
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,1,.042,500)
 renderer.toneMapping=T.ACESFilmicToneMapping
 renderer.toneMappingExposure=.89
 renderer.shadowMap.enabled=true
 renderer.shadowMap.autoUpdate=false
 renderer.shadowMap.type=T.PCFShadowMap
 const generator=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
 scene.environment=generator.fromScene(room,.04).texture
 room.dispose()
 generator.dispose()
 const sea=shoreline(scene)
 const sun=new T.DirectionalLight(0xffd0a4,3.15)
 sun.position.set(18,12,28)
 sun.castShadow=true
 Object.assign(sun.shadow.camera,{left:-22,right:22,top:19,bottom:-19,near:.1,far:76})
 sun.shadow.normalBias=.014
 sun.shadow.bias=-.00012
 sun.shadow.radius=2
 const sky=new T.HemisphereLight(0xfff5ea,0xffcca0,.78)
 scene.add(sun,sky)
 const lamps=[[9.28,6.99,4.38],[10,7.05,-1.73],[9,2.74,-1.58],[1,4.96,4.53],[9.2,2.7,4.83],[-9,2.9,4],[-8,7.2,4],[9.1,7,-6]]
 const points=Array.from({length:4},()=>new T.PointLight(0xffd2a5,10,7.7))
 scene.add(...points)
 let fov=58,yaw=0,pitch=0,guide=0,current='',night=0,dark=false,lit=true
 let q=1,manual=getPref(),ratio=1,fps=0,displaced=false,seq=0
 let focus='',lastFrame=0,frames=0,sample=0,latest=0
 const fractions=new Map<string,number>()
 const requested=new Set<string>()
 const autoLevel=()=>touch?(navigator.hardwareConcurrency<=4||innerWidth*innerHeight<450000?0:1):2
 function resize(){
   camera.aspect=innerWidth/innerHeight
   camera.fov=Math.min(86,fov+Math.max(0,1.18-camera.aspect)*28)
   camera.updateProjectionMatrix()
   renderer.setPixelRatio(Math.min(ratio,Math.sqrt([900000,1780000,3456000][q]/(innerWidth*innerHeight))))
   renderer.setSize(innerWidth,innerHeight)
 }
 function quality(pref:number){
   manual=[-1,0,1,2].includes(pref)?pref:-1
   q=manual<0?autoLevel():manual
   try{localStorage.setItem('sakura-bay.quality',String(manual))}catch{}
   document.querySelectorAll<HTMLButtonElement>('[data-q]').forEach(b=>b.classList.toggle('chosen',Number(b.dataset.q)===manual))
   ratio=Math.min(devicePixelRatio,[1,1.4,2][q])
   resize()
   sea.quality(q)
   const size=[1024,1536,3072][q]
   sun.shadow.map?.dispose()
   sun.shadow.map=null
   sun.shadow.mapSize.set(size,size)
   renderer.shadowMap.needsUpdate=true
 }
 const title=setupUi(go,quality)
 quality(manual)
 addEventListener('resize',resize)
 let loadingInitial=true
 const inflight=new Set<string>()
 async function ensure(name:string){
   if(parts.has(name))return
   inflight.add(name)
   try{await load(scene,name);renderer.shadowMap.needsUpdate=true;latest=-500}
   finally{inflight.delete(name)}
 }
 const cooldown=new Map<string,number>()
 function nearby(){
   const {x,y,z}=walk.pos
   const near={
     salon:Math.abs(x)<8&&z<14,
     bath:y>2.2&&x>3&&z<-.5,
     west:y<2&&x<-1&&z<10,
     studio:y>2&&x<.7,
     botany:Math.abs(x)>12||z>6||z< -7,
     bedroom:y>2&&x>1.5&&z> -3.6,
     wardrobe:y>1.7&&x>1.2&&z<4,
     kitchen:y<2&&x>2&&z<4,
     tea:y<2&&x>2&&z>-.9&&z<12
   }
   const now=performance.now()
   for(const [id,active] of Object.entries(near)){
      if(active&&!parts.has(id)&&!inflight.has(id)&&now>(cooldown.get(id)||0)){
         ensure(id).catch(()=>{
           cooldown.set(id,performance.now()+20000)
           notify('部分陈设加载失败，请重新选择该空间。')
         })
      }
      const g=parts.get(id)
      if(!g)continue
      const visible=active||views[current]?.[1]===id&&!displaced
      if(g.visible!==visible)renderer.shadowMap.needsUpdate=true
      g.visible=visible
      if(visible)g.userData.used=now
      if((touch||q===0)&&!visible&&now-(g.userData.used||0)>14000)release(scene,id)
   }
   parts.get('far')?.traverse(mesh=>{
     if(mesh.userData.distant)mesh.visible=!parts.get(mesh.userData.distant)?.visible
   })
 }
 async function go(key:string){
   if(!Object.hasOwn(views,key))key='bay'
   const ticket=++seq
   const [,zone,x,z,l,tx,ty,tz,f]=views[key]
   if(!parts.has(zone)&&!loadingInitial)notify('正在准备'+views[key][0]+'…',15000)
   try{await ensure(zone)}
   catch(e){
     if(loadingInitial)throw e
     notify('未能载入这个房间，请检查连接后再试。')
     return
   }
   if(seq!==ticket)return
   el('notice').hidden=true
   current=key
   displaced=false
   guide=0
   fov=f
   walk.place(x,z,l)
   const a=innerWidth/innerHeight
   if(key==='bay'&&a<1)walk.place(7.1,27.86)
   yaw=Math.atan2(tx-walk.pos.x,walk.pos.z-tz)
   pitch=Math.atan2(ty-l*H-1.58,Math.hypot(tx-walk.pos.x,tz-walk.pos.z))
   resize();title(key);nearby()
   renderer.shadowMap.needsUpdate=true
 }
 el('moon').onclick=()=>{dark=!dark;el('moon').classList.toggle('on',dark)}
 el('bulb').classList.add('on')
 el('bulb').onclick=()=>{lit=!lit;el('bulb').classList.toggle('on',lit)}
 function toggle(id:string){
   if(id==='up'||id==='down'){
     guide=id==='up'?1:-1
     return
   }
   const t=targets[id]
   if(!t)return
   if(requested.has(id)){
     if(id!=='curtain'&&id!=='casement'&&Math.abs(walk.pos.z-t[3])<.37&&Math.abs(walk.pos.x-t[1])<t[4]/2+.23){
       notify('请先离开门口再关门。');return
     }
     requested.delete(id)
   }else {
     if(id==='balcony')requested.delete('curtain')
     if(id==='curtain'&&requested.has('balcony')){
        if(Math.abs(walk.pos.z-8)<.4){notify('请先离开门口再合上窗帘。');return}
        requested.delete('balcony')
     }
     requested.add(id)
   }
 }
 function interact(dt:number){
   const {x,y,z}=walk.pos
   const d=(xx:number,yy:number,zz:number)=>Math.hypot(x-xx,y-yy,z-zz)
   let closest=2.22
   focus=''
   for(const [key,[,tx,ty,tz,distance]] of Object.entries(targets)){
     const delta=d(tx,ty,tz)
     if(delta<closest&&key!=='curtain'){closest=delta;focus=key}
     if(key==='curtain'&&d(7.22,H,7.55)<2.07&&x<8.15&&z<8)focus=key
     const prev=fractions.get(key)||0
     const a=limit(prev+(requested.has(key)?1:-1)*dt*1.31,0,1)
     if(a===prev)continue
     fractions.set(key,a)
     if(a>.87)walk.open.add(key)
     else walk.open.delete(key)
     const eased=a*a*(3-2*a)
     for(const id of key==='curtain'?['curtainL','curtainR']:[key]){
       for(const {mesh,home} of moving.get(id)||[]){
         if(key==='curtain'){
           if(mesh.morphTargetInfluences)mesh.morphTargetInfluences[0]=eased
         }else if(key==='casement')mesh.position.z=home.z+1.755*eased
         else mesh.position.x=home.x+distance*eased
       }
     }
     renderer.shadowMap.needsUpdate=true
   }
   if(!guide&&walk.angle===null){
     if(z<=1.65&&z>-.53&&Math.abs(x+.68)<.47&&y===0)focus='up'
     if(x>=-2.4&&x<-.69&&z>-.56&&z<.406&&y===H)focus='down'
   }
   const b=el('action')
   b.hidden=!focus
   if(focus){
     const text=focus==='up'?'沿旋梯上楼':focus==='down'?'沿旋梯下楼':focus==='curtain'?(requested.has(focus)?'拉开窗帘':'合上窗帘'):(requested.has(focus)?'关闭':'打开')+targets[focus][0]
     if(b.textContent!==text)b.textContent=text
   }
 }
 el('action').onclick=()=>toggle(focus)
 const {keys,joy}=input((x,y)=>{
   yaw+=x*.004;pitch=limit(pitch+y*.0038,-1.36,1.36)
 },(x,y)=>{
   clicks.setFromCamera(new T.Vector2(x/innerWidth*2-1,1-y/innerHeight*2),camera)
   const picked=clicks.intersectObjects(scene.children,true).find(h=>h.distance<5.6&&h.object.visible&&h.object.parent?.visible&&h.object instanceof T.Mesh&&h.object.userData.action!==undefined)
   const id=picked?.object.userData.action
   if(id)toggle(id.startsWith('curtain')?'curtain':id)
 })
 function controls(dt:number){
   const k=(key:string)=>Number(keys.has(key))
   const u=k('KeyD')-k('KeyA')+joy.x,v=k('KeyW')-k('KeyS')-joy.y
   const speed=(keys.has('ShiftLeft')?4.75:2.38)*dt/Math.max(1,Math.hypot(u,v))
   if(u||v){
     guide=0;displaced=true
     walk.shift((u*Math.cos(yaw)+v*Math.sin(yaw))*speed,(u*Math.sin(yaw)-v*Math.cos(yaw))*speed)
   }
   if(guide){
     const sign=guide,done=walk.follow(guide,dt)
     yaw=Math.PI+(walk.angle??(guide>0?1.5*Math.PI:0))+(guide<0?Math.PI:0)
     pitch=guide>0?.06:-.49
     if(done){guide=0;pitch=0;current=sign>0?'gallery':'stair';title(current)}
   }
   yaw+=(k('ArrowRight')-k('ArrowLeft'))*1.55*dt
   pitch=limit(pitch+(k('ArrowUp')-k('ArrowDown'))*dt,-1.36,1.36)
   camera.position.set(walk.pos.x,walk.pos.y+1.58,walk.pos.z)
   camera.rotation.set(pitch,-yaw,0,'YXZ')
 }
 function lighting(dt:number){
   night=T.MathUtils.damp(night,Number(dark),4,dt)
   sea.uniforms.night.value=night
   sun.intensity=3.42-night*3.26
   sky.intensity=.77-.56*night
   scene.environmentIntensity=.39-night*.28
   sky.color.set(0xfff2e1).lerp(new T.Color(0x8eb4ff),night)
   for(const m of luminous)m.emissiveIntensity=lit?(1.47+night*.77):0
   const {x,y,z}=walk.pos
   const nearest=lamps.map(([a,b,c])=>({a,b,c,d:Math.hypot(x-a,y+1.55-b,z-c)})).sort((a,b)=>a.d-b.d)
   points.forEach((light,i)=>{
     const {a,b,c}=nearest[i]
     light.position.set(a,b,c)
     light.intensity=lit?8.5+night*7:0
   })
 }
 function animate(t:number){
   const dt=Math.min(.065,(t-lastFrame)*.001)
   lastFrame=t
   if(document.hidden)return
   if(t-latest>340){latest=t;nearby()}
   sea.uniforms.clockTime.value=t*.001
   controls(dt)
   interact(dt)
   lighting(dt)
   renderer.render(scene,camera)
   frames++
   if(t-sample>1800){
     fps=frames*1000/(t-sample)
     if(sample&&!inflight.size){
       const next=manual>=0?ratio:limit(ratio+(fps<30?-.14:fps>52?.06:0),.65,Math.min(devicePixelRatio,[1,1.4,2][q]))
       if(next!==ratio){ratio=next;resize()}
     }
     el('measure').textContent=labels[q]+'画质　'+renderer.domElement.width+' × '+renderer.domElement.height+'　'+Math.round(fps)+' FPS'
     sample=t;frames=0
   }
 }
 el('view').addEventListener('webglcontextlost',e=>{e.preventDefault();notify('图形资源暂时不足，正在尝试恢复。',9000)})
 el('view').addEventListener('webglcontextrestored',()=>{quality(0);notify('已恢复至低画质。')})
 await Promise.all(['shell','coast','far',views[first]?.[1]||'coast'].map(ensure))
 await go(first)
 if(params.get('clean')==='1')el('hud').hidden=true
 contact(scene,walk.obstacles)
 animate(performance.now())
 el('loader').remove()
 loadingInitial=false
 renderer.setAnimationLoop(animate)
 if(params.has('test'))Object.assign(window,{tourState:()=>({key:current,pos:walk.pos,angle:walk.angle,guide,focus,open:[...walk.open],night,lit,quality:q,fps,loading:[...inflight],zones:[...parts.keys()],calls:renderer.info.render.calls,triangles:renderer.info.render.triangles})})
}
start().catch(e=>{
 console.error(e)
 el('progress').innerHTML='暂时无法载入场景，请检查网络与 WebGL 2 支持。<br>微信中可点右上角 ··· 选择在浏览器打开。<br><button style="margin:auto" onclick="location.reload()">重新载入</button>'
})
