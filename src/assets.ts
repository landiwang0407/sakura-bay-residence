import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'

import {prepareCurtain} from './curtain'

const url=import.meta.env.BASE_URL+'estate/'
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const sampler=new T.TextureLoader()
const textures=new Map<string,T.Texture>()
export const parts=new Map<string,T.Group>()
export const moving=new Map<string,{mesh:T.Mesh,home:T.Vector3}[]>()
export const luminous:T.MeshStandardMaterial[]=[]
function texture(key:string){
  if(!textures.has(key)){
    const t=sampler.load(url+key+'.webp')
    t.wrapS=t.wrapT=T.RepeatWrapping
    t.colorSpace=T.SRGBColorSpace
    t.anisotropy=4
    textures.set(key,t)
  }
  return textures.get(key)!
}
const loading=new Map<string,Promise<void>>()
export function load(scene:T.Scene,name:string) {
  if(!loading.has(name))loading.set(name,loader.loadAsync(url+name+'.glb').then(gltf=>{
    const group=gltf.scene
    group.traverse(o=>{
      if(!(o instanceof T.Mesh))return
      const m=o.material as T.MeshStandardMaterial
      const {action,tex}=o.userData
      if(action){
        if(action.startsWith('curtain'))prepareCurtain(o,action.endsWith('R')?1:-1)
        if(!moving.has(action))moving.set(action,[])
        moving.get(action)!.push({mesh:o,home:o.position.clone()})
      }
      if(tex){
        m.map=texture(tex)
        if(['cloth','stone','rug','wood','parquet','stucco','marble'].includes(tex)){
          m.bumpMap=m.map
          m.bumpScale=tex==='marble'?.002:.006
        }
      }
      if(m.transparent){m.depthWrite=false;m.forceSinglePass=true}
      if(['bulb','strip','screen','roseLight'].includes(m.name)){
        m.emissive.copy(m.color)
        m.emissiveIntensity=1.35
        luminous.push(m)
      }
      m.envMapIntensity=m.transparent?.35:1
      o.castShadow=!m.transparent&&!m.emissive.getHex()&&name!=='botany'
      o.receiveShadow=!m.transparent
    })
    parts.set(name,group)
    scene.add(group)
  }).catch(e=>{loading.delete(name);throw e}))
  return loading.get(name)!
}
// 保留公用贴图，卸载隐藏分区独占的几何与材质。活动门窗所在的壳体、主卧常驻。
export function release(scene:T.Scene,name:string){
  const group=parts.get(name)
  if(!group||group.visible||['far','shell','coast','bedroom'].includes(name))return
  scene.remove(group)
  group.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    o.geometry.dispose()
    const i=luminous.indexOf(o.material)
    if(i>=0)luminous.splice(i,1)
    o.material.dispose()
  })
  parts.delete(name)
  loading.delete(name)
}
