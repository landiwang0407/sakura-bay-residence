import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Walk,H} from '../src/walk.ts'
const blocks=JSON.parse(readFileSync('src/blocks.json'))
test('Courtyard → hall → 25 steps → gallery → wardrobe → bedroom → return',()=>{
 const w=new Walk(blocks)
 w.place(0,-10)
 w.shift(0,2.5);assert.ok(w.pos.z<-8)
 w.open.add('entry');w.shift(0,-10-w.pos.z)
 w.shift(0,7.8);assert.ok(Math.abs(w.pos.z+2.2)<.01)
 w.shift(-.68,0);w.shift(0,3.2)
 const climb=dir=>{
    let done=false
    for(let i=0;i<480&&!done;i++)done=w.follow(dir,1/60)
    assert.ok(done,'stair end')
 }
 climb(1);assert.equal(w.pos.y,H)
 const landing={...w.pos}
 w.shift(.98,0);w.shift(0,-1.9-w.pos.z);w.shift(10.65,0)
 assert.ok(Math.abs(w.pos.x-9.275)<.08,JSON.stringify(w.pos))
 w.shift(0,4.15);assert.ok(w.pos.z>2.2)
 w.shift(0,-4.15);w.shift(-10.65,0)
 w.shift(0,landing.z-w.pos.z);w.shift(-.98,0)
 climb(-1);assert.equal(w.pos.y,0)
})
test('front door, pool and void are solid',()=>{
 const w=new Walk(blocks)
 w.place(0,7);w.shift(0,3);assert.ok(w.pos.z<8)
 w.open.add('salon');w.shift(0,10);assert.ok(w.pos.z<11.55&&w.pos.z>10)
 w.place(1,-2,1);w.shift(0,8);assert.ok(w.pos.z<-.85)
})
import {views} from '../src/views.ts'
test('all viewpoints are walkable and collision-free',()=>{
 const w=new Walk(blocks)
 for(const [id,[,,x,z,l]] of Object.entries(views)){
   assert.ok(w.safe(x,z,l),id)
   w.place(x,z,l)
   w.shift(.03,0)
   assert.ok(w.pos.x>x,id)
 }
})
test('a manually steered staircase is continuous in both directions',()=>{
 const w=new Walk(blocks)
 w.place(-.68,1.59)
 w.shift(0,.11)
 for(let i=0;i<650&&w.angle!==null;i++){
   const y=w.pos.y
   w.shift(-Math.sin(w.angle)*.018,Math.cos(w.angle)*.018)
   assert.ok(w.pos.y>y&&w.pos.y-y<.019)
 }
 assert.equal(w.pos.y,H)
 w.shift(-.08,0)
 for(let i=0;i<650&&w.angle!==null;i++)w.shift(Math.sin(w.angle)*.018,-Math.cos(w.angle)*.018)
 assert.equal(w.pos.y,0)
})
