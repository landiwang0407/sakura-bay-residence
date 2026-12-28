// 远景仅保留陈设的轮廓和漫反射。每区合为一个 draw call，近处让位给完整 PBR。
import { readFileSync as read } from 'node:fs'
import {Document,NodeIO} from '@gltf-transform/core'
import {ALL_EXTENSIONS} from '@gltf-transform/extensions'
import {meshopt} from '@gltf-transform/functions'
import {MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer'
import {Color} from 'three'
await Promise.all([MeshoptEncoder.ready,MeshoptSimplifier.ready])
const meta=JSON.parse(read('work/scene.json')),palette=JSON.parse(read('art/palette.json'))
const data=new Float32Array(read('work/v.bin').buffer),tri=new Uint32Array(read('work/f.bin').buffer)
const doc=new Document(),buf=doc.createBuffer(),scene=doc.createScene('Distant')
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder})
const attr=(type,a)=>doc.createAccessor().setType(type).setArray(a).setBuffer(buf)
const mat=doc.createMaterial('distance').setDoubleSided(true).setRoughnessFactor(.77)
for(const name of ['salon','kitchen','tea','bedroom','wardrobe','west','studio','bath','botany']){
 const pos=[],nor=[],rgb=[],faces=[]
 for(const p of meta.filter(p=>p.zone===name&&!palette[p.mat][4])){
   const color=new Color('#'+palette[p.mat][0]).multiplyScalar(.72).toArray().map(x=>Math.round(x*255))
   const offset=pos.length/3
   for(let j=p.v;j<p.v+p.n;j++){
     pos.push(data[j*8],data[j*8+1],data[j*8+2])
     nor.push(data[j*8+3],data[j*8+4],data[j*8+5])
     rgb.push(...color)
   }
   for(let j=p.t*3;j<(p.t+p.f)*3;j++)faces.push(tri[j]+offset)
 }
 const [idx]=MeshoptSimplifier.simplify(new Uint32Array(faces),new Float32Array(pos),3,Math.floor(faces.length*.12/3)*3,.008,['Permissive','Prune'])
 const [remap,n]=MeshoptSimplifier.compactMesh(idx)
 const xyz=new Float32Array(3*n),normal=new Float32Array(3*n),color=new Uint8Array(3*n)
 for(let i=0;i<remap.length;i++)if(remap[i]<n)for(let k=0;k<3;k++){
   const j=remap[i]*3+k
   xyz[j]=pos[i*3+k];normal[j]=nor[i*3+k];color[j]=rgb[i*3+k]
 }
 console.log(name,n,idx.length/3)
 const primitive=doc.createPrimitive().setMaterial(mat).setIndices(attr('SCALAR',idx))
 .setAttribute('POSITION',attr('VEC3',xyz)).setAttribute('NORMAL',attr('VEC3',normal))
 .setAttribute('COLOR_0',attr('VEC3',color).setNormalized(true))
 scene.addChild(doc.createNode('distant_'+name).setExtras({distant:name}).setMesh(doc.createMesh().addPrimitive(primitive)))
}
await doc.transform(meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:14}))
await io.write('public/estate/far.glb',doc)
