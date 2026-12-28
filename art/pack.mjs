import {readFileSync as read,writeFileSync as write,existsSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {Document,NodeIO} from '@gltf-transform/core'
import {ALL_EXTENSIONS} from '@gltf-transform/extensions'
import {meshopt} from '@gltf-transform/functions'
import {MeshoptEncoder} from 'meshoptimizer'
import {Color} from 'three'

const parts=JSON.parse(read('work/scene.json'))
const palette=JSON.parse(read('art/palette.json'))
const raw=new Float32Array(read('work/v.bin').buffer.slice(0))
const faces=new Uint32Array(read('work/f.bin').buffer.slice(0))
const skip = new Uint8Array(faces.length/3)
for(const p of parts) if(p.zone==="master" || palette[p.mat][4] || p.anim) skip.fill(1,p.t,p.t+p.f)
write('work/omit.bin',skip)
const exe=process.platform==='win32'?'work/bake.exe':'work/bake'
if (!process.env.NO_BAKE) {
  if(!existsSync(exe))execFileSync('c++',['-std=c++17','-O3','art/bake.cpp','-o',exe])
  execFileSync(exe,[process.env.SAMPLES||'64'])
} else write('work/ao.bin',new Uint8Array(raw.length/8).fill(255))
const ao=read('work/ao.bin')
await MeshoptEncoder.ready
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder})
const scale={marble:1.5,parquet:2.8,floor:2.4,wood:1.4,cloth:.45,stucco:1.4,stone:1.6,rug:.66,stripe:.31,lace:.29}
write('src/scales.json',JSON.stringify(scale))
for(const zone of new Set(parts.map(p=>p.zone))){
  if (zone==='master') continue
  const doc=new Document(),scene=doc.createScene(zone),buffer=doc.createBuffer(),groups=new Map()
  for(const p of parts.filter(p=>p.zone===zone)){
    const key=p.anim+'|'+p.mat
    if(!groups.has(key))groups.set(key,[])
    groups.get(key).push(p)
  }
  for(const [key,list] of groups) {
    const {anim,mat}=list[0]
    const [hex,roughness,metalness=0,tex='',alpha=1]=palette[mat]
    const total=list.reduce((s,p)=>s+p.n,0)
    const pos=new Float32Array(total*3),normal=new Float32Array(total*3),uv=new Float32Array(total*2),color=new Uint8Array(total*3)
    const index=new Uint32Array(list.reduce((s,p)=>s+p.f*3,0))
    let k=0,j=0
    for(const p of list){
      for(let i=p.t*3;i<(p.t+p.f)*3;i++)index[j++]=faces[i]+k
      for(let i=p.v;i<p.v+p.n;i++,k++){
        for(let t=0;t<3;t++){
          pos[3*k+t]=raw[8*i+t]
          normal[3*k+t]=raw[8*i+t+3]
          color[3*k+t]=alpha<1||['bulb','strip'].includes(mat)?255:ao[i]
        }
        for(let t=0;t<2;t++)uv[2*k+t]=Math.round(raw[8*i+6+t]/(scale[tex]||1)*1024)/1024
      }
    }
    const material=doc.createMaterial(mat).setDoubleSided(true).setRoughnessFactor(roughness).setMetallicFactor(metalness)
     .setBaseColorFactor([...new Color('#'+hex).toArray(),alpha]).setAlphaMode(alpha<1?'BLEND':'OPAQUE')
    const attr=(type,a)=>doc.createAccessor().setBuffer(buffer).setType(type).setArray(a)
    const prim=doc.createPrimitive().setMaterial(material).setIndices(attr('SCALAR',index))
      .setAttribute('POSITION',attr('VEC3',pos)).setAttribute('NORMAL',attr('VEC3',normal))
      .setAttribute('COLOR_0',attr('VEC3',color).setNormalized(true))
    if(tex)prim.setAttribute('TEXCOORD_0',attr('VEC2',uv))
    const mesh=doc.createMesh().addPrimitive(prim)
    scene.addChild(doc.createNode(mat+'_'+anim).setMesh(mesh).setExtras({action:anim,tex}))
  }
  await doc.transform(meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:16,quantizeNormal:10,quantizeColor:8,quantizeTexcoord:15}))
  const data=await io.writeBinary(doc)
  write('public/estate/'+zone+'.glb',data)
  console.log(zone,groups.size,'batches',Math.round(data.length/1024),'KiB')
}
