import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync,writeFileSync} from 'node:fs'
const browser=await chromium.launch({channel:'chrome',headless:true})
const p=await browser.newPage({viewport:{width:1200,height:780}})
const remote=process.env.BAY_URL||'http://127.0.0.1:5197/sakura-bay-residence/'
const dest=process.env.BAY_OUT||'work'
mkdirSync(dest,{recursive:true})
const report={base:remote}
async function go(id){
 await p.goto(remote+'?test=1&view='+id,{timeout:65000,waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.tourState&&!window.tourState().loading.length,null,{timeout:60000})
}
async function press(key,axis,dir,value){
 await p.keyboard.down(key)
 try{await p.waitForFunction(([axis,dir,value])=>dir*window.tourState().pos[axis]>=dir*value,[axis,dir,value],{timeout:6000})}
 finally{await p.keyboard.up(key)}
}
const state=()=>p.evaluate(()=>window.tourState())
async function flip(id){
 const s=await state();console.log(s.pos,s.focus);assert.equal(s.focus,id)
 await p.click('#action')
 await p.waitForFunction(k=>window.tourState().open.includes(k),id,{timeout:4000})
 await p.waitForTimeout(350)
 report[id]=true
}
try{
 await go('bedroom')
 await press('w','x',1,8.58)
 await p.mouse.move(480,380);await p.mouse.down();await p.mouse.move(788,380);await p.mouse.up()
 await press('w','z',1,6.84)
 await press('d','x',-1,7.5)
 await flip('curtain')
 await p.screenshot({path:dest+'/curtain.jpg'})
 await p.click('#action');await p.waitForTimeout(930)
 await press('a','x',1,8.66)
 await flip('balcony')
 await press('w','z',1,8.68)
 report.balconyWalk=(await state()).pos
 await go('wardrobe')
 await press('w','x',1,8.368)
 await press('a','z',-1,-2.86)
 await press('w','x',1,11.37)
 await flip('casement')
 await go('salon')
 await p.mouse.move(640,370);await p.mouse.down();await p.mouse.move(822,370);await p.mouse.up()
 await press('a','x',-1,1.18)
 await flip('salon')
 writeFileSync(dest+'/openings.json',JSON.stringify(report,null,2)+'\n')
 console.log('verified',report)
}finally{console.log('last',await state());await browser.close()}
