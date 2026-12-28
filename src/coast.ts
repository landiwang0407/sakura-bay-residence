import * as T from 'three'
import { Reflector } from 'three/addons/objects/Reflector.js'

const common = `
uniform float clockTime;
uniform float night;
varying vec3 wp;
float seed(vec2 p) {
  vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(seed(i),seed(i+vec2(1.,0.)),f.x),mix(seed(i+vec2(0.,1.)),seed(i+1.),f.x),f.y);
}
float fractal(vec2 p){
  return .5*noise(p)+.27*noise(p*2.2)+.15*noise(p*4.8)+.08*noise(p*9.2);
}
`
const output=`
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`
export function shoreline(scene:T.Scene) {
  const uniforms={clockTime:{value:0},night:{value:0}}
  function surface(geo:T.BufferGeometry,code:string) {
    const m=new T.Mesh(geo,new T.ShaderMaterial({
      uniforms,side:T.DoubleSide,depthWrite:false,
      vertexShader:`varying vec3 wp;void main(){wp=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
      fragmentShader:common+code+output
    }))
    scene.add(m)
    return m
  }
  const sky=surface(new T.SphereGeometry(430,36,20),`
    void main(){
      vec3 d=normalize(wp-cameraPosition);
      float y=max(d.y,.001);
      vec3 horizon=vec3(1.56,1.24,.95);
      vec3 c=mix(horizon,vec3(.13,.47,.87),smoothstep(-.14,.51,y));
      float haze=fractal(d.xz/(y+.05)*1.55+clockTime*.0035);
      c=mix(c,vec3(1.65,1.46,1.37),smoothstep(.52,.75,haze)*smoothstep(0.,.17,y)*.86);
      float daySun=distance(d,normalize(vec3(.84,.36,.73)));
      c+=vec3(1.,.61,.32)*(.24/(daySun+.043)+8.*(1.-smoothstep(.021,.024,daySun)));
      float stars=step(.9987,seed(floor(730.*d.xz/(y+.32))))*smoothstep(.04,.55,y);
      vec3 evening=mix(vec3(.125,.14,.255),vec3(.006,.012,.05),smoothstep(.0,.46,y));
      gl_FragColor=vec4(mix(c,evening+stars,night),1.);
  `)
  sky.renderOrder=-3
  const sea=surface(new T.PlaneGeometry(720,720),`
    void main(){
      vec2 p=wp.xz*vec2(.65,3.9);
      float dist=length(wp.xz-cameraPosition.xz);
      float t=clockTime*.44;
      float wave=fractal(p+vec2(.33*t,t))+fractal(p*1.85-vec2(.47*t,t))*.42;
      float glitter=smoothstep(.97,1.1,wave)*2.;
      vec3 col=mix(vec3(.015,.52,.51),vec3(.025,.24,.39),smoothstep(8.,70.,dist));
      col*=.57+.86*wave;
      col+=glitter*vec3(1.,.94,.76);
      col=mix(col,vec3(.72,.91,1.),smoothstep(66.,315.,dist)*.8);
      gl_FragColor=vec4(col*mix(vec3(1.),vec3(.08,.15,.28),night),1.);
  `)
  sea.rotation.x=-Math.PI/2
  sea.position.y=-1.75
  sea.renderOrder=-2
  const shape=new T.Shape()
  const curve=(x:number)=>Math.sign(x)*Math.pow(Math.abs(x),.66)
  for(let i=0;i<=124;i++){
    const a=i*Math.PI*2/124
    const x=9.61*curve(Math.cos(a)),y=3.61*curve(Math.sin(a))
    if(i)shape.lineTo(x,y)
    else shape.moveTo(x,y)
  }
  const pool=new Reflector(new T.ShapeGeometry(shape),{textureWidth:768,textureHeight:512,clipBias:.002,multisample:0,shader:{
    name:'Lagoon',
    uniforms:{...uniforms,tDiffuse:{value:null},color:{value:null},textureMatrix:{value:null}},
    vertexShader:`uniform mat4 textureMatrix; varying vec3 wp; varying vec4 ref;
      void main(){wp=(modelMatrix*vec4(position,1.)).xyz;ref=textureMatrix*vec4(position,1.);
      gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
    fragmentShader:common+`
      uniform sampler2D tDiffuse;
      varying vec4 ref;
      void main(){
        vec2 p=wp.xz*vec2(2.2,5.3);
        float t=clockTime*.43;
        vec2 d=vec2(noise(p+vec2(t,.7*t)),fractal(p*1.23-vec2(t,.6*t)))-.5;
        vec3 reflected=texture2D(tDiffuse,ref.xy/ref.w+vec2(.012,.037)*d).rgb;
        float angle=abs(normalize(cameraPosition-wp).y);
        vec3 tile=vec3(.034,.54,.58)*(.95+d.x*.38+d.y*.4)*(1.-.84*night);
        float caustic=pow(1.-abs(sin(2.5*p.x+.44*p.y+5.*d.y)*.8+sin(p.y+4.*d.x)*.2),9.);
        tile+=.15*caustic*(1.-night);
        gl_FragColor=vec4(mix(tile,reflected,.2+.7*pow(1.-angle,2.1)),1.);
      `+output
  }})
  pool.rotation.x=-Math.PI/2
  pool.position.set(0,.115,15.1)
  const pm=pool.material as T.ShaderMaterial
  Object.assign(pm.uniforms,uniforms)
  scene.add(pool)
  const reflect=pool.onBeforeRender.bind(pool)
  let last=-50,interval=0
  pool.onBeforeRender=(...args)=>{
    if(uniforms.clockTime.value-last>=interval){
      last=uniforms.clockTime.value
      reflect(...args)
    }
  }
  return {uniforms,quality(level:number){
    const size=[320,512,896][level]
    pool.getRenderTarget().setSize(size,Math.round(size*.68))
    interval=[.115,.054,.021][level]
    last=-50
  }}
}
