import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,existsSync} from 'node:fs'
import {views} from '../src/views.ts'
test('all published GLBs include Meshopt data and all requested maps exist',()=>{
 const animations=new Set()
 for(const name of new Set([...Object.values(views).map(v=>v[1]),'botany','far'])){
    const buf=readFileSync('public/estate/'+name+'.glb')
    assert.equal(buf.subarray(0,4).toString(),'glTF')
    assert.equal(buf.readUInt32LE(8),buf.length)
    const json=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)))
    assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'))
    for(const n of json.nodes){
      if(n.extras?.action)animations.add(n.extras.action)
      if(n.extras?.tex)assert.ok(existsSync('public/estate/'+n.extras.tex+'.webp'))
    }
 }
 for(const name of ['entry','salon','terrace','balcony','casement','curtainL','curtainR'])assert.ok(animations.has(name),name)
})
