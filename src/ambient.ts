import * as T from 'three'
import type {Block} from './walk'
// 仅为家具脚下补充低频软影。静态可见性由离线烘焙提供。
export function contact(scene:T.Scene,blocks:Block[]){
 const shapes=blocks.filter(([,x,z,w,d])=>w>.4&&d>.4&&Math.abs(x)<13&&Math.abs(z)<8)
 const alpha=new Uint8Array(64*64*4)
 for(let i=0;i<4096;i++){
   const r=Math.hypot((i%64-31.5)/32,(Math.floor(i/64)-31.5)/32)
   alpha[i*4+3]=Math.round(255*Math.max(0,1-r*r)**2)
 }
 const tex=new T.DataTexture(alpha,64,64)
 tex.magFilter=T.LinearFilter
 tex.needsUpdate=true
 const mesh=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:tex,depthWrite:false,transparent:true,opacity:.55}),shapes.length)
 shapes.forEach(([l,x,z,w,d],i)=>{
   const m=new T.Matrix4().makeRotationX(-Math.PI/2)
   m.scale(new T.Vector3(w*1.7+.24,d*1.7+.24,1))
   m.setPosition(x,l*4.25+.042,z)
   mesh.setMatrixAt(i,m)
 })
 scene.add(mesh)
}
