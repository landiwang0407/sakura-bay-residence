import { chromium,webkit } from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
const base=process.env.BAY_URL||'http://127.0.0.1:5197/sakura-bay-residence/'
const out=process.env.BAY_OUT||'work/check'
mkdirSync(out,{recursive:true})
const profiles={
  desktop:{width:1500,height:950},
  phone:{width:390,height:844,touch:true,ratio:3},
  tablet:{width:1180,height:820,touch:true,ratio:2},
  android:{width:412,height:915,touch:true,ratio:2.625,ua:'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'},
  wechat:{width:393,height:852,touch:true,ratio:3,ua:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 MicroMessenger/8.0.56'},
  webkit:{width:390,height:844,touch:true,ratio:2},
  edge:{width:1366,height:768}
}
const requested=process.argv.slice(2)
const keys=requested.length?requested:['desktop','phone','tablet','android','wechat']
for(const name of keys){
 const conf=profiles[name]
 const engine=name==='webkit'?(process.env.BAY_WK?(await import(process.env.BAY_WK)).webkit:webkit):chromium
 let browser
 const report={base,name,conf,issues:[],views:{},checks:[]}
 const save=()=>writeFileSync(out+'/'+name+'.json',JSON.stringify(report,null,2)+'\n')
 try{
   browser=await engine.launch(name==='webkit'?{headless:true}:{headless:true,channel:name==='edge'?'msedge':'chrome'})
   report.engine=engine.name()
   report.version=browser.version()
   const page=await browser.newPage({viewport:{width:conf.width,height:conf.height},userAgent:conf.ua,deviceScaleFactor:conf.ratio||1,hasTouch:!!conf.touch,isMobile:!!conf.touch})
   const state=()=>page.evaluate(()=>window.tourState())
   const wait=async(fn,timeout=25000)=>page.waitForFunction(fn,null,{timeout})
   const settle=async()=>{await wait(()=>window.tourState().loading.length===0,60000);await page.waitForTimeout(640)}
   const snap=async(key)=>page.screenshot({path:out+'/'+name+'-'+key+'.jpg',type:'jpeg',quality:94,scale:'css',timeout:16000})
   const click=async selector=>conf.touch?page.tap(selector):page.click(selector)
   page.on('pageerror',e=>report.issues.push(e.message))
   page.on('console',m=>{if(m.type()==='error')report.issues.push(m.text().slice(0,360))})
   page.on('response',r=>{if(r.status()>=400)report.issues.push([r.status(),r.url().split('?')[0]])})
   const t0=performance.now()
   const res=await page.goto(base+'?test=1',{waitUntil:'domcontentloaded',timeout:90000})
   report.status=res.status()
   assert.equal(res.status(),200)
   await wait(()=>!!window.tourState,90000)
   report.initialMs=Math.round(performance.now()-t0)
   await settle()
   async function measure(key){
     const timing=await page.evaluate(async()=>{
       const t0=performance.now(),d=[]
       let last=t0
       do{
         await new Promise(requestAnimationFrame)
         const t=performance.now()
         d.push(t-last);last=t
       }while(last-t0<2100&&d.length<240)
       const gl=document.querySelector('canvas').getContext('webgl2')
       return {fps:Math.round(1000*d.length/(last-t0)*10)/10,p95ms:Math.round(d.sort((a,b)=>a-b)[Math.floor(d.length*.95)]),frames:d.length,resolution:[gl.drawingBufferWidth,gl.drawingBufferHeight],lost:gl.isContextLost()}
     })
     assert.equal(timing.lost,false)
     report.views[key]={...timing,state:await state()};save()
   }
   async function go(key){
     await click('#compass')
     await click('[data-view="'+key+'"]')
     await page.waitForFunction(key=>window.tourState()?.key===key,key,{timeout:60000})
     await settle()
   }
   await measure('bay')
   await snap('home')
   if(name==='desktop'){
     await page.keyboard.press('h')
     await snap('bay')
     await page.keyboard.press('h')
     for(const dest of ['salon','bedroom','wardrobe','kitchen','tea','bath','study','game','pet','cinema','pool','arcade']){
       await go(dest)
       await page.keyboard.press('h')
       await snap(dest)
       await page.keyboard.press('h')
       if(['salon','bedroom','wardrobe','kitchen'].includes(dest))await measure(dest)
     }
     report.checks.push('room navigation')
     await go('entry')
     await click('#action')
     await wait(()=>window.tourState().open.includes('entry'))
     await page.keyboard.down('w')
     await wait(()=>window.tourState().pos.z<-4.5&&window.tourState().pos.z>-6.6)
     await page.keyboard.up('w')
     report.checks.push('entry and walk')
     await go('stair')
     await click('#action')
     await wait(()=>window.tourState().pos.y>1.4&&window.tourState().pos.y<3.5)
     await snap('climb')
     await wait(()=>window.tourState().pos.y===4.25&&window.tourState().guide===0)
     await click('#action')
     await wait(()=>window.tourState().pos.y===0&&window.tourState().guide===0)
     report.checks.push('stair round trip')
     await go('bay')
     await click('#moon')
     await wait(()=>window.tourState().night>.98)
     await snap('night')
     await click('#bulb')
     assert.equal((await state()).lit,false)
     await click('#sound')
     await wait(()=>document.querySelector('#sound').classList.contains('on'))
     await click('#sound')
     report.checks.push('night, lighting and audio')
     await click('#tune')
     await click('[data-q="0"]')
     assert.equal((await state()).quality,0)
     await click('[data-q="2"]')
     assert.equal((await state()).quality,2)
     await click('[data-q="-1"]')
     report.checks.push('quality switch')
     await click('#settings .x')
     if(await page.evaluate(()=>document.fullscreenEnabled)){
       await click('#expand')
       await wait(()=>!!document.fullscreenElement)
       await click('#expand')
       await wait(()=>!document.fullscreenElement)
       report.checks.push('fullscreen round trip')
     }
   }else if(conf.touch){
     await go('bedroom');await measure('bedroom');await snap('bedroom')
     await go('stair')
     await click('#action')
     await wait(()=>window.tourState().pos.y===4.25&&window.tourState().guide===0)
     report.checks.push('touch navigation and stairs')
     await go('entry')
     await click('#action')
     await wait(()=>window.tourState().open.includes('entry'))
     if(engine===chromium){
       const cdp=await page.context().newCDPSession(page)
       const b=await page.locator('#stick').boundingBox()
       const x=b.x+b.width/2,y=b.y+b.height/2
       const event=(type,points)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points})
       const a={x,y:y-34,id:0}
       await event('touchStart',[a])
       await event('touchStart',[a,{x:274,y:232,id:1}])
       await event('touchMove',[a,{x:308,y:262,id:1}])
       await page.waitForTimeout(700)
       await event('touchEnd',[])
       assert.ok((await state()).pos.z>-9.68)
       report.checks.push('multitouch joystick and look')
     }
     await page.setViewportSize({width:conf.height,height:conf.width})
     await go('kitchen');await snap('rotate');await measure('kitchen')
     report.checks.push('rotate')
   }
   report.bytes=await page.evaluate(()=>performance.getEntriesByType('resource').reduce((a,b)=>a+b.transferSize,0))
   report.pass=report.issues.length===0
 }catch(e){report.error=String(e).slice(0,650);report.pass=false}
 finally{await browser?.close();save()}
 console.log(name,report.pass,report.initialMs,report.checks,report.issues,report.error)
 if(!report.pass)process.exitCode=1
}
