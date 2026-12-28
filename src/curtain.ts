import * as T from 'three'
import {H} from './walk'

// 用展开形态作为相对形变目标。束带附近布幅更窄，不能把整帘沿 X 轴等比拉伸。
export function prepareCurtain(mesh:T.Mesh,side:number) {
  const name=(mesh.material as T.Material).name
  if(name!=='silk'&&name!=='lace')return
  const geometry=mesh.geometry
  const pos=geometry.getAttribute('position')
  const diff=new Float32Array(pos.count*3)
  const edge=8.85+side*3.3*.591
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i)*mesh.scale.x+mesh.position.x
    const y=pos.getY(i)*mesh.scale.y+mesh.position.y
    const t=T.MathUtils.clamp((y-H)/3.81,0,1)
    const gather=Math.exp(-(((t-.393)/.204)**2))
    const width=3.3*((.24+.07*t)*(1-.67*gather)+(name==='lace'?.092:0))
    const u=T.MathUtils.clamp((edge-x)*side/width,0,1.025)
    diff[i*3]=(edge-side*u*2.07-x)/mesh.scale.x
  }
  geometry.morphAttributes.position=[new T.BufferAttribute(diff,3)]
  geometry.morphTargetsRelative=true
  mesh.updateMorphTargets()
  geometry.computeBoundingSphere()
}
