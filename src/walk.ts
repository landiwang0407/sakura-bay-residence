export type Point={x:number,z:number,y:number}
export type Block=[number,number,number,number,number,string]
export const H=4.25
const end=1.5*Math.PI,cx=-2.4,cz=1.65
// 旋梯中心线用极坐标。与 art/house.py 中的踏板共用起止角和层高。
export function stepPoint(angle:number,r=1.72){
  return {x:cx+r*Math.cos(angle),z:cz+r*Math.sin(angle),y:H*angle/end}
}
export function balconyEdge(x:number){
  return 8.55+1.7*Math.exp(-(((x-9.2)/5)**2))+.9*Math.exp(-(((x+10)/4)**2))-(2.8-Math.sqrt(Math.max(0,2.8**2-Math.max(0,Math.abs(x)-11.6)**2)))
}
export class Walk {
  pos:Point={x:0,z:0,y:0}
  angle:number|null=null
  radius=1.72
  open=new Set<string>()
  readonly obstacles:Block[]; constructor(obstacles:Block[]){this.obstacles=obstacles}
  place(x:number,z:number,level=0){
    this.angle=null
    this.pos={x,z,y:level*H}
  }
  safe(x:number,z:number,floor:number){
    if(floor){
      if(Math.abs(x)>12.98||z< -7.94||z>balconyEdge(x)-.29)return false
      if(Math.abs(x)<5.18&&z> -1.04 && !(x>=-2.4&&x<-.68&&z<.47))return false
    }else{
      if(x< -20.37||x>20.37||z< -13.9||(z>22.2&&(x<6.32||x>9.88||z>28.05)))return false
      if((Math.abs(x)/9.99)**3+(Math.abs(z-15.1)/3.94)**3<1)return false
      const r=Math.hypot(x-cx,z-cz)
      if(r<2.75&&(z>=cz||x<cx-.08))return false
    }
    return !this.obstacles.some(([level,bx,bz,w,d,act])=>{
      if(floor!==level||this.open.has(act))return false
      const ax=Math.max(0,Math.abs(x-bx)-w/2),az=Math.max(0,Math.abs(z-bz)-d/2)
      return ax*ax+az*az<.215**2
    })
  }
  shift(dx:number,dz:number) {
    const count=Math.ceil(Math.hypot(dx,dz)/.055)
    for(let i=0;i<count;i++)this.nudge(dx/count,dz/count)
  }
  nudge(dx:number,dz:number){
    const {x,z,y}=this.pos
    if(this.angle===null){
      if(!y&&z<=cz&&z+dz>cz&&x-cx>1.2&&x-cx<2.24){this.angle=0;this.radius=x-cx}
      else if(y===H&&x>=cx&&x+dx<cx&&cz-z>1.2&&cz-z<2.24){this.angle=end;this.radius=cz-z}
      else{
        const level=y?1:0
        if(this.safe(x+dx,z,level))this.pos.x+=dx
        if(this.safe(this.pos.x,z+dz,level))this.pos.z+=dz
        return
      }
    }
    const c=Math.cos(this.angle),s=Math.sin(this.angle)
    this.radius=Math.max(1.23,Math.min(2.21,this.radius+dx*c+dz*s))
    this.angle+=(-s*dx+c*dz)/this.radius
    if(this.angle<0)this.place(cx+this.radius,cz-.045)
    else if(this.angle>end)this.place(cx+.045,cz-this.radius,1)
    else this.pos=stepPoint(this.angle,this.radius)
  }
  // 沿真实台阶上行或下行，用户移动可随时中止自动扶梯跟随
  follow(sign:number,dt:number){
    if(this.angle===null){
      if(sign>0&&this.pos.z<cz){this.shift(0,dt*1.68);return false}
      if(sign<0&&this.pos.x>cx){this.shift(-dt*1.68,0);return false}
    }
    const a=this.angle??(sign>0?0:end)
    this.shift(-Math.sin(a)*dt*sign*1.68,Math.cos(a)*dt*sign*1.68)
    return this.angle===null
  }
}
